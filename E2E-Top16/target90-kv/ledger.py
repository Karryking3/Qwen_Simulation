"""Expose how the rank budgets account for non-KV memory."""
from run import a, ds
from kv import GIB
from report import DATA, read, write_csv


def main():
    rows=[]
    for case in a.CASES:
        if not case[2].startswith("D"):
            continue
        item="-".join(case)
        layouts={a.gpu.layout(k):k for k in ds.graphs() if k[:3]==case}
        for r in read(DATA/(item+"-actual")/"kv_budget.csv"):
            k=layouts[r["layout"]]
            terminal=max((x for x in ds.graphs()[k] if x["b"]==1),key=lambda x:x["history"])
            graph_components=float(terminal["weight_gib"])+float(terminal["kv_gib"])
            graph_unassigned=float(terminal["peak_gib"])-graph_components
            proof=dict(**r,graph_single_sequence_peak_gib=terminal["peak_gib"],
                       graph_single_sequence_kv_gib=terminal["kv_gib"],
                       graph_single_sequence_indexer_included_gib=terminal.get("indexer_gib"),
                       graph_workspace_and_other_residual_gib=graph_unassigned,
                       graph_residual_status="peak minus weights and KV (A3 indexer included in KV); activation part already included")
            if r["hw"]=="A5":
                tp=int(r["tp"])
                weights=23.02/tp if r["model"]=="Q4" else {1:26.8,2:22.35,4:20.1}[tp]
                graph=.51 if r["model"]=="Q4" else .76
                runtime=6.81+(3.45 if tp>=2 else 0.)
                budget=96*.9-weights-graph-runtime
                assert int(float(r["usable_pool_bytes"]))<=budget*GIB
                proof.update(slab_gross_gib=86.4,slab_weight_gib=weights,slab_graph_gib=graph,
                             slab_runtime_workspace_gib=runtime,slab_additional_activation_gib=0.,
                             slab_net_before_blocks_gib=budget,
                             slab_policy_discarded_gib=budget-int(r["usable_pool_bytes"])/GIB)
            rows.append(proof)
    write_csv("kv_rank_ledger.csv",rows)


if __name__=="__main__":
    main()
