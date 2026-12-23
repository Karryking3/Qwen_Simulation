"""Produce original-layout architecture and kernel evidence."""
from unittest.mock import patch
from verify import write
from run import CASES, a, ds


def main():
    hardware=[]
    kernels=[]
    for case in CASES:
        cfg=a.roof.config(case[0])
        peak8,peak16,vector,bw=a.roof.PEAK[case[1]]
        anchor=a.engine.anchor(case)
        d=case[2].startswith("D")
        src=(ds.d_sources() if d else ds.p_sources())[case]
        if d:
            pool=ds.memory(anchor)
            b=max(1,min(pool["memory_dp"],round(src["active"]/anchor[5])))
            shapes=[(dict(row,acceptance=src["rate"]),w,0) for row,w in a.gpu.shapes(anchor,b)]
        else:
            pool={}
            b=1
            shapes=[(row,1,i) for row in ds.p_groups(anchor)[0] for i in range(anchor[4])]
        hardware.append(dict(model=case[0],hw=case[1],case=case[2],layout=a.gpu.layout(anchor),
            hidden=cfg["hidden_size"],layers=cfg["num_hidden_layers"],heads=cfg["num_attention_heads"],
            kv_heads=cfg["num_key_value_heads"],gdn_heads=cfg["linear_num_value_heads"],
            experts=cfg["num_experts"],topk=cfg["num_experts_per_tok"],cube8_tops=peak8,
            bf16_tflops=peak16,vector_fp32_tflops=vector,hbm_TiB_s=bw,hbm_TB_s=bw*2**40/1e12,
            observed_mean_local_decode=src["active"]/anchor[5] if d else None,
            local_batch_representative=b,dispatch_policy_local=pool.get("dispatch_dp"),effective_cap_local=pool.get("default_dp"),
            memory_cap_local=pool.get("memory_dp"),mtp=ds.MTPS[case[1]] if d else None,
            actual_acceptance=src.get("rate"),source="roof.PEAK, model config, dataset.memory and 4.12 service sources"))
        for step,(row,w,i) in enumerate(shapes,1):
            for p in a.gpu.operators(row,i):
                name=p["name"]
                if not (name.endswith(("GMM1","GMM2","QSA","GDN")) or
                        name.endswith(("aux_qkv_prepare","aux_index_query","aux_index_key",
                                       "aux_union","aux_decode_rows"))):
                    continue
                n=p["calls"]
                record=dict(model=case[0],hw=case[1],case=case[2],layout=a.gpu.layout(anchor),
                    step=step,stage=i,weight=w,local_batch=row["b"],query=row["query"],
                    history=row["history"],node=name,scope=p["family"],calls=n,
                    source="archive graph model",total_bytes_per_call=p["hbm_bytes"]/n,
                    flops_per_call=p["flops"]/n,graph_time_us=p["target_ms"]*1000/n)
                if name.endswith(("GMM1","GMM2")):
                    record.update(m=p["rows"],k=p["k"],n=p["n"],mma_bits=p["bits"],
                        active_experts_expected=p["experts"],padded_rows_expected=p["padded_rows"],
                        tile_m=p["tile_m"],tile_n=p["tile_n"],weight_bytes=p["weights_bytes"]/n,
                        activation_bytes=p["activation_bytes"]/n,
                        weight_scope="weights and metadata in archive model; actual rereads unknown",
                        dtype="INT8 / INT4" if case[1]=="A3" else "MXFP8 / MXFP4")
                if name.endswith("QSA"):
                    with patch.object(a.att,"sparse_tiles",a.stress.no_reuse):
                        no_reuse=a.att.estimate(row,"QSA",n,p["family"]=="Draft",p["core_query"])
                    record.update(no_extra_reuse_bytes=no_reuse["hbm_bytes"]/n,
                                  kv_storage_bytes=p["kv_storage"],kv_operand_bytes=p["kv_operand"],
                                  selected_pairs=p["selected_pairs"],
                                  byte_evidence="model; no calibrated hardware HBM counter")
                if name.endswith("GDN"):
                    record.update(state_bytes=p["state_bytes"],state_width=p["state_width"],
                                  state_evidence="mixed verify/recurrent state; isolated dependency unavailable")
                if p["section"]=="aux":
                    record.update(kernels=p["kernels"],scope_note="existing graph price; no additive charge")
                kernels.append(record)
    write("platform_parameters.csv",hardware)
    write("kernel_applicability.csv",kernels)


if __name__=="__main__":
    main()
