"""Validate artifacts and produce compact QA tables from the full matrix."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from run import CASES, E2E, ROOT, a, ds, read

HERE=Path(__file__).resolve().parent


def key(r):
    return tuple(r[n] for n in ("model","hw","case","mode","scenario","comparison"))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(name,rows):
    columns=list(dict.fromkeys(k for r in rows for k in r))
    with (HERE/name).open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=columns)
        w.writeheader()
        w.writerows(rows)


def verify():
    all_service=[]
    top=[]
    coverage=[]
    regressions=[]
    official={tuple(r[k] for k in ("model","hw","case","mode")):r
              for r in read(ROOT/"results/summary.csv")}
    for eta,old_dir in ((85,"data"),(100,"data-eta100"),(75,"data-eta75")):
        folder=HERE/f"eta{eta}"
        m=json.loads((folder/"manifest.json").read_text())
        assert digest(HERE/"run.py")==m["code_sha256"]
        for n,h in m["results"].items():
            assert digest(folder/n)==h
        service=read(folder/"service.csv")
        lookup={key(r):r for r in service}
        assert len(lookup)==len(service)
        assert {k[:3] for k in lookup}==set(CASES)
        max_mbu=0.
        above80=above100=optimized_above80=host_rows=physical_corrections=degraded_physical_baseline=0
        for c in CASES:
            for mode in (("actual","fixed75") if c[2].startswith("D") else ("both",)):
                root=(*c,mode)
                hist=official[root]
                baseline=lookup[(*root,"baseline412","researched")]
                assert baseline["layout"]==hist["limit_layout"]
                assert abs(float(baseline["tps"])-float(hist["limit"]))<1e-4
                sub=folder/"-".join(root)
                selected=read(sub/"top16.csv")
                assert {int(r["rank"]) for r in selected}==set(range(1,17))
                for r in selected:
                    assert r["display_name"] and r["name_kind"] in ("模型","实测")
                    assert bool(r["model_operator_name"])==(r["name_kind"]=="模型")
                assert len({r["rep_B"] for r in selected})==1
                assert all(not r.get("b") or r["rep_B"]==r["b"] for r in selected)
                charge_keys=[(r["node"],r["stage"],r["step"],r["part_index"])
                             for r in selected if r.get("charge_once")=="True"]
                assert len(charge_keys)==len(set(charge_keys))
                count=Counter()
                with (sub/"operators.csv").open(encoding="utf-8-sig") as f:
                    for r in csv.DictReader(f):
                        mf=float(r["corrected_mfu_pct"] or 0)
                        assert mf<=100+1e-8,r
                        mbu=float(r["corrected_mbu_pct"])
                        max_mbu=max(max_mbu,mbu)
                        above80+=mbu>80+1e-7
                        above100+=mbu>100+1e-8
                        if float(r["host_bytes_per_call"]):
                            host_rows+=1
                            assert r["model_frozen"]=="True"
                        if float(r["corrected_us"])<float(r["baseline_us"])-1e-8:
                            optimized_above80+=mbu>80+1e-7
                        if float(r["corrected_us"])>float(r["baseline_us"])+1e-8:
                            physical_corrections+=1
                            degraded_physical_baseline+=max(float(r["physical_hbm_us"]),
                                float(r["physical_cube_us"]))<=float(r["baseline_us"])
                        if r["model_frozen"]=="True":
                            assert float(r["corrected_us"])+1e-8>=float(r["baseline_us"])
                        count["operator_rows"]+=1
                        count["frozen_rows"]+=r["model_frozen"]=="True"
                winners=[r for r in service if key(r)[:4]==root]
                for r in winners:
                    if r["comparison"]=="fixed_original":
                        continue
                    assert r["passed"]=="True" and float(r["mean_ms"])<float(r["gate_ms"])
                    if r["comparison"]=="researched_default_dispatch":
                        assert float(r["peak"] or r["clients"])<=float(r["default_cap"])
                    if r["comparison"]=="researched_default_mean":
                        assert not r["peak"] and float(r["avg_decode"])<=float(r["default_cap"])+1e-7
                for scope in ("fixed_original","researched","researched_default_dispatch"):
                    if scope=="researched_default_dispatch" and mode=="both":
                        continue
                    if (*root,"corrected",scope) not in lookup:
                        print("NO QUALIFYING RESULT",root,scope,eta)
                coverage.append(dict(eta=eta,model=c[0],hw=c[1],case=c[2],mode=mode,**count,
                                     unmapped=sum(not r.get("corrected_us") for r in selected)))
                if eta==85:
                    top.extend(dict(r,case_id="-".join(root)) for r in selected)
        for r in read(E2E/"issue15"/old_dir/"service.csv"):
            if r["scenario"] not in ("baseline412","corrected"):
                continue
            k=key(r)
            if k[2]=="P1":
                k=(*k[:3],"both",*k[4:])
            other=lookup[k]
            diff_tps=float(other["tps"])-float(r["tps"])
            diff_ms=float(other["mean_ms"])-float(r["mean_ms"])
            if eta!=75 or r["scenario"]=="baseline412":
                assert abs(diff_tps)<1e-6 and abs(diff_ms)<1e-6,(k,diff_tps,diff_ms)
                assert r["layout"]==other["layout"]
            regressions.append(dict(eta=eta,case=r["case"],scenario=r["scenario"],
                comparison=r["comparison"],old_layout=r["layout"],new_layout=other["layout"],
                old_tps=r["tps"],new_tps=other["tps"],delta_tps=diff_tps,delta_ms=diff_ms,
                reason="eta75 preserves physically valid old prices" if abs(diff_tps)>1e-6 or abs(diff_ms)>1e-6 else "matched"))
        assert above100==0 and optimized_above80==0 and degraded_physical_baseline==0
        print("verified eta",eta,"service rows",len(service),"archive matched; issue15 regression recorded",
              "max_mbu_pct",max_mbu,"above80_retained",above80,"above100",above100,
              "optimized_above80",optimized_above80,"host_preserved",host_rows,"physical_baseline_corrections",physical_corrections,
              "degraded_physical_baseline",degraded_physical_baseline)
        all_service.extend(service)
    write("service_all_eta.csv",all_service)
    write("top16_eta85.csv",top)
    write("coverage.csv",coverage)
    write("regression_vs_issue15.csv",regressions)


if __name__=="__main__":
    verify()
