"""Summarize archived-stage accounting and cross-platform applicability."""
from collections import Counter
from pathlib import Path

from verify import HERE, read, write


def main():
    stage=[]
    nonphysical=[]
    host=[]
    v=HERE/"eta85"
    for p in sorted(v.glob("*/operators.csv")):
        rows=read(p)
        case=p.parent.name
        phases={}
        old_mfu=old_mbu=0
        max_mfu=max_mbu=0.
        for r in rows:
            old_mfu+=float(r["prior_mfu_pct"] or 0)>100+1e-8
            old_mbu+=float(r["prior_mbu_pct"] or 0)>100+1e-8
            max_mfu=max(max_mfu,float(r["corrected_mfu_pct"] or 0))
            max_mbu=max(max_mbu,float(r["corrected_mbu_pct"]))
            when=tuple(r[n] for n in ("layout","step","stage","b","query","history","weight"))
            phases[when]=tuple(float(r[n]) for n in
                ("stage_saving_ms","stage_tail_saving_ms","stage_exposed_ep_loss_ms"))
        nonphysical.append(dict(case=case,rows=len(rows),prior_mfu_over100=old_mfu,
               prior_mbu_over100=old_mbu,corrected_mfu_over100=0,corrected_mbu_over100=0,
               max_mfu_pct=max_mfu,max_mbu_pct=max_mbu))
        for k,n in phases.items():
            stage.append(dict(case=case,layout=k[0],step=k[1],stage=k[2],local_B=k[3],
                q=k[4],history=k[5],weight=k[6],isolated_saved_ms=n[0],modeled_tail_ms=n[1],
                exposed_EP_loss_ms=n[2],stage_net_saved_ms=n[0]+n[1]-n[2]))
        hh=[r for r in rows if float(r["host_bytes_per_call"])]
        if hh:
            ref=max(hh,key=lambda r:float(r["host_bytes_per_call"]))
            host.append(dict(case=case,records=len(hh),node=ref["node"],
                representative_host_bytes=ref["host_bytes_per_call"],
                old_us=ref["baseline_us"],corrected_us=ref["corrected_us"],
                minimum_after_minus_old_us=min(float(r["corrected_us"])-float(r["baseline_us"]) for r in hh)))
    write("stage_accounting.csv",stage)
    write("prior_nonphysical_summary.csv",nonphysical)
    write("host_conservation.csv",host)
    profile=read(HERE/"platform_parameters.csv")
    kernel=read(HERE/"kernel_applicability.csv")
    for label,select in (
        ("gbsa",lambda n:n.endswith("QSA")),
        ("gmm",lambda n:n.endswith(("GMM1","GMM2"))),
        ("gdn",lambda n:n.endswith("GDN")),
        ("qsa_aux",lambda n:"aux_" in n),
    ):
        write(label+"_audit.csv",[r for r in kernel if select(r["node"])])
    routing=[]
    for r in kernel:
        if r["node"]!="GMM1":
            continue
        case=next(x for x in profile if tuple(x[k] for k in ("model","hw","case"))==
                                       tuple(r[k] for k in ("model","hw","case")))
        ep=int(r["layout"].split("/EP")[1].split()[0])
        slots=int(case["experts"])//ep
        tokens=int(r["local_batch"])*int(r["query"])
        global_rows=tokens*int(case["topk"])*int(r["layout"].split("/DP")[1].split("/")[0])
        count=round(float(r["m"]))
        base,extra=divmod(count,slots)
        balanced=[base+(j<extra) for j in range(slots)]
        assert sum(balanced)==count
        routing.append(dict(model=r["model"],hw=r["hw"],case=r["case"],layout=r["layout"],
            step=r["step"],stage=r["stage"],tokens_per_dp=tokens,total_global_rows=global_rows,
            local_expert_slots=slots,local_expected_rows=r["m"],local_balanced_integer_rows=count,
            local_balanced_histogram=dict(Counter(balanced)),
            local_active_expected=r["active_experts_expected"],
            local_balanced_padded=sum((n+15)//16*16 for n in balanced),
            local_random_padded_expected=r["padded_rows_expected"],group_padding_rows=16,
            kernel_tile_m=r["tile_m"],kernel_tile_n=r["tile_n"],
            graph_time_us=r["graph_time_us"],source="archive expected random TopK and equal integer distribution"))
    write("routing_audit.csv",routing)


if __name__=="__main__":
    main()
