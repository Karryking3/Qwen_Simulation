"""Verify the target90 run and render report pages from its CSVs."""
from pathlib import Path
import csv
import hashlib
import io
import json
import subprocess
from collections import Counter

HERE=Path(__file__).resolve().parent
DATA=HERE/"data"
REPO=HERE.parents[1]
OLD="eacad7e:E2E-Top16/issue15-full20/service_all_eta.csv"
CASE_NAMES={"P1":"P 16K","P2":"P 128K","P3":"P 128K PC90","D1":"D 16K","D2":"D 128K"}
MODEL={"Q4":"Qwen4-35B-A3B","Q38":"Qwen3.8-Flash-Next"}
CONTEXT=("model","hw","case","mode","comparison","scenario")


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def write_csv(name,rows):
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with (HERE/name).open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def num(value):
    return f"{float(value):,.3f}" if value not in ("",None) else "—"


def percent(value):
    return num(value)+"%" if value not in ("",None) else "—"


def table(headers,rows):
    def cell(x):
        return str(x if x not in ("",None) else "—").replace("|","&#124;").replace("\n"," ")
    return "\n".join("| "+" | ".join(map(cell,r))+" |" for r in [headers,["---"]*len(headers),*rows])


def write(path,lines):
    path.write_text("\n".join(lines).rstrip()+"\n")


def mode_label(mode):
    return {"both":"预填充","actual":"原采信率","fixed75":"固定 75% 采信率"}[mode]


def load():
    m=json.loads((DATA/"manifest.json").read_text())
    assert m["eta"]==.90
    assert m["code_sha256"]==digest(HERE/"run.py")
    for name,h in m["results"].items():
        assert digest(DATA/name)==h,name
    old=csv.DictReader(io.StringIO(subprocess.check_output(["git","show",OLD],cwd=REPO,text=True).lstrip("\ufeff")))
    accepted={tuple(r[k] for k in CONTEXT):r for r in old if float(r["eta"])==.85}
    rows=read(DATA/"service.csv")
    current={tuple(r[k] for k in CONTEXT):r for r in rows}
    assert len(current)==len(rows)
    counts=Counter()
    for p in DATA.glob("*/operators.csv"):
        with p.open(encoding="utf-8-sig",newline="") as f:
            for r in csv.DictReader(f):
                mf=float(r["corrected_mfu_pct"] or 0)
                mb=float(r["corrected_mbu_pct"] or 0)
                assert max(mf,mb)<=100.0000001
                before,after=float(r["baseline_us"]),float(r["corrected_us"])
                if after<before-1e-8:
                    assert max(mf,mb)<=90.000001,(p,r["node"],before,after,mf,mb)
                counts["operators"]+=1
                counts["priced_reductions"]+=after<before-1e-8
                counts["frozen"]+=r["model_frozen"]=="True"
    for k,r in current.items():
        if r["comparison"]=="researched" and r["scenario"]=="baseline412":
            assert abs(float(r["tps"])-float(accepted[k]["tps"]))<1e-6
        if r["case"].startswith("D") and r["comparison"] in ("researched_kv","researched_default_dispatch"):
            assert r["kv_bound_pass"]=="True"
            assert int(r["local_peak_or_upper"])<=int(r["kv_capacity_local"])
            if r["comparison"]=="researched_default_dispatch":
                assert int(r["local_peak_or_upper"])<=int(r["effective_capacity_local"])
            assert float(r["mean_ms"])<float(r["gate_ms"])
    return m,accepted,current,counts


