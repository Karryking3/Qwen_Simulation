"""Render the E4 original-layout operator archive."""
import csv
import math
import os
from collections import defaultdict
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "avg95-85-comm80" / "comm80"
CASES = ["-".join(parts) for parts in product(
    ("Q4", "Q38"), ("A3", "A5"), ("P1", "P2", "P3", "D1", "D2"))]
KEY = ("stage", "step", "b", "query", "history", "part_index")
HEADER = "图内序|算子|Profiling 算子名|计算 dtype|本地 M/K/N|调用次数|基准 µs/次|本次 µs/次|本次累计 µs|MFU %|MBU %|受限说明"
MISSING = "—"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))



def _build_global_prof():
    m = {}
    for p in sorted(SOURCE.glob("*/top16.csv")):
        for r in read(p):
            if r.get("node") and r.get("profiling_name"):
                m.setdefault(r["node"], r["profiling_name"])
    return m

GLOBAL_PROF = _build_global_prof()

def case_of(row):
    return "-".join(row[field] for field in ("model", "hw", "case"))


def load(case, service):
    decode = "-D" in case
    folder = SOURCE / (case + ("-actual" if decode else "-both"))
    top = read(folder / "top16.csv")
    average = None
    batches = {}
    if decode:
        anchor, = [r for r in service if case_of(r) == case and
                   (r["scenario"], r["comparison"], r["mode"]) ==
                   ("corrected", "fixed_original", "actual")]
        average = float(anchor["avg_decode"]) / int(anchor["dp"])
        for batch, label in [(math.floor(average), "F0 向下取整"),
                             (math.ceil(average), "F0 向上取整"),
                             (int(top[0]["rep_B"]), "Top16 容量代表点")]:
            batches.setdefault(batch, []).append(label)
    groups = defaultdict(list)
    for row in read(folder / "operators.csv"):
        if not decode or int(row["b"]) in batches:
            groups[tuple(int(row[k]) for k in KEY[:-1])].append(row)
    return folder, top, average, batches, groups


def table_row(*cells):
    return "| " + " | ".join(str(v).replace("|", "&#124;").replace("\n", " ")
                             for v in cells) + " |"


def number(value, places):
    return f"{float(value):.{places}f}" if value else MISSING


def detail(row, prof_name):
    restriction = row["restriction"]
    if row["model_frozen"] == "True":
        restriction += "；模型冻结"
    node = row["node"].removeprefix("first_draft_").removeprefix("draft_")
    if node == "aux_ple_lookup":
        restriction += f"；Host {float(row['host_bytes_per_call']):g} 字节/次"
    mkn = [row[k] for k in ("local_m", "local_k", "local_n")]
    return table_row(
        row["part_index"], row["node"], prof_name or MISSING,
        row["calc_dtype"] or MISSING, " / ".join(mkn) if all(mkn) else MISSING,
        row["calls"], *(number(row[k], 4) for k in
                        ("baseline_us", "corrected_us", "corrected_step_us")),
        *(number(row[k], 3) for k in ("corrected_mfu_pct", "corrected_mbu_pct")),
        restriction or MISSING)


def totals(rows):
    calls = sum(int(r["calls"]) for r in rows)
    baseline = math.fsum(float(r["baseline_us"]) * int(r["calls"]) for r in rows)
    corrected = math.fsum(float(r["corrected_step_us"]) for r in rows)
    return calls, baseline, corrected


def summary(values):
    calls, baseline, corrected = values
    return (f"调用次数 {calls:g}，基准累计 {baseline:.4f} µs，本次累计 "
            f"{corrected:.4f} µs，节省 {baseline - corrected:.4f} µs。")


