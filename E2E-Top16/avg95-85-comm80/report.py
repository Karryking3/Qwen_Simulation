"""Summarize fixed service and per-node utilization from archived replay."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import math
import statistics

ROOT = Path(__file__).resolve().parent
KEY = ("model","hw","case","mode","comparison")

def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def index(path):
    return {tuple(r[x] for x in KEY):r for r in read(path) if r["scenario"]=="corrected"}

def write(path, rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def table(headers,rows):
    return "\n".join("| "+" | ".join(map(str,r))+" |" for r in [headers,["---"]*len(headers),*rows])

def num(v):
    return f"{float(v):,.3f}" if v not in ("",None) else "—"

def summarize(records,ref,nodes,metric):
    by=defaultdict(lambda:[0.,0.,0.,0.])
    scope=set()
    bmax=max(int(r["b"]) for r in records if r["layout"]==ref["layout"])
    b=min(bmax,max(1.,float(ref["avg_decode"])/int(ref["dp"]))) if ref["avg_decode"] else None
    for r in records:
        n=r["node"]
        if r["layout"]!=ref["layout"] or nodes is not None and n not in nodes:
            continue
        w=float(r["weight"])
        if b is not None:
            w*=max(0.,1-abs(b-int(r["b"])))
        if not w:
            continue
        scope.add(n)
        value=r[f"corrected_{metric}_pct"]
        field="cube_flops_per_call" if metric=="mfu" else "hbm_bytes_per_call"
        if value=="" or not float(r[field]):
            continue
        calls=w*int(r["calls"])
        elapsed=calls*float(r["corrected_us"])
        value=float(value)
        for i,x in enumerate((value*calls,calls,value*elapsed,elapsed)):
            by[n][i]+=x
    rows=list(by.values())
    if not rows:
        return None,None,None,0,len(scope)
    return (statistics.fmean(r[0]/r[1] for r in rows),sum(r[0] for r in rows)/sum(r[1] for r in rows),
            sum(r[2] for r in rows)/sum(r[3] for r in rows),len(rows),len(scope))

def main():
    configs=("boundary","boundary80","comm100","comm80")
    grids={c:index(ROOT/c/"service.csv") for c in configs}
    old=index(ROOT.parent/"target90-kv/comparisons.csv")
    old_published=index(ROOT.parent/"issue15-full20/eta85/service.csv")
    eta85_gate={(r["model"],r["hw"],r["case"],r["mode"],r["scope"]):r
                for r in read(ROOT.parent/"target90-kv/eta85_same_gate.csv")+read(ROOT/"eta85_mean_same_gate.csv")}
    means=[]
    comm=[]
    classes=[]
    constraints=[]
    service=[]
    ceilings=[]
    notes=defaultdict(list)
    for k,r in grids["boundary80"].items():
        before=old.get(k,{})
        baseline=grids["boundary"].get(k,{})
        edge=grids["comm80"].get(k,{})
        same=eta85_gate.get(k,{})
        published_scope=("researched" if k[2].startswith("P") else "researched_default_mean"
                         if k[0]=="Q38" else "researched_default_dispatch")
        published=old_published.get((*k[:4],published_scope),{})
        same_tps=same.get("eta85_same_gate_tps",before.get("old_eta85_same_gate_tps","") if k[2].startswith("P") else "")
        values=dict(zip(KEY,k),layout=r["layout"],load=r.get("rr") or r["clients"],boundary100_layout=baseline.get("layout",""),
            boundary100_load=baseline.get("rr") or baseline.get("clients",""),
            observed=r["historical_tps"] if k[3]!="fixed75" else "",eta85=before.get("old_eta85_published_tps",""),target90=before.get("tps",""),
            boundary100=baseline.get("tps",""),boundary80=r["tps"],boundary100_ms=baseline.get("mean_ms",""),
            boundary80_ms=r["mean_ms"],comm80=edge.get("tps",""),comm80_ms=edge.get("mean_ms",""),
            comm80_layout=edge.get("layout",""),comm80_load=edge.get("rr") or edge.get("clients",""),
            eta85_same_gate=same_tps,eta85_published_best=published.get("tps",""),kv_pass=r["kv_bound_pass"],upper=r["local_peak_or_upper"],capacity=r["kv_capacity_local"],local_mean=(float(r["avg_decode"])/int(r["dp"]) if r["avg_decode"] else None),
            admission=("均值满足，峰值未知" if k[-1]=="researched_default_mean" else
                       "极端上界仅作风险诊断，峰值未知" if k[0]=="Q38" and k[2].startswith("D") else
                       r["kv_bound_pass"]))
        if k[-1]=="researched_default_mean":
            values["eta85"]=same_tps
        for label in ("observed","eta85","target90","boundary100","eta85_same_gate"):
            prior=values[label]
            comparable=(k[-1]=="fixed_original" or label=="eta85_same_gate" or
                        label=="eta85" and k[-1]=="researched_default_mean")
            values["pct_vs_"+label]=(100*(float(r["tps"])/float(prior)-1) if r["tps"] and prior and comparable else None)
        service.append(values)
        if k[-1]!="fixed_original":
            continue
        cid="-".join(k[:3]); folder=cid+"-"+k[3]
        counter_net={}
        for c in configs:
            src=ROOT/c/folder
            tops=read(src/"top16.csv")
            records=read(src/"operators.csv")
            if c=="boundary":
                counter_net={tuple(x[v] for v in ("layout","b","query","history","stage")):
                             float(x["stage_exposed_ep_loss_ms"]) for x in records}
            own=grids[c][k]
            nodes={x["node"] for x in tops if x["corrected_us"] and x["charge_once"]=="True"}
            for scope,subset in (("全图",None),("Top16 去重节点",nodes)):
                for metric,target in (("mfu",95.),("mbu",85.)):
                    a,b,d,n,total=summarize(records,own,subset,metric)
                    means.append(dict(case=cid,mode=k[3],config=c,scope=scope,metric=metric,target=target,
                        equal_node=a,call_weighted=b,time_weighted=d,applicable=n,total=total,
                        coverage=100*n/total if total else None,gap=a-target if a is not None else None,
                        local_mean=float(own["avg_decode"])/int(own["dp"]) if own["avg_decode"] else None))
            if c=="boundary80":
                # Independently loosen the bounds to Cube, padded Cube and HBM.
                groups=defaultdict(list)
                weights=defaultdict(float)
                local=float(r["avg_decode"])/int(r["dp"]) if r["avg_decode"] else None
                for x in records:
                    kind=("冻结" if x["model_frozen"]=="True" else
                          "纯 Vector" if x["vector_class"].startswith("pure Vector") else
                          "矩阵" if x["local_k"] else "MIX 或其他")
                    groups[kind].append(x)
                    w=float(x["weight"])
                    if local is not None:
                        w*=max(0.,1-abs(max(1.,local)-int(x["b"])))
                    weights[x["node"]]+=w*int(x["calls"])*float(x["corrected_us"])
                duration=sum(weights.values())
                for kind,items in groups.items():
                    m=summarize(items,r,None,"mfu")
                    b=summarize(items,r,None,"mbu")
                    classes.append(dict(case=cid,mode=k[3],kind=kind,mfu=m[0],mbu=b[0],
                        mfu_nodes=m[3],mbu_nodes=b[3],top16_time_coverage_pct=
                        100*sum(weights[n] for n in sorted(nodes))/duration if duration else None))
                vector_roof=[]
                for x in records:
                    clock=max(float(x["physical_cube_us"]),float(x["physical_hbm_us"]),
                              float(x["tiled_us_model"] or 0))
                    for metric,field in (("mfu","physical_cube_us"),("mbu","physical_hbm_us")):
                        x["roof_"+metric]=100*float(x[field])/clock if clock else ""
                    vf=max(clock,float(x["baseline_us"])/1.5) if x["vector_class"].startswith("pure Vector") else clock
                    vector_roof.append(dict(x,corrected_mfu_pct=100*float(x["physical_cube_us"])/vf if vf else "",
                                           corrected_mbu_pct=100*float(x["physical_hbm_us"])/vf if vf else ""))
                roof=[dict(x,corrected_mfu_pct=x["roof_mfu"],corrected_mbu_pct=x["roof_mbu"]) for x in records]
                for metric,target in (("mfu",95.),("mbu",85.)):
                    a,b,d,n,total=summarize(roof,r,None,metric)
                    constrained=summarize(vector_roof,r,None,metric)[0]
                    ceilings.append(dict(case=cid,mode=k[3],metric=metric,target=target,
                        vector_1_5x_upper=constrained,
                        equal_node_upper=a,applicable=n,total=total,unconstrained_gap=a-target if a is not None else None,
                        vector_1_5x_gap=constrained-target if constrained is not None else None))
                counts=Counter(x["restriction"] for x in records)
                constraints.extend(dict(case_mode=folder,rule=rule,shape_operator_records=count)
                                   for rule,count in counts.most_common())
                notes[cid].append((k[3],tops))
                seen=set()
                for x in records:
                    shape=tuple(x[v] for v in ("layout","b","query","history","stage"))
                    if shape not in seen:
                        seen.add(shape)
                        comm.append(dict(case=cid,mode=k[3],layout=shape[0],b=shape[1],query=shape[2],history=shape[3],
                            stage=shape[4],raw_comm_delta_ms=x["communication_delta_ms"],
                            ep_overlap_delta_ms=float(x["stage_exposed_ep_loss_ms"])-counter_net[shape],
                            total_exposed_delta_ms=float(x["communication_delta_ms"])+float(x["stage_exposed_ep_loss_ms"])-counter_net[shape]))
    write(ROOT/"operator_means.csv",means)
    write(ROOT/"physical_upper.csv",ceilings)
    write(ROOT/"services.csv",service)
    write(ROOT/"communication.csv",comm)
    write(ROOT/"roofline_classes.csv",classes)
    write(ROOT/"operator_constraints.csv",constraints)
    def avg(rows):
        return table(("场景","采信","运行","范围","指标","目标","等权","调用加权","耗时加权","覆盖","差额 pp"),
             [(r["case"],r["mode"],r["config"],r["scope"],r["metric"],*(num(r[x]) for x in
               ("target","equal_node","call_weighted","time_weighted")),f'{r["applicable"]}/{r["total"]}',num(r["gap"])) for r in rows])
    cols=("场景或采信档","布局","RR 或客户端","实测","上版 80/75","90%","边界通信1.0×","本轮可达边界 0.8×","较实测 %","较80/75 %","较90% %","TTFT/TPOT ms","本轮 95/85 逐核目标 0.8× TPS/卡","逐核提案时延 ms")
    def fixed(prefix,r):
        return (prefix,r["layout"],r["load"],*(num(r[x]) for x in
                ("observed","eta85","target90","boundary100","boundary80","pct_vs_observed","pct_vs_eta85","pct_vs_target90","boundary80_ms","comm80","comm80_ms")))
    cases=ROOT/"cases"
    cases.mkdir(exist_ok=True)
    summary=[]
    scope_label={"fixed_original":"原布局固定回放","researched":"筛选前择优",
                 "researched_kv":"KV容量筛选","researched_default_dispatch":"KV与调度筛选",
                 "researched_default_mean":"平均驻留筛选（峰值缺证）"}
    for cid, modes in sorted(notes.items()):
        local=[r for r in service if "-".join(r[x] for x in KEY[:3])==cid]
        original=[r for r in local if r["comparison"]=="fixed_original"]
        actual=next(r for r in original if r["mode"]!="fixed75")
        summary.append(fixed(f"[{cid}](cases/{cid}.md)",actual))
        page=[f"# {cid}","[返回总览](../README.md) · [审阅](../REVIEW.md)",
              "## 1. 原布局原负载",table(cols,[fixed(r["mode"],r) for r in original]),"## 2. Top16 算子耗时与硬件利用率明细","同形状、同调用对照。MFU 仅按逻辑 Cube 工作量反推。算子来源与归档计量边界见第五节。"]
        for mode,tops in modes:
            page += [("### 固定 75% 采信率" if mode=="fixed75" else "### 原采信率" if mode=="actual" else "### Prefill"),table(("排名节点","算子及来源","图基准 μs","本次 μs","MFU 前后 %","MBU 前后 %"),
                [(f'{r["rank"]} {r["node"] or "未映射"}',f'{r["display_name"]}〔{r["name_kind"]}〕'+
                  (" · 共价，累计只计一次" if r["charge_once"]=="False" else " · 无独立图价" if not r["corrected_us"] else ""),num(r["baseline_us"]),num(r["corrected_us"]),
                  num(r["historical_mfu_pct"])+" → "+num(r["corrected_mfu_pct"]),
                  num(r["historical_mbu_pct"])+" → "+num(r["corrected_mbu_pct"])) for r in tops])]
        page+=["## 3. 择优与 KV 诊断",table(("口径","采信","1.0× 布局","1.0× 负载","0.8× 布局","0.8× 负载","逐核0.8× 布局","逐核0.8× 负载","逐核0.8× TPS/卡","旧η85同门槛 TPS/卡","通信1.0× TPS/卡","通信0.8× TPS/卡","时延 ms","单DP平均驻留","峰或风险上界","单DP容量","容量口径"),
              [((("保守风险诊断（单DP全客户端·仅KV）" if r["comparison"]=="researched_kv" else "保守风险诊断（单DP全客户端·KV+默认调度）") if cid.startswith("Q38") and r["comparison"] in ("researched_kv","researched_default_dispatch") else scope_label[r["comparison"]]),r["mode"],r["boundary100_layout"],r["boundary100_load"],r["layout"],r["load"],r["comm80_layout"],r["comm80_load"],num(r["comm80"]),num(r["eta85_same_gate"]),num(r["boundary100"]),num(r["boundary80"]),num(r["boundary80_ms"]),
                num(r["local_mean"]),("—" if r["comparison"]=="researched_default_mean" else r["upper"]),r["capacity"],r["admission"]) for r in local]),
              "通信两档独立择优，净影响只比较固定回放。Q38 全组客户端压单 DP 仅用于容量风险诊断。连续平均驻留筛选也仅为条件估算，实际峰值未知。固定回放尚未证明峰值可行。",
              "## 4. 算子平均值",avg([r for r in means if r["case"]==cid]),"## 5. 原始来源"]
        for mode,_ in modes:
            path=f"../boundary80/{cid}-{mode}"
            page.append(f"[{mode} 算子与来源]({path}/operators.csv)"+(f" · [KV 账]({path}/kv_budget.csv)" if "-D" in cid else ""))
        (cases/f"{cid}.md").write_text("\n\n".join(page)+"\n")
    assert len(summary)==20 and sum(len(t) for items in notes.values() for _,t in items)==448
    groups=[]
    for m in ("Q4","Q38"):
        for h in ("A3","A5"):
            anchor=f"combo-{m.lower()}-{h.lower()}"
            groups.extend([f'<a id="{anchor}"></a>',f"## {m} × {h}",
                 " · ".join(f"[{c}](cases/{m}-{h}-{c}.md)" for c in ("P1","P2","P3","D1","D2"))])
    (ROOT/"README.md").write_text("\n\n".join(["# 算子平均 MFU95 / MBU85 · 通信 0.8×",
        "[总审阅](REVIEW.md) · [服务数据](services.csv) · [算子平均](operator_means.csv) · [通信数据](communication.csv)",
        "P 为逻辑输入 TPS/物理卡，D 为稳态有效输出 TPS/物理卡。本次扩大到全图定价，较历史模型的变化包含覆盖范围改变。主表采用原布局、原负载及 D 原采信率。",
        " · ".join(f"[{m} × {h}](#combo-{m.lower()}-{h.lower()})" for m in ("Q4","Q38") for h in ("A3","A5")),
        "## 20 组固定负载","95/85 列为逐核目标情景，可达边界列为在同一通信倍率下放宽计算和显存带宽目标后所得的模型结果。算子平均目标的可达性见下方审阅。",table(cols,summary),
        "## 同准入布局与负载择优对照",
        table(("场景","旧η85发布择优 TPS/卡","旧η85同门槛 TPS/卡","边界1.0× TPS/卡","边界0.8× TPS/卡","较旧η85同门槛 %","1.0× 布局","1.0× 负载","0.8× 布局","0.8× 负载","逐核0.8× 布局","逐核0.8× 负载","逐核0.8× TPS/卡","容量口径"),
              [("-".join(r[x] for x in KEY[:3]),num(r["eta85_published_best"]),num(r["eta85_same_gate"]),num(r["boundary100"]),num(r["boundary80"]),
                num(r["pct_vs_eta85_same_gate"]),r["boundary100_layout"],r["boundary100_load"],r["layout"],r["load"],r["comm80_layout"],r["comm80_load"],num(r["comm80"]),r["admission"]) for r in service if r["mode"]!="fixed75" and
               r["comparison"]==("researched" if r["case"].startswith("P") else "researched_default_mean" if r["model"]=="Q38" else "researched_default_dispatch")]),
        "通信两档独立择优，布局和负载可以不同。通信净影响只比较原布局原负载的固定回放。Q38 D 的同准入对照为连续平均驻留情景，峰值未知。全客户端单DP上界仅见案例页风险表。",
        "## 固定负载通信隔离对照",
        table(("场景","原布局","原负载","1.0× TPS/卡","0.8× TPS/卡","通信变化 %","1.0× 时延 ms","0.8× 时延 ms"),
              [("-".join(r[x] for x in KEY[:3]),r["layout"],r["load"],num(r["boundary100"]),num(r["boundary80"]),
                num(r["pct_vs_boundary100"]),num(r["boundary100_ms"]),num(r["boundary80_ms"]))
               for r in service if r["comparison"]=="fixed_original" and r["mode"]!="fixed75"]),
        "## 固定 75% 采信率敏感性",
        table(cols,[fixed("-".join(r[x] for x in KEY[:3]),r) for r in service if r["mode"]=="fixed75" and r["comparison"]=="fixed_original"]),
        *groups])+"\n")
    (ROOT/"REVIEW.md").write_text("\n\n".join(["# 95/85 与通信 0.8× 仿真审阅","[返回总览](README.md)",
        "## 20 组同条件对照","95/85 列为逐核目标情景，可达边界列为在同一通信倍率下放宽计算和显存带宽目标后所得的模型结果。算子平均目标的可达性见下方审阅。",table(cols,summary),
        "## 本轮校准做了哪些变动",
        "本轮覆盖全图，上版 80/75 与 90% 仅重定价历史 Top16。跨版变化同时包含范围扩大、物理边界放开和通信倍率变化。节点内按形状及调用数加权，适用节点再等权。Cube 工作量为零的节点不计 MFU，HBM 字节为零的节点不计 MBU。缺失保留在覆盖分母，低值未删。历史 HC 末次及草稿 mixer 留在原服务成本中，算子率样本排除这些缺少独立拆价的调用。D 平均值用固定负载的平均局部驻留插值，Q4 服务时延仍按归档轨迹回放。Top16 按节点去重，共价槽只计一次。节点限制原因见 [约束审计](operator_constraints.csv)，含与不含 Vector 1.5× 最低工作时间的独立宽松上界见 [物理上界](physical_upper.csv)。",
        "boundary 使用物理峰值与既定工程保护。各场景边界及平均差额列于下表，95/85 屋顶参数本身不代表平均达标。边界参数只放宽计算和 HBM 的目标下限，仍保留分块、固定截距、Vector、独立串行和冻结成本。边界平均是给定形状和现有模型保护下的条件上界。",
        avg([r for r in means if r["scope"]=="全图" and r["mode"]!="fixed75"]),
        "## 可达性与计时覆盖",
        table(("场景","指标","宽松上界 %","加 Vector 1.5× 下限 %","目标 %"),
            [(r["case"],r["metric"],num(r["equal_node_upper"]),num(r["vector_1_5x_upper"]),num(r["target"]))
             for r in ceilings if r["mode"]!="fixed75"]),
        "MFU 首先受逻辑与填充 Cube 及 HBM 共同下限约束。MBU 在纯 Vector 保留最低 old/1.5 后全部低于目标。固定项、独立串行及冻结项进一步限制模型结果。",
        "[矩阵、MIX、纯 Vector 与冻结节点对照及 Top16 的建模时长覆盖](roofline_classes.csv)。覆盖分母为计入算子率的建模时长，无独立拆价的 HC 余次和草稿 mixer 已保留在服务原价内。"
        "例如 Q4 A3 D128K 的 B17 中，主干、首草稿、后草稿 HC 分别有 81/3/6 次，其中 80/2/4 次进算子率账。",
        "来源标注中，实测是原 profiling 对应名称，模型是归档图定价，迁移是跨形状或平台的代理，缺证表示保留原成本或缺独立图价。详见每案算子原文与 [约束审计](operator_constraints.csv)。",
        "## 通信与复算",
        "EP/TP 有效带宽乘 0.8，启动与跳数延迟保持，EP 遮蔽按新时间重结算。PP 首份及附加 payload 均调整带宽项，启动保持归档值。AG/RS 经验整项缺独立启动拆分，保持归档值，HBM 不参与。链路参数来源为归档 comm._link。见 [各平台新旧有效带宽](link_parameters.csv)、[每步暴露增量](communication.csv) 与 [逐 rank KV 账](../target90-kv/kv_rank_ledger.csv)。",
        "Q38 A5 P 主干 AG/RS 若假定整项中带宽占比从 0% 到 100%，设计侧独立敏感性回放给出 TPS/卡：P16K 13,614.162–13,620.120，P128K 12,037.200–12,044.478，P128K PC90 101,243.250–101,269.036。正式边界保留归档整项。",
        "复算前把脚本复制到 E2E-Top16 下新的同级空目录，保留归档及旧版依赖的相对路径。执行 python3 -B replay_eta85_mean.py，并对四套配置执行 python3 -B run.py --comm 1 --boundary --out boundary、python3 -B run.py --comm 1 --out comm100、python3 -B run.py --comm .8 --out comm80，python3 -B run.py --comm .8 --boundary --out boundary80，然后执行 python3 -B report.py。"])+"\n")

if __name__=="__main__":
    main()
