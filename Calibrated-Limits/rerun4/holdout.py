"""Offline Qwen4 length holdouts. Run python3 -B holdout.py [--json].

Fit one roof efficiency per device, phase and aligned operator group on the
source case. Predict from target layouts only. Both directions reuse the same
archives, so their errors are paired diagnostics, not independent trials.
"""
from __future__ import annotations

import csv
import json
import math
import runpy
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import mean, median


ROOT = Path(__file__).resolve().parents[2]
A3 = ROOT / "Calibrated-Limits" / "a3_752t"
A5 = ROOT / "A5-C8-C4-Calibration"
DATA5 = A5 / "data" / "486t_nostack"


def _read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _calls(device, decode):
    """Main-model calls per A3 PP stage / local DP rank or A5 TP1 rank."""
    n = 20 if device == "A3" and not decode else 40
    return {
        "GMM1" if device == "A3" else "GMM1+SwiGLU": n,
        "GMM2": n,
        "QSA": n // 4,
        "Indexer" if device == "A3" else "IndexScore": n // 4,
        "GDN+commit/10" if decode else "GDN": n * 3 // 4,
    }


def _a3():
    windows = defaultdict(dict)
    for r in _read(A3 / "operators.csv"):
        case, q = r["case"], int(r["q"])
        if case.startswith("P") and q != 7680:  # P16 tails lack matching P128 chunks
            continue
        layout = ((q, int(r["seq_est"]), int(r["graph_batch"])),)
        shape = layout, int(r["local_batch"])
        window = windows[case, shape, r["rank"], r["split"]]
        if r["op"] in window:
            raise ValueError("Duplicate A3 operator")
        window[r["op"]] = r

    cases = defaultdict(lambda: defaultdict(list))
    for (case, shape, rank, split), group in windows.items():
        decode = case.startswith("D")
        actual, native = {}, {}
        for op, n in _calls("A3", decode).items():
            r = group[op.split("+")[0]]
            if int(r["calls"]) != n * int(r["rank_steps"]):
                raise ValueError((case, shape, op, rank, split))
            actual[op], native[op] = float(r["actual_us"]), float(r["baseline_us"])
            if op == "GDN+commit/10":
                c = group["GDN_commit"]
                if int(c["calls"]) * 10 != int(r["calls"]):
                    raise ValueError("Incorrect commit scope")
                # Three ten-layer commits. Native GDN already includes state writes.
                actual[op] += float(c["actual_us"]) / 10
        cases[case][shape].append((actual, native, None))
    return cases


def _a5():
    steps = defaultdict(dict)
    for r in _read(DATA5 / "comparison.csv"):
        group = steps[r["case"], r["step"]]
        if r["op"] in group:
            raise ValueError("Duplicate A5 operator")
        group[r["op"]] = r
    cases = defaultdict(lambda: defaultdict(list))
    for r in _read(DATA5 / "workloads.csv"):
        if r["split"] == "startup":
            continue
        case = "P3" if r["case"] == "p90" else r["case"].upper()
        layout = tuple(tuple(t) for t in json.loads(r["layout_q_end_count"]))
        shape = layout, int(r["active"])
        group = steps[r["case"], r["step"]]
        if group.keys() != _calls("A5", case.startswith("D")).keys():
            raise ValueError((case, shape))
        # In this export SwiGLU and commit have already been folded into the
        # corresponding native operator scopes, including the factor 3/30.
        cases[case][shape].append((
            {op: float(row["actual_us"]) for op, row in group.items()},
            {op: float(row["native_us"]) for op, row in group.items()},
            float(r["commit_tokens"]) if r["commit_tokens"] else None,
        ))
    return cases


@lru_cache(maxsize=1)
def _helpers():
    a3 = runpy.run_path(str(ROOT / "A3-Qwen4-Calibration/a3_qwen_calibration.py"))
    a5 = runpy.run_path(str(A5 / "patches/a5_qwen_calibration.py"))
    return a3["a3_qwen_work"], a5["qwen4_486t_work"], a5["bounds_486t"]


def _roof(device, decode, shape, source_commit):
    work3, work5, bounds5 = _helpers()
    layout, active = shape
    if device == "A3":
        (q, end, graph), = layout
        work = work3(q, end, active, decode=decode, graph_batch=graph)
        us = {op: w.limits()["roof_us"] for op, w in work.items()}
    else:
        work = work5(layout, active_batch=active, decode=decode,
                     commit_tokens=source_commit if decode else 1)
        us = {op: bounds5(w)["roof_us"] for op, w in work.items()}
        us["GMM1+SwiGLU"] = us["GMM1"] + us["RoutedSwiGLU"]
    if decode:
        us["GDN+commit/10"] = us["GDN"] + us["GDN_commit"] / 10
    return {op: us[op] for op in _calls(device, decode)}


