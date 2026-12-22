"""Publish operator efficiency at frozen 4.11 winners and at profiling shapes."""
import argparse
import hashlib
import json
import math
import sys
from collections import defaultdict, Counter
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
PREV = HERE.parent
sys.path.insert(0, str(PREV))
from bridge import ds, gpu, engine, CASES, SUMMARY, kernels, check_io, close, targets
from common49 import roof
import matrices49 as mat
import attention49 as att
import auxiliary49 as aux
from path49 import schedule, wire

ROOT = PREV.parent
RESULT = ROOT/"rerun4_9/results"
A5 = ROOT.parent/"A5-C8-C4-Calibration/data/486t_nostack"
LABEL = dict(P1="P 16K",P2="P 128K",P3="P 128K PC90",D1="D 16K",D2="D 128K")



def fields(c):
    return dict(model=c[0],hw=c[1],case=c[2])


def text(c):
    return ("Qwen4" if c[0]=="Q4" else "Qwen3.8")+" "+c[1]+" "+LABEL[c[2]]


def ident(c):
    return "_".join(c)


def op_type(c, section, name, bits=None):
    m,h,t=c
    if section=="aux":
        return "Vector / IO",None
    op=name.split("_")[-1]
    if section=="attention":
        draft="draft" in name
        if op=="GDN":
            bits=16
        elif op=="QSA":
            bits=16 if t[0]=="P" or (draft and h=="A5" and m=="Q38") else 8
        else:
            assert op=="Indexer"
            bits=16 if draft else 8
    dtype="BF16" if bits==16 else "INT8" if h=="A3" else "MXFP8"
    if op in ("GMM1","GMM2"):
        dtype=("INT4" if h=="A3" else "MXFP4")+"×"+dtype
    return dtype,roof.PEAK[h][int(bits==16)]


def rates(c,sec,name,flops,vec,traffic,us,bits=None):
    assert us>0 and flops>=0 and vec>=0 and traffic>=0
    dtype,peak=op_type(c,sec,name,bits)
    v,bw=roof.PEAK[c[1]][2:]
    return dict(dtype=dtype,peak_tops=peak,vec_peak_tops=v,hbm_tib_s=bw,
                cube_flops=flops,vector_ops=vec,hbm_bytes=traffic,us=us,
                mfu_pct=100*flops/(peak*1e6*us) if peak else None,
                vec_pct=100*vec/(v*1e6*us) if vec else None,
                mbu_pct=100*traffic*1e6/(us*bw*2**40))


def work(p):
    n=p["calls"]
    v=p["flops"]/n if p["section"]=="aux" else p.get("vector_flops",0)
    # attention49 records vector_flops per call and flops for all calls.
    return p["flops"]/n-v,v,p["hbm_bytes"]/n,p["target_ms"]*1000/n


def matrix_shape(x):
    return f'{x["rows"]:g}×{x["k"]}×{x["n"]}'+(" 双向" if x.get("n") in (256,320) and x["k"] in (8192,10240) else "")


def geometry(p,row):
    if p["section"]=="matrix":
        return matrix_shape(p)
    if p["section"]=="attention":
        return f'B{row["b"]} Q{p["core_query"]} L{row["history"]+row["query"]}'
    tokens=row["b"]*(1 if row["case"][0]=="D" and p["name"].startswith("draft_") else row["query"])
    return f'T{tokens} '+p["kernels"]


