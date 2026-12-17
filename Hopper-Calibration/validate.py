"""Calibrate only main-model CUDA operator calls. Nothing is fitted to step latency."""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

from measure import BATCH, ROOT, save

sys.path.insert(
    0,
    str(
        Path(sys.argv[1]) / "tensor_cast" / "performance_model"
        if len(sys.argv) > 1
        else ROOT / "snapshot"
    ),
)
from hopper_qwen_calibration import estimate_us, qwen_work

# Dense peaks and nominal HBM from tensor_cast/device.py. FP32 is vector peak.
SPECS = {
    "H20": dict(FP8=296, BF16=148, FP32=22, HBM=4.0),
    "H200": dict(FP8=1979, BF16=989.5, FP32=67, HBM=4.8),
}


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig") as fp:
        return list(csv.DictReader(fp))


def records():
    steps = {
        (int(x["source"]), x["rank"], int(x["step"])): x for x in read("steps.csv")
    }
    groups = defaultdict(list)
    for x in read("calls.csv"):
        i, j = int(x["source"]), int(x["step"])
        s = steps[i, x["rank"], j]
        groups[
            i,
            s["model"],
            s["gpu"],
            s["case"],
            int(s["q"]),
            int(s["seq"]),
            int(s["b"]),
            int(x["executed"]),
            x["op"],
        ].append(x)
    rows = []
    for (i, m, h, case, q, seq, b, padded, op), items in sorted(groups.items()):
        dec = i in BATCH
        spec = SPECS[h]

        def work(n):
            return qwen_work(m, q, seq, n, decode=dec, kv_bytes=1 if m == "Q38" else 2)[
                op
            ]

        w = work(padded)
        useful = work(b)
        peak = spec[w.precision]
        limits = w.limits(peak, spec["HBM"])
        dates = sorted(set(int(x["step"]) for x in items))
        ranks = 4 if i < 5 else 1
        assert len(items) == len(dates) * ranks
        if not dec:
            region = "first" if seq == q else "cached"
            role = (
                "trace"
                if case != "P2"
                else "fit"
                if seq == q or seq % 16384 == 0
                else "shape"
            )
            partitions = [(role, items)]
        elif i == 1:
            region = "D2"
            partitions = [("trace", items)]
        else:
            region = case
            mid = dates[len(dates) // 2]
            partitions = [
                (role, [x for x in items if (int(x["step"]) < mid) == first])
                for role, first in (("fit", True), ("time", False))
            ]
        for role, t in partitions:
            samples = sorted(float(x["median_us"]) for x in t)
            actual = median(samples)
            eff = limits["roof_us"] / actual
            key = f"{m}/{h}/{region}/{op}"
            expected = cap = ""
            if op in ("GMM1", "GMM2") and m == "Q4" and dec:
                k, n = (2048, 1024) if op == "GMM1" else (512, 2048)
                activation = padded * q * 8 * (k + 2 * n)
                expected = (w.payload - activation) / (k * n)
                cap = (actual * spec["HBM"] * 1e6 - activation) / (k * n)
            rows.append(
                dict(
                    expected_experts=expected,
                    cold_weight_equivalents=cap,
                    source=i,
                    model=m,
                    gpu=h,
                    case=case,
                    q=q,
                    seq=seq,
                    b=b,
                    executed=padded,
                    op=op,
                    precision=w.precision,
                    role=role,
                    key=key,
                    rank_steps=len(samples),
                    calls=sum(int(x["calls"]) for x in t),
                    actual_us=actual,
                    p10_us=samples[int(0.1 * len(samples))],
                    p90_us=samples[int(0.9 * len(samples))],
                    mean_us=sum(float(x["sum_us"]) for x in t)
                    / sum(int(x["calls"]) for x in t),
                    gflop=w.flops / 1e9,
                    payload_MB=w.payload / 1e6,
                    **limits,
                    useful_roof_us=useful.limits(peak, spec["HBM"])["roof_us"],
                    compute_pct=100 * limits["compute_us"] / actual,
                    payload_pct=100 * limits["payload_us"] / actual,
                    efficiency=eff,
                    flag="check_payload_or_shape" if eff > 1 else "ok",
                )
            )
    return rows


def fit(rows):
    profile = {}
    for key in sorted({r["key"] for r in rows if r["role"] == "fit"}):
        t = [
            r
            for r in rows
            if r["key"] == key and r["role"] == "fit" and r["flag"] == "ok"
        ]
        if t:
            profile[key] = dict(
                efficiency=median(r["efficiency"] for r in t),
                batch=t[0]["executed"],
                source=t[0]["source"],
                n_shapes=len(t),
            )
    return profile


def evaluate(rows, profile):
    for r in rows:
        spec = profile.get(r["key"])
        r.update(predicted_us="", error_pct="")
        if spec and spec["batch"] == r["executed"]:
            pred = estimate_us(r["roof_us"], spec["efficiency"])
            r.update(predicted_us=pred, error_pct=100 * (pred / r["actual_us"] - 1))
    summary = []
    for role in ("trace", "time", "shape"):
        for op in sorted({r["op"] for r in rows}):
            t = [
                r
                for r in rows
                if r["role"] == role and r["op"] == op and r["error_pct"] != ""
            ]
            if not t:
                continue
            summary.append(
                dict(
                    holdout=role,
                    op=op,
                    points=len(t),
                    mape=mean(abs(r["error_pct"]) for r in t),
                    max_ape=max(abs(r["error_pct"]) for r in t),
                )
            )
    save("validation.csv", summary)
    diagnostics(rows)
    save("operators.csv", rows)
    (ROOT / "profile.json").write_text(
        json.dumps(dict(peaks=SPECS, operators=profile), indent=2) + "\n"
    )
    print(
        len(rows),
        len(profile),
        "outside",
        [
            (x["source"], x["op"], round(x["efficiency"], 2))
            for x in rows
            if x["flag"] != "ok"
        ],
    )


def diagnostics(rows):
    # Separate empirical, same-shape references for cases that cannot
    # support a transferable efficiency. Keep the original holdout intact.
    records = []
    for r in rows:
        if r["flag"] == "ok" or r["role"] != "fit":
            continue
        (test,) = [x for x in rows if x["key"] == r["key"] and x["role"] == "time"]
        records.append(
            dict(
                source=r["source"],
                op=r["op"],
                calibration="same_shape_only",
                train_us=r["actual_us"],
                test_us=test["actual_us"],
                pct=100 * (r["actual_us"] / test["actual_us"] - 1),
            )
        )
    save("empirical_only.csv", records)


if __name__ == "__main__":
    rows = records()
    evaluate(rows, fit(rows))
