"""Extract Qwen4 main-model and elapsed device-time anchors from local traces.

All reported costs are milliseconds. Group costs use per-call medians times
the main-model call count. Elapsed P spans and D spans/cycles include work
outside the five groups and gaps. They must not be added to the group sums.
No archived simulation predictions, throughput or service metrics are used.

Run python3 -B fit_device.py to inspect the inputs to a fresh graph fit.
"""
from __future__ import annotations

import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parents[2]
A3 = ROOT / "Calibrated-Limits/a3_752t"
A5 = ROOT / "A5-C8-C4-Calibration/data/486t_nostack"
CASE = {"P16": "P1", "P128": "P2", "P90": "P3", "D16": "D1", "D128": "D2"}
INPUT = {"D1": 16384, "D2": 131072}
CALLS = {"GMM1": 40, "GMM2": 40, "GDN": 30, "QSA": 10, "Indexer": 10}


def _read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _anchor(hw, case, stage, shapes, groups, elapsed, source):
    if (groups.keys() != CALLS.keys() or not shapes
            or not all(b > 0 and q > 0 and h >= 0 for b, q, h in shapes)
            or not all(math.isfinite(t) and t > 0 for t in [elapsed, *groups.values()])):
        raise ValueError(f"Invalid anchor {source}")
    return dict(hw=hw, case=case, stage=stage, shapes=shapes, groups_ms=groups,
                elapsed_ms=elapsed, source=source)