def simulation():
    limits=ds.read(RESULT/"stable_limits.csv")
    cases=[]
    detail=[]
    for c in CASES:
        r=SUMMARY[c]
        d=c[2][0]=="D"
        for mode in (["actual","fixed75"] if d else ["both"]):
            actual=mode=="actual"
            layout=r["actual_rate_layout" if actual else "layout"]
            k,=[x for x in ds.graphs() if x[:3]==c and gpu.layout(x)==layout]
            rate=active=b=None
            tps=float(r["at_measured_rate" if actual else "target"])
            if d:
                st,=[x for x in limits if (x["model"],x["hw"],x["case"])==c and
                     x["layout"]==layout and x["condition"]==("actual_rate" if actual else "target")
                     and x["policy"]=="open" and float(x["gate"])==20]
                close(st["stable"],tps)
                rate=ds.d_sources()[c]["rate"] if actual else .75
                close(rate,st["rate"])
                active=float(st["active"])
                b=math.ceil(active/k[5])
                assert b<=ds.memory(k)["memory_dp"]
                jobs=[(dict(x,acceptance=rate),w) for x,w in gpu.shapes(k,b)]
            else:
                jobs=[(x,1.) for x in ds.p_groups(k)[0]]
            meta=dict(**fields(c),mode=mode,layout=layout,mtp=rate,active=active,local_batch=b)
            cases.append(dict(**meta,measured_tps=float(r["observed"]),measured_pass=r["observed_pass"],
                              predicted_tps=tps,clients=int(st["clients"] if d else r["old_clients"])))
            for j,(row,w) in enumerate(jobs):
                for i,(begin,end) in enumerate(row["stage_layers"]):
                    parts=gpu.operators(row,i)
                    s=schedule(wire(row,i),parts,"target")
                    total=0.
                    for p in parts:
                        name=p["name"]
                        metrics=rates(c,p["section"],name,*work(p),p.get("bits"))
                        n=p["calls"]
                        total+=metrics["us"]*n
                        detail.append(dict(**meta,stage=i,layer_begin=begin,layer_end_exclusive=end,
                            position=j,history=row["history"],query=row["query"],weight=w,
                            section=p["section"],op=name,family=p["family"],calls=n,shape=geometry(p,row),
                            **metrics,host_bytes=p.get("host_bytes",0)/n,
                            weighted_ms=metrics["us"]*n*w/1000))
                    close(total/1000,s["kernel_ms"])
    return cases,detail


def aggregate(detail):
    groups=defaultdict(list)
    for x in detail:
        groups[tuple(x[k] for k in ("model","hw","case","mode","op"))].append(x)
    out=[]
    for (m,h,t,mode,op),xs in groups.items():
        x=xs[0]
        assert all(y["dtype"]==x["dtype"] for y in xs)
        def total(k):
            return sum(y[k]*y["calls"]*y["weight"] for y in xs)
        count=sum(y["calls"]*y["weight"] for y in xs)
        a=[total(z)/count for z in ("cube_flops","vector_ops","hbm_bytes","us")]
        bits=16 if x["dtype"]=="BF16" else 8
        out.append(dict(**fields((m,h,t)),mode=mode,layout=x["layout"],op=op,section=x["section"],
                        calls=count,weighted_ms=total("us")/1000,
                        **rates((m,h,t),x["section"],op,*a,bits),host_bytes=total("host_bytes")/count))
    return out


def pair(c,sec,op,shape,source,kind,n,actual,sim,bits=None,notes=""):
    # Both sides use the same useful work unless byte traffic changed by fusion.
    a=rates(c,sec,op,*actual,bits)
    s=rates(c,sec,op,*sim,bits)
    result=dict(**fields(c),tp=engine.anchor(c)[3],section=sec,op=op,shape=shape,
                source=source,comparison=kind,records=n,notes=notes,
                dtype=s["dtype"],peak_tops=s["peak_tops"],vec_peak_tops=s["vec_peak_tops"],
                hbm_tib_s=s["hbm_tib_s"],speedup=a["us"]/s["us"])
    for key in ("us","mfu_pct","vec_pct","mbu_pct","cube_flops","vector_ops","hbm_bytes"):
        result["measured_"+key]=a[key]
        result["sim_"+key]=s[key]
        if key.endswith("pct"):
            result[key[:-4]+"_delta_pp"]=s[key]-a[key] if a[key] is not None and s[key] is not None else None
    if kind=="边界不同":
        for k in ("speedup","mfu_delta_pp","mbu_delta_pp","vec_delta_pp"):
            result[k]=None
    return result


