"""Additional audit tables without changing the full20 pricing or winners."""
import math
from collections import Counter, defaultdict
from tempfile import TemporaryDirectory

from verify import HERE, read, write
from run import E2E, a, ds, paired, legacy, corrected

ROOT=HERE


def grid(k, rate, price):
    if rate is None:
        return [price(r,i,1,w=1) for r in ds.p_groups(k)[0] for i in range(k[4])]
    return [sum(w*price(dict(r,acceptance=rate),0,b,w) for r,w in a.gpu.shapes(k,b))
            for b in range(1,ds.memory(k)["memory_dp"]+1)]


def residency(k,times,rate,fit,clients):
    tasks=ds.replay.resize(fit["tasks"],clients)
    yield_per_step=1+ds.MTPS[k[1]]*rate
    costs=[None]+[fit["factor"]*times[math.ceil(j/k[5])-1]/yield_per_step
                  for j in range(1,ds.memory(k)["group_cap"]+1)]
    traces=ds.replay.simulate(tasks,clients,costs)
    result=ds.replay.score(traces,clients)
    left,right=result["left_ms"],result["right_ms"]
    events=defaultdict(int)
    for _,first,end in traces:
        if max(first,left)<min(end,right):
            events[max(first,left)]+=1
            events[min(end,right)]-=1
    active=0
    last=left
    local=excess=0.
    cap=ds.memory(k)["default_dp"]*k[5]
    for timestamp,change in sorted(events.items()):
        dt=timestamp-last
        local+=math.ceil(active/k[5])*dt
        excess+=dt*(active>cap)
        active+=change
        last=timestamp
    assert active==0
    return dict(trace_mean=result["avg_decode_in_stable"],
                grid_mean=local/(right-left),peak_local=math.ceil(result["peak_decode"]/k[5]),
                stable_above_cap_pct=100*excess/(right-left))


def service_audit(prior):
    selected=prior["select"](read(E2E/"data/top16.csv"))
    all_service=read(ROOT/"service_all_eta.csv")
    prior_rows,resident=[],[]
    by_case=defaultdict(list)
    for r in all_service:
        by_case[tuple(r[n] for n in ("model","hw","case"))].append(r)
    for case,rows in by_case.items():
        d=case[2].startswith("D")
        src=(ds.d_sources() if d else ds.p_sources())[case]
        ref=a.engine.anchor(case)
        actual=src.get("rate") if d else None
        raw=grid(ref,actual,lambda r,i,b,w:a.stage(ref,r,i)["unfused"])
        fit=paired.fit_decode(case,raw) if d else None
        layouts={a.gpu.layout(k):k for k in ds.graphs() if k[:3]==case}
        for mode in (("actual","fixed75") if d else ("both",)):
            rate=.75 if mode=="fixed75" else actual
            def ideal_price(r,i,b,w):
                return prior["stage"](ref,r,i,rate,b,w,[],selected[case])[2]
            ideal=grid(ref,rate,ideal_price)
            point=(paired.pick(paired.curve(ref,ideal,rate,fit),src["clients"]) if d
                   else paired.prefill(ref,ideal,raw,True))
            base=next(r for r in rows if r["mode"]==mode and r["scenario"]=="baseline412" and
                      r["comparison"]=="fixed_original" and float(r["eta"])==.85)
            for r in rows:
                if r["mode"]!=mode or r["scenario"]!="corrected":
                    continue
                if r["comparison"]=="fixed_original":
                    prior_rows.append(dict(r,prior_ideal_tps=point["tps"] if point else None,
                        prior_ideal_ms=point["ms"] if point else None,baseline_fixed_tps=base["tps"],
                        corrected_vs_prior_pct=100*(float(r["tps"])/point["tps"]-1)
                        if point and r["tps"] else None,baseline_fixed_ms=base["mean_ms"],
                        fit=fit["factor"] if fit else None,
                        prior_status="[模型] 原理想非物理敏感性，未用于主排序"))
            if not d:
                continue
            subset=[r for r in rows if r["mode"]==mode and r["tps"]]
            cache={}
            for r in subset:
                k=layouts[r["layout"]]
                eta=float(r["eta"])
                clients=int(r["clients"])
                mean=float(r["avg_decode"])
                details=None
                if case[0]=="Q4":
                    label=r["scenario"]
                    id=(k,eta,label)
                    if id not in cache:
                        def price(shape,i,b,w):
                            if label=="baseline412":
                                return a.stage(k,shape,i)["fused"]
                            return corrected(k,shape,i,rate,b,w,prior,selected[case],[],eta)[3]
                        cache[id]=grid(k,rate,price)
                    details=residency(k,cache[id],rate,fit,clients)
                    assert abs(details["trace_mean"]-mean)<1e-6
                resident.append(dict(r,fit=fit["factor"],global_mean=mean,
                    global_mean_div2=mean/2,mean_local_decode=mean/k[5],
                    grid_mean=details["grid_mean"] if details else None,
                    peak_local=details["peak_local"] if details else None,
                    stable_above_cap_pct=details["stable_above_cap_pct"] if details else None,
                    dispatch_status="[模型] 轨迹回放峰值" if details else "[缺证/阻塞] 连续均值，瞬时峰值不可识别"))
    write("fixed_prior_ideal.csv",prior_rows)
    write("decode_residency.csv",resident)


