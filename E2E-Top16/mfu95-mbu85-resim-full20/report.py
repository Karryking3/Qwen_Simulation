"""Render results from the checked CSV tables."""
import hashlib
import platform
import subprocess
import sys

from verify import ROOT, read


def table(headers, rows):
    return "\n".join(["| "+" | ".join(headers)+" |",
                      "| "+" | ".join(["---"]*len(headers))+" |",
                      *("| "+" | ".join(map(str,row))+" |" for row in rows)])


def fmt(value):
    return f"{float(value):,.3f}" if value else "—"


def main():
    stages=read("stage_attribution")
    docs=["""# Batch 2 · 全量 20 场景重校准与因果消融

全部数值来自归档仿真。D 同时回放实际 MTP 采信率和固定 75%。
B0 按 issue15-full20 η85 规则复算历史发布的原负载与布局择优结果。B1 按 Top16 的归档调用范围重定价，
B2 起覆盖全图可独立拆价的调用。E4 为逐核 95/85，U1 为 100/100 理论边界。
通信 0.8× 沿用归档口径，即有效带宽乘 0.8、启动延迟保持、EP 遮蔽重算。

F0 保持原布局与原负载，P 以 TTFT 为主，D 报 TPOT。F1 报设备 Stage 和饱和吞吐。
P Stage 为最忙流水段每请求累计时间；D Stage 按原局部平均驻留插值，饱和吞吐使用归档批量网格。
F2 保持原布局并重搜负载。F3 在归档布局和 SLO 内择优。Q38 D 使用平均驻留代理，均值满足，峰值未知。
P 为输入 TPS/卡，D 为有效输出 TPS/卡；各服务点详情见 [完整服务表](summary_f0_f3.csv)。

B0 复现基准来自 [η85 发布表](../issue15-full20/eta85/service.csv)。
新定价和容量筛选分别沿用 [全图回放](../avg95-85-comm80/run.py) 与 [KV 门槛](../target90-kv/kv.py)。
S_vec_free 保留启动、工作下限和 HBM85，S_launch_50 仅对固定启动截距减半，
S_unfreeze_gdn_attn 仅对 GDN 和 Q38 A3 Attention 使用 Roofline 95/85 假设。

## F0–F3 服务对照

每项为 ms / TPS每卡。
"""]
    grouped={}
    for r in read("summary_f0_f3"):
        grouped.setdefault((r["case"],r["mode"],r["scope"]),{})[r["tag"]]=r
    def cell(r):
        return f'{fmt(r["ms"])} / {fmt(r["tps_per_card"])}' if r["ms"] else "无可行点"
    tags="B0 B1 B2 E1 E2 E3 E4 U1".split()
    docs.append(table(["场景","档位","口径",*tags],
                      [(*k,*(cell(v[t]) for t in tags)) for k,v in grouped.items()]))
    docs.append("\n## Stage 归因\n\n单位 ms，负值为节省。\n")
    cols="B2 E1 E2 E3 E4 delta_cube delta_hbm delta_interaction delta_comm".split()
    docs.append(table(["场景","档位",*cols],[(r["case"],r["mode"],*(fmt(r[k]) for k in cols)) for r in stages]))
    docs.append("\n## Layer 2 假设敏感性\n\n相对 E4 的 Stage 差值（ms）。\n")
    tags="S_vec_free S_launch_50 S_unfreeze_gdn_attn".split()
    docs.append(table(["场景","档位",*tags],
                      [(r["case"],r["mode"],*(f'{float(r[k])-float(r["E4"]):+.3f}' for k in tags)) for r in stages]))
    docs.append("""\n## 修正后的物理效率上界

单位 %。这些数值描述给定物理下限与约束的理想上界。工程约束下实际达成率须由对应的运行观测确认，服务表为归档仿真结果。
Attention 分块 mac 时间进入 clock；纯 Vector 的 1.5× 约束只压缩 max(0, old - fixed)。
时间加权为工作对应峰值时间总和除以 clock 总和；零工作量观测不进入对应效率分母。
""")
    cols="equal_node call_weighted time_weighted".split()
    docs.append(table(["场景","档位","约束","指标",*cols],
                      [(r["case"],r["mode"],r["constraint"],r["metric"],*(fmt(r[k]) for k in cols))
                       for r in read("physical_upper_fixed")]))
    docs.append("""\n## 复算和验收

复算时把本目录的三个 Python 脚本复制到同级新目录，在新目录依次执行以下命令。

```sh
python3 -B run.py > run.log 2>&1
python3 -B report.py
python3 -B verify.py > verify.log
LC_ALL=C shasum -a 256 README.md *.csv *.py *.log > SHA256SUMS
python3 -B verify.py
shasum -a 256 -c SHA256SUMS
```

[运行日志](run.log)记录版本和各单元 Stage。[验收日志](verify.log)与 [冻结清单](SHA256SUMS)记录检查结果。
清单覆盖同目录其余所有文件。
""")
    inputs=("avg95-85-comm80/run.py","issue15-full20/run.py","issue15-full20/eta85/service.csv",
            "standard/engine/ideal/run.py","target90-kv/kv.py","data/top16.csv","data/archive-dependencies.json")
    docs.append("\n## 执行环境与输入指纹\n")
    commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    docs.append(f"本地执行环境为 {platform.platform()}，Python {sys.version.split()[0]}，仓库 HEAD 为 `{commit}`。")
    docs.append(table(["E2E-Top16 相对路径","SHA-256"],
                      [(name,hashlib.sha256((ROOT.parent/name).read_bytes()).hexdigest()) for name in inputs]))
    (ROOT/"README.md").write_text("\n".join(docs),encoding="utf-8")


if __name__=="__main__":
    main()