def matrix_pair(c,op,n,us,extra,count,source,kind="矩阵",notes=""):
    tp,pp,dp=engine.anchor(c)[3:6]
    x=mat._matrix(*c[:2],tp,dp,n,op,True)
    y=mat._one(*c[:2],tp,dp,n,op)
    raw=x["hbm_bytes"]
    if extra is not None:
        # Unfused SwiGLU reads BF16 and writes quantized activations.
        raw+=x["rows"]*x["n"]*(2+33/64)
        notes+=" 含独立 SwiGLU"
    return pair(c,"matrix",op,f"T{n} "+matrix_shape(y),source,kind,count,
                (x["flops"],0,raw,us+(extra or 0)),
                (y["flops"],0,y["hbm_bytes"],y["target_us"]),y["bits"],notes.strip())


def matrices():
    swiglu=defaultdict(list)
    for m,t,rank,op,n,cap,count,us,mac,vec in json.loads((RESULT.parent/"matrix_a5.json").read_bytes())["samples"]:
        if op in ("swiglu","shared_swiglu"):
            swiglu[m,t,n,op].append(us)
    bins=defaultdict(list)
    for x in mat.samples():
        n=x["capacity"] if x["op"]=="Head" else x["tokens"]
        bins[(x["model"],x["hw"],x["case"]),x["op"],n].append(x)
    for (c,op,n),xs in sorted(bins.items()):
        us=median(x["actual_us"] for x in xs)
        plus=None
        kind="矩阵"
        notes=""
        if op in ("GMM1","Shared_up") and c[1]=="A5":
            plus=median(swiglu[c[0],c[2],n,"swiglu" if op=="GMM1" else "shared_swiglu"])
            kind="分核合计"
        if op=="Shared_up" and c[1]=="A3":
            kind="边界不同"
            notes="实测仅上投影，目标含门控激活"
        if op.startswith("GMM"):
            notes+=" 均衡路由等效行"
        if op=="HC":
            notes+=" 两个低秩方向合计"
        yield matrix_pair(c,op,n,us,plus,len(xs),"matrix_a5" if c[1]=="A5" else "a3_ops",kind,notes)
    # Independent hot-prefix capture. Never use the 1536-block D file.
    for x in kernels.observation_evidence():
        if x["case"]!="P3" or x["op"] not in ("GMM1","GMM2"):
            continue
        layout=json.loads(x["layout"])
        n=sum(q*b for q,end,b in layout)
        op=x["op"]
        yield matrix_pair(("Q4","A5","P3"),op,n,x["observed_us"],0. if op=="GMM1" else None,
                          x["samples"],"486t_P3","分核合计" if op=="GMM1" else "矩阵",
                          "均衡路由等效行 "+"+".join(str(v[0]) for v in layout))


def attention_pair(c,op,layout,actual,count,src,kind,notes="",draft=0):
    # layout contains (query, effective context end, local batch).
    d=c[2][0]=="D"
    rate=ds.d_sources()[c]["rate"] if d else .75
    target=[0.]*4
    io=0.
    for q,end,b in layout:
        row=dict(**fields(c),tp=engine.anchor(c)[3],query=q,b=b,history=end-q,acceptance=rate)
        p=att.estimate(row,op,1,bool(draft),q)
        for j,v in enumerate(work(dict(p,section="attention"))):
            target[j]+=v
        io+=p["slow_bytes"]
    name=("first_draft_" if d and draft==1 else "draft_" if draft else "")+op
    shape=" + ".join(f"B{b} Q{q} L{end}" for q,end,b in layout)
    return pair(c,"attention",name,shape,src,kind,count,(*target[:2],io,actual),target,notes=notes)


