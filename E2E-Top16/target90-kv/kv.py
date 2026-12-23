"""Per-rank memory budgets from the pinned 4.12 deployment archive."""
from functools import lru_cache
import math
import runpy

from archive_local import a, ds

GIB=2**30


@lru_cache(None)
def budget(k):
    model,hw,case,tp,pp,dp,ep=k
    assert case.startswith("D") and pp==1
    cfg=a.roof.config(model)
    raw=ds.graphs()[k]
    source=ds.memory(k)
    length=ds.model.LENGTH[case]
    qsa=cfg["layer_types"].count("full_attention")
    gdn=cfg["num_hidden_layers"]-qsa
    kv_heads=max(1,cfg["num_key_value_heads"]//tp)
    terminal=max(r["history"]+r["query"] for r in raw)
    req_tokens=max(length+1024,terminal)
    extra_state=0.
    modeled_pool=None
    if hw=="A5":
        memory=raw[0]["memory"]
        scripts=a.bridge.HERE.parents[1]/"A5-C8-C4-Calibration/scripts/cache_slab.py"
        slab=runpy.run_path(str(scripts))["compute_qwen4_slab_pool"](
            model="qwen4" if model=="Q4" else "qwen3.8",tp=tp,kv_format="c8",
            num_mtp_tokens=2,gpu_mem_util=.9)
        block=slab["block_size"]
        assert block==memory["block_size"] and slab["pool_block_bytes"]==memory["block_bytes"]
        block_bytes=slab["pool_block_bytes"]
        blocks=min(slab["num_blocks"],3838) if model=="Q4" else slab["num_blocks"]
        qsa_blocks=math.ceil(req_tokens/block)
        reserve_blocks=slab["num_mamba_groups"]+11
        per_seq=(qsa_blocks+reserve_blocks)*block_bytes
        pool=blocks*block_bytes
        kv_format="C8 MXFP8 primary; Q38 private BF16 draft included"
        evidence="archive cache_slab 90%; Q4 operational block cap min(3838, slab); weights/graph/runtime already deducted"
        capacity=pool//per_seq
    elif model=="Q4":
        historic=ds.model.a3_pool.q4(case,tp)
        block=1024
        block_bytes=block*historic["token_bytes"]
        qsa_blocks=math.ceil((req_tokens+3)/block)
        reserve_blocks=10
        extra_state=30*(32//tp)*128*128*2
        per_seq=(qsa_blocks+reserve_blocks)*block_bytes+extra_state
        assert qsa_blocks*block==historic["aligned_tokens"]
        assert per_seq==historic["bytes_per_request"]
        pool=int(historic["pool_gib"]*GIB)
        blocks=None
        capacity=pool//per_seq
        kv_format="INT8 K/V; indexer compressed 4:1; one draft QSA layer"
        evidence="A3 q4 deployment pool 33.89 GiB per rank; TP2 same-pool sensitivity; non-KV pre-deducted"
    else:
        # In this archive the A3 Q38 state is not in TensorCast's main KV
        # and indexer fields. Count it exactly once as dataset.memory does.
        block=128
        blocks=reserve_blocks=None
        unit=(qsa+3)*512*kv_heads+qsa*128
        block_bytes=block*unit
        qsa_blocks=math.ceil((req_tokens+ds.MTPS[hw])/block)
        extra_state=(gdn*(cfg["linear_num_value_heads"]*128**2*4+
                           (16*2+48)*128*3*2))//tp
        per_seq=qsa_blocks*block_bytes+extra_state
        pool=None
        per_batch={}
        for r in raw:
            modeled=math.ceil(r["b"]*(r["history"]+2*r["query"])/128)*128*unit
            assert abs(modeled-r["kv_gib"]*GIB)<1
            # kv_gib already includes indexer bytes. Reclaim it once to
            # substitute a conservative per-sequence terminal KV layout.
            available=(r["left_gib"]+r["kv_gib"])*GIB
            b=r["b"]
            per_batch[b]=min(available,per_batch.get(b,available))
        xs=sorted(per_batch)
        pools=[per_batch[b] for b in xs]
        capacity=max(b for b in range(1,source["memory_dp"]+1)
                     if ds.linear(xs,pools,b)>=b*per_seq)
        modeled_pool=int(ds.linear(xs,pools,capacity))
        kv_format="INT8 QSA and compressed indexer; FP32 GDN and BF16 conv"
        evidence="conditional terminal graph scan; no independently verified slab blocks; do not infer a deployment pool"
    capacity=min(capacity,source["memory_dp"])
    assert capacity>0
    representative=min((r for r in raw if r["b"]==1),key=lambda r:r["left_gib"])
    return dict(**ds.fields(k),layout=a.gpu.layout(k),local_kv_heads=kv_heads,head_dim=cfg["head_dim"],
        main_qsa_layers=qsa,gdn_layers=gdn,multi_token_proposals=ds.MTPS[hw],
        input_tokens=length,terminal_graph_tokens=terminal,reserved_tokens=req_tokens,
        indexer_compression=cfg.get("indexer_compress_ratio"),sliding_window=cfg.get("sliding_window"),
        prefix_credit=0,block_tokens=block,block_bytes=block_bytes,usable_blocks=blocks,
        qsa_blocks_per_sequence=qsa_blocks,extra_blocks_per_sequence=reserve_blocks,
        separately_accounted_state_bytes=extra_state,bytes_per_sequence=per_seq,
        usable_pool_bytes=pool,modeled_graph_net_pool_bytes=modeled_pool,model_capacity_local=source["memory_dp"],kv_capacity_local=capacity,
        kv_capacity_group=capacity*dp,default_dispatch_local=source["dispatch_dp"],
        effective_default_local=min(capacity,source["default_dp"]),
        graph_margin_at_kv_cap_gib=ds.linear(source["xs"],source["margin"],capacity),
        graph_total_nonkv_reserve_gib=representative["reserve_gib"],
        graph_weight_gib=representative["weight_gib"],graph_activation_gib=representative["activation_gib"],
        graph_total_gib=representative["total_gib"],graph_dtype=str(representative.get("stage_kv_dtype") or kv_format),
        scope="most constrained rank of each modeled DP; deploy-time reserve/weights not deducted twice",
        evidence=evidence,kv_format=kv_format)


def bound(k,p):
    """Q38 has no trace or per-DP routing proof. Entire C bounds one DP."""
    return math.ceil(p["peak"]/k[5]) if p["peak"] is not None else p["clients"]