def _predict(device, decode, source, test_shapes):
    """Only shape keys cross the test boundary. Each source shape gets one vote."""
    if not source or not test_shapes or set(source).intersection(test_shapes):
        raise ValueError("Empty or overlapping training and test shapes")
    commit = None
    if device == "A5" and decode:
        commit = median(median(x[2] for x in samples) for samples in source.values())
    efficiencies = defaultdict(list)
    for shape, samples in source.items():
        for op, roof in _roof(device, decode, shape, commit).items():
            efficiency = roof / median(x[0][op] for x in samples)
            if not 0 < efficiency <= 1:
                raise ValueError((device, shape, op, efficiency))
            efficiencies[op].append(efficiency)
    eta = {op: median(vals) for op, vals in efficiencies.items()}
    predictions = {}
    for shape in test_shapes:
        for op, roof in _roof(device, decode, shape, commit).items():
            predictions[shape, op] = (roof, roof / eta[op])
    return eta, commit, predictions


def _shape(shape):
    layout, active = shape
    return dict(layout=layout, active=active)


def _metrics(rows):
    total = sum(r["calls"] * r["actual_us"] for r in rows)

    def wape(key):
        return 100 * sum(r["calls"] * abs(r[key] - r["actual_us"]) for r in rows) / total

    worst = max(rows, key=lambda r: r["ape_pct"])
    return dict(points=len(rows), native_mape_pct=mean(abs(r["native_error_pct"]) for r in rows),
                mape_pct=mean(r["ape_pct"] for r in rows), weighted_ape_pct=wape("predicted_us"),
                native_weighted_ape_pct=wape("native_us"), max_ape_pct=worst["ape_pct"],
                worst=worst)


def _fold(device, cases, train_case, test_case):
    decode = test_case.startswith("D")
    source = defaultdict(list)
    target = cases[test_case]
    for name in train_case.split("+"):
        if name[0] != test_case[0] or name == test_case:
            raise ValueError("Expected distinct cases in the same phase")
        for shape, samples in cases[name].items():
            source[shape].extend(samples)
    # A5 P16 and P128 both contain q=8192, end=16384. Keep every target
    # chunk intact and discard every source observation of an overlapping key.
    excluded = sorted(source.keys() & target.keys())
    for shape in excluded:
        del source[shape]
    eta, commit, predictions = _predict(device, decode, source, sorted(target))
    rows = []
    for (shape, op), (roof, pred) in predictions.items():
        samples = target[shape]
        actual = median(x[0][op] for x in samples)
        native = median(x[1][op] for x in samples)
        if not all(math.isfinite(t) and t > 0 for t in (actual, native, pred)):
            raise ValueError((shape, op, actual, native, pred))
        error = 100 * (pred / actual - 1)
        rows.append(dict(**_shape(shape), op=op, calls=_calls(device, decode)[op],
                         observations=len(samples), roof_us=roof, predicted_us=pred,
                         actual_us=actual, native_us=native, error_pct=error,
                         ape_pct=abs(error), native_error_pct=100 * (native / actual - 1)))
    return dict(device=device, train_case=train_case, test_case=test_case,
                kind="mismatch_stress" if test_case == "P3" else "cross_case",
                train_shapes=len(source), test_shapes=len(target),
                train_layouts=[_shape(s) for s in sorted(source)],
                excluded_train_layouts=[_shape(s) for s in excluded],
                efficiency=eta, source_commit=commit, rows=rows, **_metrics(rows))


def build():
    """Return eight cross-case folds and one separate mismatched-prefix stress test."""
    folds = []
    for device, cases in (("A3", _a3()), ("A5", _a5())):
        for phase in ("P", "D"):
            for src, dst in (("16", "128"), ("128", "16")):
                folds.append(_fold(device, cases, phase + src, phase + dst))
        if device == "A5":
            folds.append(_fold(device, cases, "P16+P128", "P3"))
    return dict(folds=folds, limitations=[
        "Qwen4 A3 752T and A5 486T only. Source median efficiency per aligned operator.",
        "Retrospective holdout of timing labels conditional on the existing work model "
        "and recorded layouts. The physical model itself is not prospectively validated.",
        "Each shape uses a median over archived rank/window or steady-step observations. "
        "Calls weight WAPE over the five groups only. No end-to-end latency or throughput.",
        "Reverse folds reuse data. A3 P includes full q=7680 only. A5 P includes q=8192. "
        "The captures stop at 61440/40960 respectively, well before the end of P128.",
        "Decode changes both context and local batch. A5 uses source commit for both cases. "
        "A3 assumes one record in the minimum-traffic model.",
        "A3 P3 has no matched kernels. A5 P3 contains one q=6144 and three packed steps. "
        "Its stress fold has no same-layout cold counterpart and is excluded from primary folds.",
    ])


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print all shapes and signed errors")
    args = parser.parse_args()
    result = build()
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        print("Device  train -> test      shapes   n    native%    MAPE%    WAPE%   worst signed %")
        for f in result["folds"]:
            w = f["worst"]
            print(f"{f['device']} {f['train_case']:>9} -> {f['test_case']:<5} "
                  f"{f['train_shapes']:3}->{f['test_shapes']} {f['points']:4} "
                  f"{f['native_mape_pct']:10.2f} {f['mape_pct']:8.2f} "
                  f"{f['weighted_ape_pct']:8.2f} {w['op']} {w['error_pct']:+.2f} {w['layout']}")
        print(*result["limitations"], sep="\n")