def attention():
    # Includes the short P tails omitted by the 4.8 holdout.
    bins=defaultdict(list)
    for x in ds.read(ROOT/"a3_752t/operators.csv"):
        if x["op"] in ("QSA","GDN","Indexer","GDN_commit"):
            bins[kernels.CASES[x["case"]],int(x["q"]),int(x["seq_est"]),int(x["local_batch"]),
                 int(x["graph_batch"]),x["op"]].append(float(x["actual_us"]))
    for (t,q,end,b,g,op),xs in bins.items():
        if op=="GDN_commit":
            continue
        us=median(xs)
        note=f"图档 {g}，按活跃 B 估算" if t[0]=="D" else ""
        if t[0]=="D" and op=="GDN":
            us+=median(bins[t,q,end,b,g,"GDN_commit"])/10
            note+="，含 1/10 状态提交"
        yield attention_pair(("Q4","A3",t),op,[(q,end,b)],us,len(xs),"a3_ops",
                             "上下文估计" if t[0]=="D" else "分块",note)
    for x in kernels.observation_evidence():
        if x["hw"]!="A5" or x["op"] not in att.OPS:
            continue
        layout=json.loads(x["layout"])
        kind="分块"
        note=""
        if x["case"][0]=="D":
            kind="上下文估计"
            note=f'块长 1152，图档 {layout[0][2]}，按活跃 B 估算'
            layout[0][2]=x["active"]
        elif len(layout)>1:
            kind="混合分块近似"
            note="按各段独立调用求和，含多次派发"
        yield attention_pair(("Q4","A5",x["case"]),x["op"],layout,x["observed_us"],x["samples"],
                             "486t_P" if x["case"][0]=="P" else "A5_cycles",kind,note)
    # Measured raw main kernel duration across layers, not exclusive wall time.
    bins=defaultdict(list)
    for x in kernels.profile_bins():
        if x["model"]=="Q38" and x["op"] in att.OPS:
            bins[x["case"],x["op"],x["tokens"],x["pages"],x["active"],x["slots"]].append(x)
    for (t,op,n,pages,active,slots),xs in sorted(bins.items()):
        c=("Q38","A5",t)
        if t[0]=="D":
            q,b,end=3,active,ds.model.LENGTH[t]+512
            note=f"图档 {slots}，按活跃 B 估算"
        elif active==1:
            q,b=n,1
            histories=[h for a in aux._data()["ranks"] if a["model"]==c[0] and a["case"]==t
                       for length,h,samples in a["cycle_shapes"] if length==n for _ in range(samples)]
            end=pages*128 if pages else n+round(median(histories))
            note="页数乘 128 估计结束位置" if pages else "历史取同长度分桶中位，GDN 只区分有无历史"
        else:
            # The packed lengths are unknown. Keep the original observation
            # out of shape comparisons rather than inventing a partition.
            continue
        us=median(x["median_ms"] for x in xs)*1000/(36 if op=="GDN" else 12)
        yield attention_pair(c,op,[(q,end,b)],us,len(xs),"A5_cycles","上下文估计",note)
    for x in att.SNAP["drafts"]:
        t=x["case"]
        c=x["model"],"A5",t
        if t[0]=="D":
            q=3 if x["pass_no"]==1 else 1
            b=int(x["draft_tokens"]/q)
            end=ds.model.LENGTH[t]+512
        else:
            q,b=round(x["draft_tokens"]),1
            lengths=[history+n for y in aux._data()["ranks"] if (y["model"],y["case"])==(c[0],t)
                     for n,history,count in y["cycle_shapes"] for _ in range(count)]
            end=max(q,round(median(lengths)))
        yield attention_pair(c,x["op"],[(q,end,b)],x["draft_us"],x["n"],"A5_draft",
                             "草稿近似","实测中位数，图行数与上下文取代表值",x["pass_no"])