def _a3():
    # A3 operators.csv stores per-window medians across rank_steps. Join on
    # rank, split and the actual workload, including the active and padded B.
    timings = defaultdict(list)
    for r in _read(A3 / "a3_rank_timing.csv"):
        case, rank, q = r["case"], int(r["rank"]), int(r["query"])
        if case.startswith("P"):
            if q != 7680 or r["query_scope"] != "single":
                continue
        elif rank != 0 or r["split"] != "train":
            continue
        key = (case, rank, r["split"], q, int(r["seq_est"]), int(r["active"]), int(r["graph"]))
        timings[key].append(r)

    operators = defaultdict(dict)
    for r in _read(A3 / "operators.csv"):
        key = (r["case"], int(r["rank"]), r["split"], int(r["q"]),
               int(r["seq_est"]), int(r["local_batch"]), int(r["graph_batch"]))
        if r["op"] in operators[key]:
            raise ValueError(f"Duplicate A3 {key} {r['op']}")
        operators[key][r["op"]] = r

    for key, rows in timings.items():
        name, rank, split, q, end, active, graph = key
        case = CASE[name]
        decode = case.startswith("D")
        n = len(rows)
        counts = {op: calls if decode else calls // 2 for op, calls in CALLS.items()}
        if decode:
            counts["GDN_commit"] = 3  # Three ten-layer launches per verification cycle.
        costs = {}
        for op, calls in counts.items():
            r = operators[key][op]
            if int(r["rank_steps"]) != n or int(r["calls"]) != n * calls:
                raise ValueError(f"Inconsistent A3 window {key} {op}")
            costs[op] = float(r["actual_us"]) * calls / 1000
        source = f"a3_752t/operators.csv + a3_rank_timing.csv {name} rank={rank} {split}"
        if decode:
            costs["GDN"] += costs.pop("GDN_commit")
            history = INPUT[case] + 512 - q
            if end != history + q or not all(r["start_to_next_ms"] for r in rows):
                raise ValueError(f"Incomplete A3 cycle {key}")
            elapsed = mean(float(r["start_to_next_ms"]) for r in rows)
            source += f" n={n} mean(start_to_next_ms) active={active} graph={graph}"
        else:
            row, = rows
            history = end - q
            if int(row["pp"]) != rank or int(row["history_est"]) != history:
                raise ValueError(f"Inconsistent A3 stage {key}")
            elapsed = float(row["span_ms"])
            source += f" step={row['step']} span_ms incl. gap_ms={row['gap_ms']}"
        yield _anchor("A3", case, rank, [[graph, q, history]], costs, elapsed, source)


def _a5():
    # The no-stack comparison export already aligns each measured call with
    # the graph scopes. Its D GDN contains 1/10 of a ten-layer state commit.
    groups = defaultdict(dict)
    rename = {"GMM1+SwiGLU": "GMM1", "IndexScore": "Indexer", "GDN+commit/10": "GDN"}
    for r in _read(A5 / "comparison.csv"):
        key = (r["case"], r["step"], r["split"])
        op = rename.get(r["op"], r["op"])
        if op in groups[key]:
            raise ValueError(f"Duplicate A5 {key} {op}")
        groups[key][op] = float(r["actual_us"]) * CALLS[op] / 1000

    src = "486t_nostack/comparison.csv + workloads.csv"
    prefix = []
    for r in _read(A5 / "workloads.csv"):
        name, step, split = r["case"], r["step"], r["split"]
        case = CASE[name.upper()]
        if case.startswith("D") and split != "train":
            continue
        if case == "P1" and split == "repeat":
            continue
        layout = json.loads(r["layout_q_end_count"])
        tokens = sum(q * b for q, end, b in layout)
        if tokens != int(r["graph_tokens"]) or sum(t[2] for t in layout) != int(r["graph"]):
            raise ValueError(f"Inconsistent A5 workload {name} {step}")
        costs = groups[name, step, split]
        elapsed = float(r["span_ms"])
        source = f"{src} {name} step={step} {split} span_ms"
        if case == "P3":
            prefix.append((tokens, costs, elapsed))
            continue
        (q, end, graph), = layout
        history = end - q
        if case.startswith("D"):
            # Fit the measured step at the common nominal half-output position.
            # Captured A5 end estimates differ slightly from this convention.
            history = INPUT[case] + 512 - q
            source += f" active={r['active']} graph={graph} captured_end={end} nominal_end={q+history}"
        elif q != 8192 or graph != 1:
            raise ValueError(f"Unexpected A5 prefill {layout}")
        yield _anchor("A5", case, 0, [[graph, q, history]], costs, elapsed, source)

    # Four observed steps, three packed. The two shapes below represent an
    # equivalent request with 76 aligned local prefix blocks. No actual
    # two-chunk request was isolated. This is not a per-request latency.
    hit, length = 76 * 1536, 131072
    fresh = length - hit
    total = sum(tokens for tokens, _, _ in prefix)
    if len(prefix) != 4 or total != 30208 or any(g.keys() != CALLS.keys() for _, g, _ in prefix):
        raise ValueError("Incomplete A5 P3 mixed-layout capture")
    equivalents = total / fresh
    costs = {op: sum(g[op] for _, g, _ in prefix) / equivalents for op in CALLS}
    elapsed = sum(span for _, _, span in prefix) / equivalents
    shapes = [[1, 8192, hit], [1, fresh - 8192, hit + 8192]]
    yield _anchor("A5", "P3", 0, shapes, costs, elapsed,
                  f"{src} p90 steps=0-3 packed equivalent, groups and span_ms / ({total}/{fresh})")


def anchors():
    """Return all captured full-chunk, decode-training and P3 equivalent anchors."""
    records = [*_a3(), *_a5()]
    counts = Counter((a["hw"], a["case"], a["stage"]) for a in records)
    expected = {("A3", case, stage): n for stage in (0, 1) for case, n in (("P1", 1), ("P2", 3))}
    expected.update({("A5", "P1", 0): 2, ("A5", "P2", 0): 4, ("A5", "P3", 0): 1})
    expected.update({(hw, case, 0): 1 for hw in ("A3", "A5") for case in INPUT})
    if counts != expected:
        raise ValueError(f"Unexpected Qwen4 archive coverage {counts}")
    return records


if __name__ == "__main__":
    print(json.dumps(anchors(), indent=2, allow_nan=False))
