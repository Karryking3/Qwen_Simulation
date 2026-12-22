"""Rebuild both 4.10 comparisons from the unrounded 4.9 result tables.

python3 -B compare410.py --input rerun4_9/results --out comparison-check
"""
import argparse
import csv
from itertools import product
from pathlib import Path


MODELS = {"Q4": "Qwen4-35B-A3B", "Q38": "Qwen3.8-Flash-Next"}
HARDWARE = {"A3": "A3 752T", "A5": "A5 486T"}
SCENARIOS = {
    "P1": "纯 P 16K", "P2": "纯 P 128K", "P3": "纯 P 128K PC90",
    "D1": "纯 D 16K", "D2": "纯 D 128K",
}
CASES = list(product(MODELS, HARDWARE, SCENARIOS))


def read(folder, filename):
    with (folder / filename).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def key(row):
    return row["model"], row["hw"], row["case"]


def index(folder, filename):
    rows = read(folder, filename)
    by_case = {key(row): row for row in rows}
    if len(rows) != len(CASES) or set(by_case) != set(CASES):
        raise ValueError(f"{filename} must contain exactly one row per case")
    return by_case


def compare(summary, base, candidates, condition):
    """Re-select the highest passing throughput and check it against 4.9."""
    model, hw, case = key(summary)
    decode = case.startswith("D")
    gate = float(summary["gate"])
    metric, latency = ("stable", "tpot") if decode else ("finite", "mean_ttft")
    if decode:
        expected_rate = float(base["rate"]) if condition == "actual_rate" else 0.75
        eligible = [v for v in candidates if v["condition"] == condition
                    and v["policy"] == "open" and float(v["gate"]) == gate
                    and float(v["rate"]) == expected_rate and float(v[latency]) < gate]
    else:
        # A one-token prefill request does not depend on MTP acceptance.
        eligible = [v for v in candidates if v["scenario"] == "target"
                    and v["passed"] == "True" and float(v[latency]) < gate]
    if not eligible:
        raise ValueError(f"No feasible {condition} candidate for {key(summary)}")
    best = max(eligible, key=lambda v: float(v[metric]))
    observed, simulated = float(base["observed"]), float(best[metric])
    actual = decode and condition == "actual_rate"
    if (observed != float(summary["observed"])
            or simulated != float(summary["at_measured_rate" if actual else "target"])
            or best["layout"] != summary["actual_rate_layout" if actual else "layout"]):
        raise ValueError(f"Inconsistent 4.9 inputs for {key(summary)}, {condition}")
    passed = float(base["observed_ms"]) < gate
    scope = "全程等效输入" if case == "P3" else "全程输入"
    return {
        "模型": MODELS[model], "平台": HARDWARE[hw], "场景": SCENARIOS[case],
        "单侧物理卡数": summary["cards"], "TPS口径": "单前缀 stable 输出" if decode else scope,
        "实测TPS每卡": f"{observed:.6f}", "仿真TPS每卡": f"{simulated:.6f}",
        "差额TPS每卡": f"{simulated - observed:.6f}",
        "较实测变化(%)": f"{100 * (simulated / observed - 1):.4f}",
        "历史实测时延达标": "是" if passed else "否，仅供参考",
        "实测MTP采信率(%)": f"{100 * float(base['rate']):.7f}" if decode else "",
        "仿真MTP采信率(%)": f"{100 * float(best['rate']):.7f}" if decode else "",
        "MTP草稿数": summary["k"] if decode else "",
        "时延指标": "stable 平均 TPOT" if decode else "平均 TTFT",
        "严格上限(ms)": summary["gate"], "实测时延(ms)": base["observed_ms"],
        "仿真时延(ms)": best[latency], "实测客户端并发": base["clients"],
        "仿真客户端并发": best["clients"], "原档估计平均解码数": base["active"],
        "仿真平均解码数": best.get("active", ""), "实测布局": summary["reference"],
        "仿真布局": best["layout"], "纯P实测发压RR": "" if decode else base["rr"],
        "纯P仿真发压RR": best.get("rr", ""), "纯P仿真完成QPS": best.get("group_done_qps", ""),
        "纯P仿真假设命中token数": best.get("hit", ""), "纯P仿真重算token数": best.get("new", ""),
        "纯P仿真重算TPS每卡": best.get("new_tps", ""),
    }


def rebuild(source, destination):
    summary = index(source, "summary.csv")
    observed = index(source, "calibration.csv")
    candidates = {c: [] for c in CASES}
    for filename in ("prefill.csv", "stable_limits.csv"):
        for row in read(source, filename):
            candidates[key(row)].append(row)

    tables = {}
    for name, condition in (("actual_mtp", "actual_rate"), ("fixed_75", "target")):
        tables[f"{name}_4_10.csv"] = [
            compare(summary[c], observed[c], candidates[c], condition) for c in CASES
        ]
    destination.mkdir(parents=True, exist_ok=False)
    for name, rows in tables.items():
        path = destination / name
        with path.open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\r\n")
            writer.writeheader()
            writer.writerows(rows)
        print(f"{path} ({len(rows)} cases)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="4.9 results directory")
    parser.add_argument("--out", type=Path, required=True, help="new output directory")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("--out must be a new directory")
    rebuild(args.input, args.out)