def aux_parts(c,n,history=0):
    k=engine.anchor(c)
    row=dict(ds.graphs()[k][0])
    d=c[2][0]=="D"
    if d:
        assert n%(ds.MTPS[c[1]]+1)==0
    q=ds.MTPS[c[1]]+1 if d else n
    row.update(query=q,b=n//q,history=history,first_draft_q=q)
    result={}
    for i in range(k[4]):
        for p in aux.parts(row,i):
            if p["name"].startswith("aux_"):
                result[p["name"]]=dict(p,section="aux")
    return result


def aux_pair(c,n,p,us,count,src,kind,notes=""):
    flops,vec,traffic,time=work(p)
    raw=traffic+p["elided_bytes"]/p["calls"]
    return pair(c,"aux",p["name"],f'{n} '+p["kernels"],src,kind,count,
                (flops,vec,raw,us),(flops,vec,traffic,time),notes=notes)


def auxiliary():
    bins=defaultdict(list)
    shapes=set()
    for r in aux._data()["ranks"]:
        c=r["model"],"A5",r["case"]
        for n,history,count in r["cycle_shapes"]:
            shapes.add((c,n))
        for op,n,count,q1,mid,q3 in r["bins"]:
            if op!="Launch" and n:
                bins[c,op,n].append(mid)
    for c,n in sorted(shapes):
        for name,p in aux_parts(c,n).items():
            ops=p["kernels"].split("+")
            # Mixed widths, uncertain token scopes, or a different route.
            if any(z in ops for z in ("IndexQuant","RMS","Argmax","Reject","LogitStats","Sample","Store")):
                continue
            if c[0]=="Q38" and c[2][0]=="P" and name in ("aux_gate_topk","aux_local_dispatch","aux_local_combine"):
                continue
            def width(op):
                return math.ceil(n/2) if op=="Quant" and c[0]=="Q38" and name=="aux_shared_input" else n
            if name=="aux_qsa_gate_quant":
                continue
            sets=[bins.get((c,op,width(op))) for op in ops]
            if not all(sets):
                continue
            us=sum(median(v) for v in sets)
            kind="辅助分核合计" if len(sets)>1 else "辅助分桶"
            yield aux_pair(c,"T"+str(n),p,us,min(map(len,sets)),"A5_aux",kind,
                           "按周期图行分桶，可能混合草稿或不同层")
    for (c,op,n),xs in sorted(bins.items()):
        if op=="Restore" and c[2][0]=="P":
            p=aux_parts(c,8192,n)["aux_kv_restore"]
            yield aux_pair(c,f"Lhist{n}",p,median(xs),len(xs),"A5_aux","辅助分桶")
    for (m,h,op),items in aux._anchors().items():
        if h!="A3" or op!="HCCombine":
            continue
        for t in sorted(set(x[4] for x in items)):
            group=[x for x in items if x[4]==t]
            n=group[0][5]
            c=m,h,kernels.CASES[t]
            p=aux_parts(c,n)["aux_hc_combine"]
            yield aux_pair(c,f"T{n}",p,median(x[1] for x in group),len(group),"A3_aux","辅助分桶",
                           "按归档代表行数估算")
    c=("Q4","A5","P3")
    layouts={r["step"]:json.loads(r["layout_q_end_count"]) for r in ds.read(A5/"workloads.csv")
             if r["case"]=="p90"}
    for r in ds.read(A5/"auxiliary.csv"):
        if r["case"]!="p90":
            continue
        name={"_hc_combine_final_rowpair_kernel":"aux_hc_combine","_restore_pages":"aux_kv_restore",
              "_scatter_current":"aux_kv_scatter"}.get(r["op"])
        layout=layouts[r["step"]]
        if not name or (name=="aux_kv_restore" and len(layout)>1):
            continue
        n=sum(q*b for q,end,b in layout)
        history=layout[0][1]-layout[0][0] if len(layout)==1 else 0
        p=aux_parts(c,n,history)[name]
        yield aux_pair(c,f'T{n} step{r["step"]}',p,float(r["actual_us"]),1,"486t_aux","辅助分桶",
                       f"历史 {history}" if history else "混合分块按总行数")


def standalone():
    """Unfused calibration buckets, independent of fused operator comparisons."""
    for bucket,x in enumerate(aux.evidence(),1):
        m,h,t,op,n=(x[k] for k in ("model","hw","case","op","rows"))
        c=m,h,kernels.CASES[t] if h=="A3" else t
        tp=engine.anchor(c)[3]
        b,f,host=aux._work(m,h,tp,t.startswith("D"))[op]
        unit=host or aux._floor(h,b,f)
        rows=x["x"]/unit
        close(aux._reference(m,h,t,op,n),x["x"])
        raw=(0,f*rows,b*rows)
        yield dict(pair(c,"aux",op,f"T{n}", "A3_aux" if h=="A3" else "A5_aux",
                        "独立核拟合",x["calls"],(*raw,x["median_us"]),(*raw,x["model_us"])),
                   equivalent_rows=rows,host_bytes=host*rows,bucket=bucket)
    c=("Q4","A5","P3")
    sizes={r["step"]:int(r["graph_tokens"]) for r in ds.read(A5/"workloads.csv") if r["case"]=="p90"}
    for r in ds.read(A5/"auxiliary.csv"):
        if r["case"]!="p90" or r["op"]!="UnionSparseGen":
            continue
        n=sizes[r["step"]]
        b,f,host=aux._work("Q4","A5",1,False)["Union"]
        _,launch,slopes=aux._fit("Q4","A5","Union")
        us=launch+slopes[1]*aux._reference("Q4","A5","P3","Union",n)
        raw=(0,f*n,b*n)
        yield dict(pair(c,"aux","Union",f'T{n} step{r["step"]}',"486t_aux","独立核拟合",
                        int(r["calls"]),(*raw,float(r["actual_us"])),(*raw,us)),
                   equivalent_rows=n,host_bytes=host*n,bucket=bucket+1+int(r["step"]))


def case(x):
    return x["model"],x["hw"],x["case"]


def verify(cases,detail,pairs):
    assert len(cases)==28 and set(map(case,cases))==set(CASES)
    archive={case(x):x for x in ds.read(PREV/"results/bridge.csv")}
    for x in cases:
        r=archive[case(x)]
        close(r["observed"],x["measured_tps"])
        actual=x["mode"]=="actual"
        close(r["actual" if actual else "fixed75"],x["predicted_tps"])
        assert x["layout"]==r["actual_layout" if actual else "fixed_layout"]
        close(x["clients"],r["actual_clients" if actual else "fixed_clients"])
        if actual:
            close(r["actual_rate"],x["mtp"])
    winners={}
    for r in ds.read(RESULT/"operators.csv"):
        if "selected" in r["selection"]:
            k=(case(r),int(r["stage"]),int(r["history"]),int(r["query"]),int(r["b"]),r["name"])
            assert k not in winners
            winners[k]=r
    for x in detail:
        if x["mode"]=="actual":
            continue
        r=winners.pop((case(x),x["stage"],x["history"],x["query"],x["local_batch"] or 1,x["op"]))
        close(x["calls"],r["calls"])
        close(x["weight"],r["weight"])
        close(x["us"]*x["calls"]/1000,r["target_ms"])
        for field,value in [("flops",x["cube_flops"]+x["vector_ops"]),("hbm_bytes",x["hbm_bytes"])]:
            assert math.isclose(value*x["calls"],float(r[field]),abs_tol=1e-5,rel_tol=1e-10)
    assert not winners
    for r in ds.read(PREV/"results/shape_check.csv"):
        z,=[x for x in pairs if case(x)==case(r) and x["op"]==r["op"] and
            x["shape"].startswith("T"+str(int(float(r["tokens"])))+" ")]
        close(r["target_us"],z["sim_us"])
        if z["op"]!="Shared_up" or z["hw"]=="A3":
            close(r["reference_us"],z["measured_us"])
    print("Verified 28 endpoints, selected kernels and 4.11 timing references.")


def fmt(x,places=2):
    return "—" if x is None else f"{x:,.{places}f}"


def arrow(x,k):
    a,s=x["measured_"+k],x["sim_"+k]
    if a is None and s is None:
        return "—"
    return fmt(a)+(" / " if x["comparison"]=="边界不同" else " → ")+fmt(s)


def table(header):
    return ["","| "+" | ".join(header)+" |","|"+"---|"*len(header)]


def line(*values):
    return "| "+" | ".join(map(str,values))+" |"


def legend(x):
    if x["mode"]=="both":
        return "纯 P"
    return ("实测采信率 " if x["mode"]=="actual" else "固定采信率 ")+fmt(x["mtp"]*100)+"%"


def gap(c):
    if c[:2]==("Q38","A3"):
        return "现有汇总无法还原各算子的形状和单次耗时。"
    return "缺少这组 PC90 的独立算子计时。"


def page(c,cs,ops,ps,stand):
    r=cs[0]
    tag="通过" if r["measured_pass"]=="True" else "未通过"
    out=["# "+text(c),"","[返回 20 组总表](README.md) · [计算方法和证据说明](../README.md)","",
         f'每物理卡实测 {fmt(r["measured_tps"])} TPS，{tag}时延门槛。'
         +("纯 P 按输入计。" if c[2][0]=="P" else "纯 D 按 stable 有效输出计。")]
    out+=table(["仿真","布局","客户端数","活跃请求","每 DP 批量","TPS/卡","较实测"])
    for x in cs:
        out.append(line(legend(x),x["layout"],x["clients"],fmt(x["active"]),x["local_batch"] or "—",
                        fmt(x["predicted_tps"]),f'{100*(x["predicted_tps"]/r["measured_tps"]-1):+.1f}%'))
    out+=["","## 在采样形状下对比",""]
    n=Counter(p["op"] for p in ps)
    if ps:
        out+=[f'原布局 {gpu.layout(engine.anchor(c))}。{len(ps)} 条记录覆盖 {len(n)} 个算子或算子组。'
              "左侧按实测耗时折算，右侧为按采样形状重算的工程目标。两侧流量按各自实现估算。"
              "斜线表示边界不同，横线表示不适用。倍数为实测耗时除以目标耗时。"
              "上下文、混合分块、草稿、辅助分桶均含近似，详见 [CSV](pairs.csv)。"]
        out+=table(["算子","形状","μs","MFU %","MBU %","向量 %","倍数","口径","备注"])
        for x in ps:
            out.append(line(x["op"],x["shape"],arrow(x,"us"),arrow(x,"mfu_pct"),arrow(x,"mbu_pct"),
                            arrow(x,"vec_pct"),fmt(x["speedup"]),x["comparison"],x["notes"] or ""))
    else:
        out+=[gap(c)+"算子实测留空。下方仅列仿真。"]
    if stand:
        out+=["",f"另有 {len(stand)} 条[独立辅助核数据](auxiliary.csv)。分桶拟合与上表存在样本重叠，不累加。"]
    out+=["","## 4.11 最优布局逐算子仿真","",
          "单次值按调用次数及位置加权。累计毫秒为各 PP 段的核时之和。样本列为上表该名称的记录数，形状、并发和布局可能与最优点不同。"
          "向量辅助核不计 Cube MFU，纯搬运只列 MBU。"]
    for x in cs:
        out+=["","### "+legend(x)]
        out+=table(["算子","计算路径","调用","单次 μs","累计 ms","MFU %","MBU %","向量 %","样本"])
        for a in ops:
            if a["mode"]==x["mode"]:
                out.append(line(a["op"],a["dtype"],fmt(a["calls"],0),fmt(a["us"]),fmt(a["weighted_ms"],3),
                                fmt(a["mfu_pct"]),fmt(a["mbu_pct"]),fmt(a["vec_pct"]),n[a["op"]] or "—"))
    return "\n".join(out)+"\n"

def publish(out):
    if not __debug__:
        raise RuntimeError("Run without -O to retain validation.")
    manifest=json.loads((PREV/"results/manifest.json").read_bytes())
    assert check_io()==manifest["upstream"]
    for filename,digest in manifest["files"].items():
        assert hashlib.sha256((PREV/"results"/filename).read_bytes()).hexdigest()==digest
    targets()
    cases,detail=simulation()
    operators=aggregate(detail)
    pairs=list(matrices())+list(attention())+list(auxiliary())
    samples=list(standalone())
    for x in samples:
        x["warning"]="估算字节超峰值，勿用于定标" if x["measured_mbu_pct"]>100 else ""
    verify(cases,detail,pairs)
    for rows in (cases,operators,detail,pairs,samples):
        rows.sort(key=lambda x:CASES.index(case(x)))
        for x in rows:
            assert all(math.isfinite(v) for v in x.values() if isinstance(v,float))
    evidence=defaultdict(list)
    for x in pairs:
        evidence[case(x),x["op"]].append(x)
    sampled_cases=set(map(case,pairs))
    for x in operators:
        matched=evidence[case(x),x["op"]]
        x.update(profile_bins=len(matched),comparison="、".join(sorted({a["comparison"] for a in matched}))
                 or (gap(case(x)) if case(x) not in sampled_cases else "缺可匹配的独立计时"))
    assert set(map(case,operators))==set(CASES)
    assert set(map(case,pairs))==set(CASES)-{c for c in CASES if c[:2]==("Q38","A3") or
                                            (c[2]=="P3" and c[:2]!=("Q4","A5"))}
    assert all(x["measured_cube_flops"]==x["sim_cube_flops"] for x in pairs)
    out.mkdir(parents=True,exist_ok=False)
    index=["# 4.11 逐算子 MFU 与 MBU 对照","","[说明和复算](../README.md) · [算子对照](pairs.csv) · "
           "[独立辅助核](auxiliary.csv) · [最优布局](operators.csv) · [分块明细](shapes.csv) · [吞吐与覆盖](overview.csv)","",
           "点击场景查看具体算子。吞吐单位为 TPS/物理卡。纯 P 统计输入，两列目标相同。纯 D 统计 stable 有效输出。"
           "样本数按算子与形状分桶，包含近似和分核合计。覆盖按算子名去重，分母含草稿和辅助算子。"
           "未通过表示实测未满足严格时延门槛。"]
    index+=table(["场景","实测","时延","实测采信率下目标","固定 75% 目标","有计时的算子 / 仿真算子","计时分桶"])
    for c in CASES:
        cs,ops,ps,stand=[[x for x in rows if case(x)==c] for rows in (cases,operators,pairs,samples)]
        name=ident(c)+".md"
        (out/name).write_text(page(c,cs,ops,ps,stand),encoding="utf-8")
        for x in cs:
            names={a["op"] for a in ops if a["mode"]==x["mode"]}
            seen={a["op"] for a in ps}
            assert seen<=names,(c,seen-names)
            x.update(sim_ops=len(names),timed_ops=len(seen),timed_bins=len(ps),
                     comparable_bins=sum(a["speedup"] is not None for a in ps),
                     standalone_bins=len(stand),missing_reason="" if ps else gap(c))
        first=cs[0]
        index.append(line(f"[{text(c)}]({name})",fmt(first["measured_tps"]),
                          "通过" if first["measured_pass"]=="True" else "**未通过**",
                          fmt(first["predicted_tps"]),fmt(cs[-1]["predicted_tps"]),
                          f"{len(seen)} / {len(names)}",len(ps)))
    (out/"README.md").write_text("\n".join(index)+"\n",encoding="utf-8")
    for name,rows in [("overview",cases),("operators",operators),("shapes",detail),
                      ("pairs",pairs),("auxiliary",samples)]:
        ds.write(out,name,rows)
        print(name,len(rows))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True,help="New directory for CSV and Markdown")
    publish(parser.parse_args().out)
