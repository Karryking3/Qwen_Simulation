"""Replay eacad7e eta85 prices with the target90 capacity constraints."""
import csv
import io
import subprocess

from report import ROOT, write
from run import E2E, a, ds, paired, CASES
from kv import budget, bound

REPO=E2E.parent


def audit_prices(case,mode):
    name="-".join((*case,mode))
    path=f"eacad7e:E2E-Top16/issue15-full20/eta85/{name}/operators.csv"
    data=subprocess.check_output(["git","show",path],cwd=REPO,text=True)
    stages={}
    for r in csv.DictReader(io.StringIO(data.lstrip("\ufeff"))):
        key=(r["layout"],int(r["step"]),int(r["stage"]),int(r["b"]),int(r["query"]),int(r["history"]))
        saving=float(r["stage_saving_ms"])+float(r["stage_tail_saving_ms"])-float(r["stage_exposed_ep_loss_ms"])
        if key in stages:
            assert stages[key]==saving
        stages[key]=saving
    return stages


def main():
    prices=[]
    for case in CASES:
        if case[0]!="Q38" or not case[2].startswith("D"):
            continue
        ref=a.engine.anchor(case)
        actual=ds.d_sources()[case]["rate"]
        raw=[sum(w*a.stage(ref,dict(r,acceptance=actual),0)["unfused"] for r,w in a.gpu.shapes(ref,b))
             for b in range(1,ds.memory(ref)["memory_dp"]+1)]
        fit=paired.fit_decode(case,raw)
        for mode,rate in (("actual",actual),("fixed75",.75)):
            stage=audit_prices(case,mode)
            candidates=[]
            for k in sorted(x for x in ds.graphs() if x[:3]==case):
                cap=budget(k)
                layout=a.gpu.layout(k)
                grid=[]
                for b in range(1,ds.memory(k)["memory_dp"]+1):
                    elapsed=0.
                    for r,w in a.gpu.shapes(k,b):
                        key=(layout,b,0,b,r["query"],r["history"])
                        elapsed+=w*(a.stage(k,dict(r,acceptance=rate),0)["fused"]-stage.get(key,0.))
                    grid.append(elapsed)
                curve=paired.curve(k,grid,rate,fit)
                limit=cap["effective_default_local"]
                viable=paired.pick([q for q in curve if q["active"]/k[5]<=limit])
                if viable:
                    candidates.append((viable,k,limit))
            result,k,limit=max(candidates,key=lambda item:item[0]["tps"])
            prices.append(dict(model=k[0],hw=k[1],case=k[2],mode=mode,scope="researched_default_mean",
                eta85_same_gate_tps=result["tps"],eta85_ms=result["ms"],eta85_layout=a.gpu.layout(k),
                eta85_clients=result["pressure"],eta85_mean_local=result["active"]/k[5],eta85_gate_local=limit,
                source="eacad7e eta85, new common KV/dispatch limit, mean residency proxy; peak unknown"))
    assert len(prices)==8
    write(ROOT/"eta85_mean_same_gate.csv",prices)


if __name__=="__main__":
    main()
