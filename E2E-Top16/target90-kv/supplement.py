"""Target-effectiveness, PC90, and fixed-load Vector sensitivity."""
from collections import Counter
import math

from run import a, ds, paired
from report import HERE, DATA, read, write_csv


def main():
    totals=[]
    service=read(HERE/"comparisons.csv")
    nonkv_fixed=[]
    for folder in sorted(DATA.glob("*/operators.csv")):
        records=read(folder)
        counts=Counter()
        for r in records:
            old,new=map(float,(r["baseline_us"],r["corrected_us"]))
            mf,mb=(float(r[k] or 0) for k in ("corrected_mfu_pct","corrected_mbu_pct"))
            counts["records"]+=1
            if new<old-1e-8:
                counts["improved"]+=1
                if mf>=89-1e-8:counts["improved_mfu_ge89"]+=1
                if mb>=89-1e-8:counts["improved_mbu_ge89"]+=1
                if mf<89 and mb<89:
                    counts["both_rates_under89_after_improvement"]+=1
                    if r["local_k"]:counts["bounded_by_tiling_launch_or_vec"]+=1
                    elif r["node"].endswith(("QSA","Indexer","GDN")):counts["bounded_by_mix_or_dispatch"]+=1
                    else:counts["bounded_by_aux_launch_or_work"]+=1
            elif r["model_frozen"]=="True":
                counts["missing_evidence_or_frozen"]+=1
            else:
                counts["baseline_retained"]+=1
        totals.append(dict(case_mode=folder.parent.name,**counts))
        kind=folder.parent.name.split("-")
        if not kind[2].startswith("D"):
            continue
        k=tuple(kind[:3])
        mode=kind[3]
        current=next(r for r in service if (r["model"],r["hw"],r["case"])==k and r["mode"]==mode
                     and r["comparison"]=="fixed_original")
        if float(current["pricing_delta_pct"])>=0:
            continue
        ref=a.engine.anchor(k)
        layout=a.gpu.layout(ref)
        rate=float(current["rate"])
        actual=ds.d_sources()[k]["rate"]
        clients=int(current["clients"])
        grouped={}
        for r in records:
            if r["layout"]!=layout:continue
            shape=(int(r["b"]),int(r["query"]),int(r["history"]))
            grouped.setdefault(shape,[]).append(r)
        raw=[]
        current_grid=[]
        alternate=[]
        example={}
        for b in range(1,ds.memory(ref)["memory_dp"]+1):
            fit_ms=corrected_ms=alternate_ms=0.
            for row,weight in a.gpu.shapes(ref,b):
                t=dict(row,acceptance=rate)
                base=a.stage(ref,t,0)
                fit_ms+=weight*a.stage(ref,dict(row,acceptance=actual),0)["unfused"]
                shape=(b,row["query"],row["history"])
                rs=grouped[shape]
                r0=rs[0]
                seconds=base["fused"]-float(r0["stage_saving_ms"])-float(r0["stage_tail_saving_ms"])+float(r0["stage_exposed_ep_loss_ms"])
                corrected_ms+=weight*seconds
                saving=0.
                parts=a.gpu.operators(t,0)
                for r in rs:
                    if not r["vector_class"].startswith("pure Vector") or r["model_frozen"]=="True":
                        continue
                    part=parts[int(r["part_index"])]
                    assert part["family"] not in ("GMM1","GMM2","Shared")
                    before=float(r["baseline_us"])
                    current_us=float(r["corrected_us"])
                    # Keep bandwidth/work lower bounds, with no fitted serial
                    # intercept in this diagnostic repricing scenario.
                    alternative=min(before,max(before/1.5,float(r["hbm90_us"]),
                                                  part["floor_ms"]*1000/part["calls"]))
                    saving+=(current_us-alternative)*int(r["calls"])/1000
                    if r["node"] in ("aux_local_dispatch","aux_gate_topk","aux_causal_conv") and b>=example.get(r["node"],(0,))[0]:
                        example[r["node"]]=(b,part["launch_ms"]*1000/part["calls"],before,current_us,alternative)
                alternate_ms+=weight*(seconds-saving*(1+float(r0["tail_ratio"])))
            raw.append(fit_ms)
            current_grid.append(corrected_ms)
            alternate.append(alternate_ms)
        fit=paired.fit_decode(k,raw)
        replay=paired.pick(paired.curve(ref,current_grid,rate,fit),clients)
        counter=paired.pick(paired.curve(ref,alternate,rate,fit),clients)
        assert abs(replay["tps"]-float(current["tps"]))<1e-6
        nonkv_fixed.append(dict(case_mode=folder.parent.name,clients=clients,rate=rate,
            old_eta85_tps=current["old_eta85_same_gate_tps"],target90_tps=replay["tps"],
            no_intercept_sensitivity_tps=counter["tps"],target90_tpot_ms=replay["ms"],
            no_intercept_sensitivity_tpot_ms=counter["ms"],
            modeled_gain_ignoring_intercept=counter["tps"]-replay["tps"],
            residual_vs_eta85=counter["tps"]-float(current["old_eta85_same_gate_tps"]),
            representative_vector_terms=example))
    write_csv("target90_effectiveness_audit.csv",totals)
    write_csv("vector_fixed_ablation.csv",nonkv_fixed)
    pc=[]
    for r in service:
        if r["case"]!="P3":
            continue
        hit=int(r["prefix_tokens"])
        computed=131072-hit
        actual_denom=float(r["tps"])*computed/float(r["computed_tps"])
        pc.append(dict(model=r["model"],hw=r["hw"],layout=r["layout"],comparison=r["comparison"],
            prefix_tokens=hit,computed_query_tokens=computed,logical_context_tokens=131072,
            input_tps_per_card=r["tps"],computed_tps_per_card=r["computed_tps"],
            modeled_input_tokens_per_request=actual_denom,
            policy="archive input TPS unchanged; computed TPS=input TPS*new tokens/tokens per request; no double reduction"))
    assert len(pc)==8 and all(r["prefix_tokens"]+r["computed_query_tokens"]==131072 for r in pc)
    write_csv("pc90_token_conservation.csv",pc)
    print("effectiveness rows",len(totals),"Vector paired diagnostics",len(nonkv_fixed),"PC90 check rows",len(pc))


if __name__=="__main__":
    main()