def gbsa():
    rows=[]
    for r in read(ROOT/"gbsa_audit.csv"):
        m,h,c=r["model"],r["hw"],r["case"]
        q,hist,b=(int(r[k]) for k in ("query","history","local_batch"))
        # Draft passes can have a shorter effective Q than the backbone shape.
        if r["scope"]=="Draft":
            continue
        cfg=a.roof.config(m)
        tp=int(r["layout"].split("/")[0][2:])
        heads=cfg["num_attention_heads"]//tp
        kv=max(1,cfg["num_key_value_heads"]//tp)
        dim=cfg["head_dim"]
        stored=float(r["kv_storage_bytes"])
        operand=float(r["kv_operand_bytes"])
        lengths=range(hist+1,hist+q+1)
        full=[min(length//4*4,2048) for length in lengths]
        tail=[length%4 for length in lengths]
        effective=sum(full)+sum(tail)
        assert effective*b==int(r["selected_pairs"])
        gamma=a.att.sparse_tiles(q,hist+q,c.startswith("D"))[-1]
        union8=sum(4*math.ceil(min(hist+j+min(8,q-j),2048*min(8,q-j)**gamma)/4)
                   for j in range(0,q,8))
        qo=b*q*heads*dim*(operand+2)
        newkv=b*q*2*kv*dim*stored
        bw=a.roof.PEAK[h][3]
        for tag,keys in (("full_keys",sum(full)),("effective_tail",effective),
                         ("four_key_aligned",sum(full)+4*sum(bool(t) for t in tail)),("union8",union8)):
            total=qo+newkv+2*b*kv*dim*operand*keys
            rows.append(dict(r,byte_case=tag,keys_per_request=keys,total_model_B=total,
                total_GB=total/1e9,total_GiB=total/2**30,cap_TiB_s=bw,cap_TB_s=bw*2**40/1e12,
                min_mbu80_us=total*1e6/(bw*.8*2**40),q_o_B=qo,new_kv_B=newkv,
                final_group_rows=q%8 or 8,
                evidence="[迁移] Q38 层11并集代理按上下文变化" if tag=="union8" else "[模型] 逻辑字节",
                hardware_pmu="[缺证/阻塞] 未测"))
    write("gbsa_four_paths.csv",rows)


def applicability():
    rows=[]
    for model in ("Q4","Q38"):
        for hardware in ("A3","A5"):
            for family,detail in (
                ("GBSA","[模型] 逻辑字节/对齐；[迁移] Q38 并集代理；[缺证/阻塞] HBM PMU"),
                ("GDN","[模型] 归档复合价与状态摊销保留；[缺证/阻塞] 独立跨流时轴"),
                ("QSA辅助","[模型] 主干/草稿图价既有；无附加费；[缺证/阻塞] 各步原始累计"),
                ("W4路由","[模型] 单die分块和随机TopK；[缺证/阻塞] 实际路由直方图与重复读")):
                rows.append(dict(model=model,hw=hardware,operator=family,applicability=detail,
                    anchor="[实测] #15 两例局部计时仅 Q4 A3 P1/D1" if (model,hardware)==("Q4","A3")
                    else "[模型] 平台归档计价，历史 profiling 名次另列"))
    write("applicability_4x4.csv",rows)
    hardware=[]
    for hw,(low,bf,vec,bw) in a.roof.PEAK.items():
        hardware.append(dict(hw=hw,archive_dies_per_card=2 if hw=="A3" else 1,
            bf16_TFLOPS=bf,fp16_TFLOPS=None,w8_path_TOPS=low,w4_mma_path_TOPS=low,
            int4_primitive_TOPS=None,vector_FP32_TFLOPS=vec,HBM_TiB_s=bw,HBM_TB_s=bw*2**40/1e12,
            low_precision_dtype="INT8 activation and INT4 weights" if hw=="A3" else "MXFP8 activation and MXFP4 weights",
            launch_proxy_us=a.att.launch(hw)*1000,
            evidence="[模型] roof.PEAK per die; FP16 and native INT4 primitive [缺证/阻塞]",
            tps_scope="4.12 service uses physical cards and layout; no post-hoc doubling of modeled rank throughput"))
    write("hardware_dtype_basis.csv",hardware)


def specialized():
    source=read(ROOT/"kernel_applicability.csv")
    scope_rows=[]
    grouped=defaultdict(list)
    for r in source:
        if r["node"] not in ("GMM1","GMM2"):
            continue
        key=tuple(r[k] for k in ("model","hw","case","layout","local_batch","query","history","node"))
        grouped[key].append(r)
    fields=("model","hw","case","layout","local_batch","query","history","node")
    for key,rs in grouped.items():
        for tag,records in [("model",rs)]+[(f"PP stage {r['stage']}",[r]) for r in rs]+[("single layer",[rs[0]])]:
            totals=Counter()
            for r in records:
                n=1 if tag=="single layer" else int(r["calls"])
                bw=a.roof.PEAK[r["hw"]][3]
                elements=float(r["active_experts_expected"])*int(r["k"])*int(r["n"])
                packed=elements*(.5 if r["hw"]=="A3" else 17/32)
                assert packed<=float(r["weight_bytes"])+1e-6
                totals.update(calls=n,packed_weight_B=packed*n,bf16_weight_B=2*elements*n,
                    model_metadata_B=(float(r["weight_bytes"])-packed)*n,
                    total_B=float(r["total_bytes_per_call"])*n,time_us=float(r["graph_time_us"])*n)
            units={f"{k}_{unit}":totals[k]/scale for k in ("packed_weight_B","bf16_weight_B","total_B")
                   for unit,scale in (("GB",1e9),("GiB",2**30))}
            scope_rows.append(dict(zip(fields,key),scope=tag,**totals,**units,
                cap_TiB_s=bw,cap_TB_s=bw*2**40/1e12,
                evidence="[模型] 单die路由专家，主干负载，不含草稿；metadata按归档dtype"))
    write("w4_three_scopes.csv",scope_rows)
    state=[]
    block=[]
    graphnames={(r["case_id"].rsplit("-",1)[0],r["node"]) for r in read(ROOT/"top16_eta85.csv")}
    for r in source:
        case="-".join(r[n] for n in ("model","hw","case"))
        if r["node"].endswith("GDN"):
            unit_us=float(r["graph_time_us"])
            if (r["model"],r["hw"])==("Q38","A5") and r["case"].startswith("P") and r["node"]=="GDN":
                q=int(r["query"])
                tp=int(r["layout"].split("/")[0][2:])
                unit_us=1000*a.gdn_pair("Q38","A5",r["case"],tp,q,int(r["history"])+q)[0]
            amount=unit_us*int(r["calls"])
            state.append(dict(r,old_composite_us=amount,kept_composite_us=amount,incremental_commit_us=0,
                plan="[缺证/阻塞] 未独立计价",compact="[缺证/阻塞] 未识别残差",
                commit="[模型] 使用归档复合边界；核级归属不可拆",
                chunk="[实测] #15 P1 有组合忙时；其他需要本组同形状分核 counter"
                if r["case"]=="P1" and r["model"]=="Q4" and r["hw"]=="A3"
                else "[缺证/阻塞] 无可比的分核 MAC/MTE/Vector"))
        if r["kernels"]:
            block.append(dict(r,top16_scope="selected" if (case,r["node"]) in graphnames else "outside Top16",
                fusion_scope="modeled fused boundary" if "+" in r["kernels"] else "separate graph part",
                missing_graph_price="no",duplicate_charge_us=0,
                role="[模型] "+("draft" if r["scope"]=="Draft" else "backbone")))
    write("gdn_state_conservation.csv",state)
    write("qsa_aux_classification.csv",block)

    rows=[]
    for r in read(ROOT/"routing_audit.csv"):
        count=int(r["local_balanced_integer_rows"])
        slots=int(r["local_expert_slots"])
        equal,extra=divmod(count,slots)
        balanced=[equal+(i<extra) for i in range(slots)]
        skew=[0]*slots
        for j in range(count):
            skew[(j//2 if j%2 else j//2%max(1,slots//4))%slots]+=1
        assert sum(balanced)==sum(skew)==count
        rows.append(dict(r,synthetic_histogram=dict(Counter(skew)),balanced_histogram=dict(Counter(balanced)),
            synthetic_active=sum(v>0 for v in skew),synthetic_padded=sum(math.ceil(v/16)*16 for v in skew),
            scenario="[模型] same integer local assignments; synthetic skew is not a measured route"))
    write("w4_route_distributions.csv",rows)
    rows=[]
    for r in read(ROOT/"service_all_eta.csv"):
        if r["case"]!="P3" or r["scenario"]!="corrected" or r["comparison"]!="researched":
            continue
        hit=int(r["prefix_tokens"])
        q=131072-hit
        denom=float(r["tps"])*q/float(r["computed_tps"])
        rows.append(dict(r,graph_context=131072,cache_hit_tokens=hit,computed_query_tokens=q,
                         observed_tokens_per_request=denom,
                         evidence="[模型] per-device input TPS × un-cached tokens / observed tokens per request"))
    write("pc90_token_conservation.csv",rows)


if __name__=="__main__":
    with TemporaryDirectory() as directory:
        service_audit(legacy(type(HERE)(directory)))
    gbsa()
    applicability()
    specialized()
