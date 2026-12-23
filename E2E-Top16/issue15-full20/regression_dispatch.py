"""Quantify issue15 compatibility for the changed attention dispatch ordering."""
from verify import HERE, read, write

rows=[]
for case,mode in (("P1","both"),("D1","actual")):
    path=HERE/"eta85"/f"Q4-A3-{case}-{mode}"/"operators.csv"
    for r in read(path):
        if r["node"] not in ("QSA","Indexer") or not r["applied_us"]:
            continue
        old=float(r["baseline_us"])
        applied=float(r["corrected_us"])
        # A3 archive attention dispatch rate is the observed 5.330 us
        # minimum median of source auxiliary kernels.
        dispatch=5.33
        hypothetical=max(float(r["physical_hbm_us"]),float(r["physical_cube_us"])/.85,
            min(old,max(float(r["applied_us"]),float(r["physical_cube_us"])/.85,
                       float(r["vector_floor_us"] or 0),float(r["hbm80_us"] or 0))+dispatch))
        rows.append(dict(case=case,layout=r["layout"],stage=r["stage"],step=r["step"],
                         node=r["node"],calls=r["calls"],b=r["b"],query=r["query"],
                         history=r["history"],accepted_issue15_us=applied,
                         alternative_dispatch_order_us=hypothetical,delta_us=hypothetical-applied,
                         status="diagnostic only; QSA Vector split not independently observed"))
write("regression_dispatch.csv",rows)