def main(*, write_data=True):
    m,accepted,data,counts=load()
    root=HERE/"cases"
    root.mkdir(exist_ok=True)
    same_gate={(r["model"],r["hw"],r["case"],r["mode"],r["scope"]):r
               for r in read(HERE/"eta85_same_gate.csv")}
    peak_note=("**Qwen3.8 D 峰值缺证。** 保守筛选把全组客户端数作为单 DP 峰值上界。"
               "未通过只表示在该上界下无法保证容量，不能据此断言 OOM 或实机上限。"
               "原布局固定回放尚未证明部署可行。保守筛选值用于容量风险诊断，不作为主性能预测。")
    q38_d2=[]
    def gain(value, reference):
        return percent(100*(float(value)/float(reference)-1)) if value and reference else "—"

    published={(r["model"],r["hw"],r["case"],r["mode"],r["comparison"]):r
               for r in read(HERE/"comparisons.csv")}
    headings=("场景","原布局","原 RR / 客户端","实测 TPS/卡","上版 80/75 TPS/卡","本版 90% TPS/卡",
              "上版较实测","本版较实测","本版较上版")
    selection_headers=("场景","采信率","上版已发布择优 TPS/卡","上版布局 / RR 或客户端",
                       "本版筛选后 TPS/卡","本版布局 / RR 或客户端","筛选条件")
    comparison_note=("主表固定原布局、原负载，D 采用原 MTP 采信率。P 计逻辑输入 TPS/物理卡，"
                     "D 计稳态有效输出 TPS/物理卡。上版为 Full20 η85，P 使用 MBU 80% / MFU 75%，"
                     "D 使用 MBU 80% 并保留算力约束。— 表示缺少对应值。")
    selection_note=("择优结果允许在满足时延目标及相应显存条件的候选中重新选择布局和负载。"
                    "上版 Q38 D 采用发布时的连续均值筛选值，本版纯 D 另筛 KV 容量与调度，因此两列可能对应不同布局、负载和准入范围。"
                    "Q38 的全组客户端压到单 DP 仅用于容量风险参考。")
    selections=[]
    summary=[]
    comparisons=[]
    memory=[]
    total_top=0
    evidence_rows=[]
    configurations=sorted({k[:3] for k in data})
    assert len(configurations)==20
    for k in configurations:
        model,hw,case=k
        id="-".join(k)
        d=case.startswith("D")
        modes=("actual","fixed75") if d else ("both",)
        primary="researched_default_dispatch" if d else "researched"
        nav=" · ".join(f"[{c}]({model}-{hw}-{c}.md)" for c in CASE_NAMES if c!=case)
        text=[f"# {id}｜{MODEL[model]} × {hw}｜{CASE_NAMES[case]}","",
              f"[← 返回总览](../README.md) ｜ [总审阅](../REVIEW.md) ｜ 同组合 {nav}","",
              "## 1. 场景概况与核心结果",""]
        winner=data[(*k,modes[0],primary,"corrected")]
        fixed=data[(*k,modes[0],"fixed_original","corrected")]
        base=data[(*k,modes[0],"fixed_original","baseline412")]
        if model=="Q38" and d:
            text += [peak_note,""]
        if model=="Q38" and case=="D2":
            fmt= next(
                r["kv_format"] for r in read(DATA/f"{id}-actual"/"kv_budget.csv")
                if r["layout"]==fixed["layout"])
            headers=("平台","原布局","全组客户端 / DP 数","主 KV 与状态口径",
                     "实测 TPS/卡 / TPOT ms","原布局 90% 回放 TPS/卡 / TPOT ms",
                     "单 DP 保守筛选 TPS/卡 / TPOT ms","筛选后布局 / 客户端")
            row=(hw,fixed["layout"],f"{fixed['clients']} / {fixed['dp']}",fmt,
                 f"{num(fixed['historical_tps'])} / {num(fixed['historical_ms'])}",
                 f"{num(fixed['tps'])} / {num(fixed['mean_ms'])}",
                 f"{num(winner['tps'])} / {num(winner['mean_ms'])}",
                 f"{winner['layout']} / {winner['clients']}")
            q38_d2.append(row)
            text += ["原 MTP 采信率对照","",table(headers,[row]),"",
                     " · ".join((f"[双平台对照](../REVIEW.md#q38-d128k)",
                                 f"[原布局服务明细](../data/{id}-actual/candidates.csv)")),""]

        source=published[(*k,modes[0],"fixed_original")]
        measured=source["historical_tps"]
        old=source["old_eta85_published_tps"]
        new=source["tps"]
        summary.append((f"[{id} · {CASE_NAMES[case]}](cases/{id}.md)",source["layout"],
                        source["clients"] if d else num(source["rr"]),
                        num(measured),num(old),num(new),gain(old,measured),gain(new,measured),gain(new,old)))
        text[6:6]=[comparison_note,"",table(headings[1:],[summary[-1][1:]]),"",
                   "固定超限行仅供同条件回放，不作可部署结果。",""]
        text+=["## 2. Top16 算子耗时与硬件利用率明细","",
               "图基准与修正采用耗时取自同一代表形状和调用。MFU 仅按 Cube 工作量反推，纯 Vector 不填 MFU。",""]
        case_selections=[]
        tablerows=[]
        details=[]
        for mode in modes:
            folder=DATA/f"{id}-{mode}"
            top=read(folder/"top16.csv")
            assert sorted(map(lambda r:int(r["rank"]),top))==list(range(1,17))
            total_top+=len(top)
            values=[]
            for r in sorted(top,key=lambda r:int(r["rank"])):
                name=f"{r['display_name']}〔{r['name_kind']}〕"
                if not r.get("corrected_us"):
                    name+=" · 无独立图价"
                elif r.get("charge_once")=="False":
                    name+=" · 共价，累计只计一次"
                values.append((r["rank"]+" "+(r["node"] or "未映射"),name,num(r.get("baseline_us")),
                    num(r.get("corrected_us")),percent(r.get("historical_mfu_pct"))+" → "+percent(r.get("corrected_mfu_pct")),
                    percent(r.get("historical_mbu_pct"))+" → "+percent(r.get("corrected_mbu_pct"))))
                details.append((mode_label(mode),r["rank"],r.get("calls"),r.get("charge_calls"),
                    num(r.get("historical_step_us"))+" → "+num(r.get("corrected_step_us")),
                    r.get("restriction"),str(r.get("profiling_source") or "").replace("4.12 original layout operator costs","归档原布局算子成本")))
            text+=[f"### {mode_label(mode)}","",table(("模块位置（含排名）","算子名（含来源）","图基准 μs","修正采用 μs","MFU（前后）","MBU（前后）"),values),""]
            scopes=("fixed_original","researched","researched_kv","researched_default_dispatch") if d else ("fixed_original","researched")
            budget_rows={r["layout"]:r for r in read(folder/"kv_budget.csv")} if d else {}
            rejects={r["layout"]:r for r in read(folder/"search_rejections.csv") if r["scenario"]=="corrected"} if d else {}
            for scope in scopes:
                row=data[(*k,mode,scope,"corrected")]
                old_scope=scope
                if scope=="researched_kv":
                    old_scope="researched"
                prior=accepted.get((*k,mode,old_scope,"corrected"))
                base=data[(*k,mode,scope,"baseline412")]
                label={"fixed_original":"固定原负载","researched":"筛选前诊断" if d else "择优",
                       "researched_kv":"通过 KV 容量筛选","researched_default_dispatch":"通过 KV 容量及调度筛选"}[scope]
                fairness=same_gate.get((*k,mode,scope))
                same_tps=(fairness["eta85_same_gate_tps"] if fairness else
                          prior["tps"] if prior and (scope=="fixed_original" or not d) else None)
                comparison=dict(row,b412_tps=base["tps"],old_eta85_tps=prior["tps"] if prior else None,
                    old_eta85_published_tps=prior["tps"] if prior else None,
                    old_eta85_same_gate_tps=same_tps,
                    pricing_delta_pct=100*(float(row["tps"])/float(same_tps)-1) if same_tps and row["tps"] else None,
                    old_eta85_mode=prior["comparison"] if prior else None,
                    old_eta85_layout=prior["layout"] if prior else None,
                    old_eta85_relation="fixed same layout/load" if scope=="fixed_original" else "reference; search eligibility differs")
                if d:
                    cap=budget_rows[row["layout"]]
                    limit="—"
                    if row["local_peak_or_upper"]:
                        used=int(row["local_peak_or_upper"])
                        if row["kv_bound_pass"]=="False":
                            limit="KV 容量上界失败"
                        elif used==int(row["kv_capacity_local"]):
                            limit="KV 容量边界"
                        elif cap["default_dispatch_local"] and used==int(cap["default_dispatch_local"]):
                            limit="dispatch 边界"
                        else:
                            limit="SLO/吞吐择优；容量有余量"
                    comparison.update(rejected_kv_in_layout=rejects[row["layout"]]["rejected_kv"],limit=limit)
                    if scope==primary:
                        pool=cap["usable_pool_bytes"] or cap["modeled_graph_net_pool_bytes"]
                        margin=int(pool)-int(row["local_peak_or_upper"])*int(cap["bytes_per_sequence"])
                        assert margin>=0
                        memory.append(dict(cap,mode=mode,tps=row["tps"],tpot_ms=row["mean_ms"],
                            used_budget_pool_bytes=pool,modeled_or_deploy_pool_margin_bytes=margin,
                            pool_kind="deployment slab proxy" if cap["usable_pool_bytes"] else "conditional graph pool",
                            local_peak_or_upper=row["local_peak_or_upper"],local_slots_left=row["kv_local_slots_left"],
                            kv_pool_margin_bytes=row["kv_pool_margin_bytes"],limit=limit,
                            rejected_kv_in_layout=rejects[row["layout"]]["rejected_kv"],
                            input_graph_preselection_tps=data[(*k,mode,"researched","corrected")]["tps"]))
                comparisons.append(comparison)
                if scope==primary:
                    previous_scope="researched_default_mean" if d and model=="Q38" else scope
                    previous=accepted[(*k,mode,previous_scope,"corrected")]
                    previous_load=previous["clients"] if d else num(previous["rr"])
                    condition=("全组客户端作单 DP 上界，仅风险参考" if d and model=="Q38"
                               else "KV 峰值容量及调度" if d else "时延与归档显存条件")
                    case_selections.append((summary[-1][0],mode_label(mode),num(previous["tps"]),
                                            f"{previous['layout']} / {previous_load}",num(row["tps"]),
                                            f"{row['layout']} / {row['clients'] if d else num(row['rr'])}",condition))
                tablerows.append((mode_label(mode)+" · "+label,num(prior["tps"]) if prior else "—",num(same_tps),
                    num(row["tps"]),num(row["mean_ms"]),num(row.get("ttft_ms")),row["layout"],row["clients"],
                    row.get("local_peak_or_upper"),row.get("kv_bound_pass")))
            assert len(top)==16
        selections.extend(case_selections)
        text+=["## 3. 完整服务指标与 KV 容量","",
               "η85 为 eacad7e 的参考列。固定原负载为同条件对照。两版择优容量准入域可能不同。筛选前诊断仍使用归档图容量范围。",
               "",table(("口径","归档 η85 参考 TPS","同门槛η85 TPS","目标90 TPS","TTFT/TPOT ms","D TTFT ms","布局","客户端","局部峰/上界","KV通过"),tablerows),"",selection_note,"",table(selection_headers[1:],[r[1:] for r in case_selections]),""]
        if d:
            focus=[r for r in memory if tuple(r[x] for x in ("model","hw","case"))==k]
            text+=[table(("采信率","单序列 B","净池与类型","单DP容量","局部峰/保守上界","剩余槽","预算剩余 GiB","剔除数","限制"),
                [(mode_label(r["mode"]),r["bytes_per_sequence"],r["used_budget_pool_bytes"]+" "+r["pool_kind"],r["kv_capacity_local"],
                  r["local_peak_or_upper"],r["local_slots_left"],num(r["modeled_or_deploy_pool_margin_bytes"]/2**30),
                  r["rejected_kv_in_layout"],r["limit"]) for r in focus]),""]
        text+=["## 4. 优化依据、风险与收益说明","",
               "目标时间取 Cube 90% 和 HBM 90% 时间的较大值，再计分块、串行及 MIX 边界。纯 Vector 的 1.5 倍仅作用可变部分。各率由同一时钟反推。",
               "容量与带宽单独计算。模型时钟、缓存量及服务重放均需实机验证。","",
               "## 5. 逐项核查","",table(("采信率","排名","原次数","实计次数","累计 μs 前后","限制因素","来源"),details),"",
               " · ".join(f"[{mode_label(mode)} 算子原文](../data/{id}-{mode}/operators.csv)" for mode in modes)]
        if d:
            text+=[""," · ".join(f"[{mode_label(mode)} KV 账与筛选](../data/{id}-{mode}/kv_budget.csv)" for mode in modes)]
        text+=["",f"[Full20 同场景](../../issue15-full20/cases/{id}.md) · " +
               " · ".join(f"[{mode_label(mode)} Top16 CSV](../data/{id}-{mode}/top16.csv)" for mode in modes)]
        if d and model=="Q38":
            text+=["","缺少瞬时 DP 峰值与实际分流证据。容量门禁按全部客户端落到同一 DP 的保守上界判定，均值仅供诊断。"]
        if id=="Q38-A3-D2":
            text+=["","TP4、37 客户端的 1.128 GiB 为模型净池余量，独立部署物理池缺证。"]
        write(root/f"{id}.md",text)
    assert total_top==448
    if write_data:
        write_csv("comparisons.csv",comparisons)
        write_csv("kv_winners.csv",memory)
        write_csv("service.csv",comparisons)
    review=["# Target90 + KV 审阅","", "[总览](README.md) · [同条件及旧η85对照](comparisons.csv) · [容量赢家](kv_winners.csv)","",
            "## 20 组结果","",table(headings,summary),"",comparison_note,"","## 布局与负载择优对照","",selection_note,"",table(selection_headers,selections),"",
            "## 同门槛定价对照","",
            "容量及调度准入相同的 η85 回放与目标90列以下表为准。旧发布赢家另见服务总表。",
            "",table(("模型","硬件","场景","采信率","同门槛 η85 TPS/卡","目标90 TPS/卡","仅定价变化"),
                [(r["model"],r["hw"],r["case"],mode_label(r["mode"]),num(r["eta85_same_gate_tps"]),
                  num(r["target90_same_gate_tps"]),percent(r["change_pct"]))
                 for r in same_gate.values() if r["scope"]=="researched_default_dispatch"]),"",
            "六个 A3 固定负载回放略低于旧 η85。纯 Vector 固定项来自 auxiliary49._fit 的拟合截距，launch_ms 等于同一部分的 max(fixed)×calls/1000，除以 calls 后只计一次。它兼含定价拦截和不可随问题规模缩放的时间，实测独立启动时钟仍缺证。用保持 HBM90 和工作量下限、去除该截距保护的反事实，六点均转为高于旧 η85。因此固定项保护足以解释方向反转，反事实差额也包含其他目标价变化的残余。",
            "[Vector 固定项归因](vector_fixed_ablation.csv) · [90% 生效审计](target90_effectiveness_audit.csv) · [PC90 守恒](pc90_token_conservation.csv)"]
    reference="../issue15-full20"
    legacy=f"[Full20 总览]({reference}/README.md) · [Full20 总审阅]({reference}/REVIEW.md) · [校验清单](SHA256SUMS)"
    calibration=[
        "## 本轮校准做了哪些变动","",
        "standard 给出 Top16 原理想，#15 在 Qwen4 A3 P16K／D16K 做两例回归，Full20 推广到 20 组并以 η85 为主档。Target90 沿用冻结服务校准及归档形状。","",
        "- P/D 都从同一采用耗时反算 MFU 与 MBU。计算与 HBM 目标均为 90%，保留分块、MIX、串行 dispatch 和启动下限，计算分母不叠乘 η85。",
        "- 纯 Vector 的 1.5 倍只作用可变部分。宿主搬运、GDN 复合提交及缺证拆分维持归档边界。η 是计算约束参数，D 的原采信率和固定 75% 分别改变有效输出。",
        "- D 择优按最紧 rank 做 KV 门禁，逐序列计入取整、状态及草稿。固定超限行只作同条件回放，不作可部署结果。Q38 用单 DP 保守上界，实际峰值尚缺证。","",
        "同条件示例为 Qwen4 A3 D16K，原布局 TP1/PP1/DP2/EP2、54 客户端、原 MTP 采信率 56.4308388%。实测、上版及本版见 [案例主表](cases/Q4-A3-D1.md)。","",
    ]
    review[4:4]=[legacy,"","## 核查范围","","20 组案例、28 张 Top16 表、448 行，覆盖 D 双采信率，固定负载与择优均保留。",""]+calibration
    review+=["","## 专项核查","",
        "[最紧 rank 显存账](kv_rank_ledger.csv) · [D 赢家与筛选前对照](kv_winners.csv) · [η85 同门槛原表](eta85_same_gate.csv) · [MIX 校验](verify_mixed.log) · [运行核验](verify.log)","",
        "PC90 只对 P 的缓存前缀生效。守恒表核对 prefix + query = 131,072，纯 D 不给前缀抵扣。","",
        "D128K 最紧 rank 余量如下，四组均不足再加一路。","",
        table(("场景","采信率","布局","局部峰或上界","池口径","余量 GiB"),
            [(f"[{r['model']}-{r['hw']}-D2](cases/{r['model']}-{r['hw']}-D2.md)",mode_label(r["mode"]),
              r["layout"],r["local_peak_or_upper"],r["pool_kind"],num(r["modeled_or_deploy_pool_margin_bytes"]/2**30))
             for r in memory if r["case"]=="D2"]),
        "","Q38-A3 TP4、37 客户端的 1.128 GiB 来自图模型净池，独立部署物理池缺证。"]
    diagnostic=['<a id="q38-d128k"></a>',"## Qwen3.8 D128K 实测与两种模型口径","",
        peak_note,"",
        "以下均用原 MTP 采信率。客户端除以 DP 得到的是均分客户端数。服务模型用全组平均解码驻留除以 DP 估算局部步时，二者都缺乏瞬时峰值证据。","",
        table(headers,q38_d2),"",
        "[A3 案例](cases/Q38-A3-D2.md) · [A5 案例](cases/Q38-A5-D2.md) · [服务原表](data/service.csv) · [最紧 rank 显存账](kv_rank_ledger.csv)",""]
    index=review.index("## 布局与负载择优对照")
    review[index:index]=diagnostic
    write(HERE/"REVIEW.md",review)
    readme=["# 90% 算力与带宽目标 · 20 组 KV 容量复算","",
            "[总审阅](REVIEW.md) · [服务原表](data/service.csv) · [同负载与旧η85](comparisons.csv) · [D 容量赢家](kv_winners.csv)","",
            "## 复算","",
            "从仓库根目录执行 python3 -B E2E-Top16/target90-kv/run.py --out /tmp/target90-replay。report.py 校验目录内 data 并生成报告。","",
            "## 20 组可点击总表","",table(headings,summary),"",comparison_note,"","## 布局与负载择优对照","",selection_note,"",table(selection_headers,selections),"",
            "## 容量与证据约束","",
            "- D 每个候选在 SLO 优先选择前先筛 KV 局部容量，默认档再筛调度。筛选前诊断保留归档可回放的形状范围。Q4 的局部峰是归档均衡 DP 轨迹的 ceil(全组峰/DP)。Q38 缺瞬时峰与分配证据，硬筛以所有客户端可同时落在一个 DP 作为保守上界，因此可能比工程可部署容量低。原部署回放若超上界只作条件值。",
            "- A5 采用归档 slab block 与单 die 净池，权重、图和运行时已经扣除。Q4 使用 3838 可运营块与模型块池的较小值。Q38 的 BF16 草稿与主干 C8 差异已含 block 字节。序列预留输入及 1024 输出，另有状态、PLE、草稿与对齐预留。D 长度扫描按 512/1023 尾段检查。无独立实测 block 数据的拓扑仍是条件值。",
            "- A3 Q4 使用归档 33.89 GiB 每 rank 净池，按 1024 对齐，包含草稿额外三 token、十块预留及 GDN 状态。TP2 沿用固定净池的敏感性。A3 Q38 无经验证的独立 slab 预算，用归档终端图扫描，另计 FP32 SSM、BF16 卷积状态；逐序列按 128 token 对齐，列示归档图模型净池。独立部署物理池未验证。",
            "- KV 头按 TP 本地或复制规则，indexer 压缩为 4:1，归档未给出可抵扣的滑窗参数。D 容量不给跨请求 prefix 命中抵扣。PC90 只影响 P 的已缓存输入，见案页和服务原表。",
            "- A3/A5 的归档低精度 Cube 分别为 752/865 TOPS，BF16 为 353.9/432 TFLOPS，单 die HBM 为 1.6/4 TiB/s。GDN 状态提交、host 搬运及拆分缺证保留原成本。目标90是模型时钟，服务吞吐不是独立实测。"]
    groups=["## 四个模型与硬件组合",""]
    combo_index=[]
    combo=0
    for model in ("Q4","Q38"):
        for hw in ("A3","A5"):
            combo+=1
            combo_index.append(f"[{MODEL[model]} × {hw}](#combo-{combo})")
            groups+=[f'<a id="combo-{combo}"></a>',f"### {MODEL[model]} × {hw}","",
                     " · ".join(f"[{name}](cases/{model}-{hw}-{case}.md)" for case,name in CASE_NAMES.items()),""]
    readme[4:4]=[legacy,"","## 快速跳转","",
        "[关键摘要](#关键摘要) · [20 组总表](#20-组可点击总表) · [复算](#复算) · [总审阅](REVIEW.md)","",
        "## 组合索引",""," · ".join(combo_index),"","## 关键摘要","",
        "全 20 组覆盖 P16K、P128K、P128K PC90、D16K 和 D128K。D 按原采信率和固定 75% 分列，并保留旧 η85 同门槛对照。固定负载超限只供回放。","",
        "[校准变动与同条件示例](REVIEW.md#本轮校准做了哪些变动) · [专项核查](REVIEW.md#专项核查)",""]
    index=readme.index("## 容量与证据约束")
    readme[index:index]=groups
    index=readme.index("## 布局与负载择优对照")
    readme[index:index]=diagnostic
    write(HERE/"README.md",readme)
    print("cases=20","top16 rows",total_top,"service rows",len(data),"D verified winners",len(memory),dict(counts))


if __name__=="__main__":
    import argparse

    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docs-only",action="store_true",help="Render Markdown without rewriting CSVs")
    args=parser.parse_args()
    main(write_data=not args.docs_only)
