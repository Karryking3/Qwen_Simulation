"""Replay eacad7e eta85 prices with the target90 capacity constraints."""
import csv
import io
import subprocess

from run import E2E, a, ds, paired, CASES
from kv import budget, bound
from report import DATA, HERE, read, write_csv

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
    fresh=read(DATA/"service.csv")
    for case in CASES:
        if not case[2].startswith("D"):
            continue
        ref=a.engine.anchor(case)
        actual=ds.d_sources()[case]["rate"]
        raw=[sum(w*a.stage(ref,dict(r,acceptance=actual),0)["unfused"] for r,w in a.gpu.shapes(ref,b))
             for b in range(1,ds.memory(ref)["memory_dp"]+1)]
        fit=paired.fit_decode(case,raw)
        for mode,rate in (("actual",actual),("fixed75",.75)):
            stage=audit_prices(case,mode)
            points={"researched_kv":[],"researched_default_dispatch":[]}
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
                for scope,limit in (("researched_kv",cap["kv_capacity_local"]),
                                    ("researched_default_dispatch",cap["effective_default_local"])):
                    viable=paired.pick([p for p in curve if bound(k,p)<=limit])
                    if viable:
                        points[scope].append((viable,k,limit))
            for scope,candidates in points.items():
                p,k,limit=max(candidates,key=lambda it:it[0]["tps"])
                current=next(r for r in fresh if tuple(r[x] for x in ("model","hw","case"))==case
                    and r["mode"]==mode and r["scenario"]=="corrected" and r["comparison"]==scope)
                prices.append(dict(model=k[0],hw=k[1],case=k[2],mode=mode,scope=scope,
                      eta85_same_gate_tps=p["tps"],eta85_ms=p["ms"],eta85_layout=a.gpu.layout(k),
                      eta85_clients=p["pressure"],eta85_local_peak_or_upper=bound(k,
                          {"peak":p["peak"],"clients":p["pressure"]}),eta85_gate_local=limit,
                      target90_same_gate_tps=current["tps"],target90_ms=current["mean_ms"],
                      target90_layout=current["layout"],target90_clients=current["clients"],
                      target90_gate_local=current["kv_capacity_local" if scope=="researched_kv" else "effective_capacity_local"],
                      change_pct=100*(float(current["tps"])/p["tps"]-1),
                      source="eacad7e eta85 operator prices, common archive fit and identical new admission policy"))
    assert len(prices)==32
    write_csv("eta85_same_gate.csv",prices)


if __name__=="__main__":
    main()