def render(case, dataset, profile):
    folder, top, average, batches, groups = dataset
    source = os.path.relpath(folder, ROOT / "calls")
    lines = [
        f"# {case} 逐算子调用明细（仿真图聚合口径）", "",
        f"[返回审阅](../REVIEW.md#{case.lower()}) · "
        f"[原始算子 CSV]({source}/operators.csv) · [Top16 CSV]({source}/top16.csv) · "
        "[历史实测 CSV](../../data/top16.csv)", "",
        "原布局 E4，逐核 MFU 95% / MBU 85%，通信带宽 0.8×。"
        "图内序为构图编号。原始事件顺序、完整张量和独立 DDR/H2D/索引上送计时缺少对应证据。"
        "算子累计耗时与 Stage、服务时延采用不同口径，通信重叠、尾部开销及排队另计。", "",
    ]
    if batches:
        lines += [f"F0 平均本地 B = {average:.3f}。Step 表示批量扫描点。"
                  "前段、中段、尾段的权重分别为 1/6、4/6、1/6。", ""]
    else:
        pp = int(next(iter(groups.values()))[0]["pp"])
        chunks = max((key[1] - 1) // pp + 1 for key in groups)
    previous = None
    for key in sorted(groups, key=lambda k: (k[2], k[4], k[1], k[0]) if batches else (k[1], k[0])):
        stage, step, batch, query, history = key
        rows = groups[key]
        if batches:
            if batch != previous:
                samples = sorted((k for k in groups if k[2] == batch), key=lambda k: k[4])
                weighted = [sum(v * w for v, w in zip(column, (1, 4, 1))) / 6
                            for column in zip(*(totals(groups[k]) for k in samples))]
                lines += [f"## 本地 B {batch} · {'、'.join(batches[batch])}", "",
                          "History 加权汇总 · " + summary(weighted), ""]
                previous = batch
            lines += [f"### History {history} · Query {query} · Weight {rows[0]['weight']} · Stage {stage} · Step {step}", ""]
        else:
            chunk = (step - 1) // pp + 1
            if chunk != previous:
                lines += [f"## Chunk {chunk}/{chunks} · Query {query} · History {history}", ""]
                previous = chunk
            lines += [f"### Stage {stage} · Step {step}", ""]
        lines += [f"算子记录 {len(rows)} 行，" + summary(totals(rows)), ""]
        case_prof = {}
        for tr in top:
            if tr.get("node") and tr.get("profiling_name"):
                case_prof.setdefault(tr["node"], tr["profiling_name"])
        modules = defaultdict(list)
        for row in sorted(rows, key=lambda r: int(r["part_index"])):
            node = row["node"].removeprefix("first_draft_").removeprefix("draft_")
            module = ("辅助算子" if node.startswith("aux_") else
                      "Attention" if node in {"GDN", "QSA", "Indexer"} else "矩阵计算")
            pname = case_prof.get(row["node"]) or case_prof.get(node) or GLOBAL_PROF.get(row["node"]) or GLOBAL_PROF.get(node) or MISSING
            modules[module].append(detail(row, pname))
        for module in ("矩阵计算", "Attention", "辅助算子"):
            if modules[module]:
                lines += [f"#### {module}", "", table_row(*HEADER.split("|")),
                          table_row(*(["---:", "---", "---", "---", "---"] +
                                      ["---:"] * 6 + ["---"])), *modules[module], ""]
    lines += ["## Top16 对照", "",
              "历史实测张量字段按历史榜单名次展示，仅供查阅。共享图节点计费以 Top16 CSV 为准。", "",
              table_row("名次", "Top16 名称", "图节点", "Stage/Step/B/Query/History/图内序",
                        "独立计费", "历史输入 shape 与 dtype", "历史输出 shape 与 dtype", "说明"),
              table_row(*(["---"] * 8))]
    for row in top:
        old = profile[row["rank"]]
        lines.append(table_row(
            row["rank"], row["display_name"], row["node"] if row["part_index"] else MISSING,
            "/".join(row[k] for k in KEY) if row["part_index"] else MISSING,
            {"True": "是", "False": "共享"}.get(row["charge_once"], MISSING),
            " / ".join((old["shape"], old["dtype"])) if old["shape"] and old["dtype"] else MISSING,
            " / ".join((old["output_shape"], old["output_dtype"]))
            if old["output_shape"] and old["output_dtype"] else MISSING, row["restriction"]))
    return "\n".join(lines) + "\n"


def inputs():
    profiles = defaultdict(dict)
    for row in read(ROOT.parent / "data" / "top16.csv"):
        profiles[case_of(row)][row["rank"]] = row
    return read(SOURCE / "service.csv"), profiles


def review(case_text):
    lines = []
    for line in case_text.splitlines():
        if line.startswith("| 场景 |") and "逐调用明细" not in line:
            line += " 逐调用明细 |"
        if line.startswith("| --- | ---:") and len(line.split("|")) == 12:
            line += " --- |"
        for case in CASES:
            link = f"[查看明细](calls/{case}.md)"
            if line.startswith(f"| [{case}](") and link not in line:
                line += f" {link} |"
            if line == f"### {case}" and link not in case_text:
                line += f"\n\n{link}"
        lines.append(line)
    return "\n".join(lines) + "\n"


def main():
    service, profiles = inputs()
    (ROOT / "calls").mkdir(exist_ok=True)
    for case in CASES:
        (ROOT / "calls" / f"{case}.md").write_text(
            render(case, load(case, service), profiles[case]), encoding="utf-8")
    path = ROOT / "REVIEW.md"
    path.write_text(review(path.read_text(encoding="utf-8")), encoding="utf-8")


if __name__ == "__main__":
    main()
