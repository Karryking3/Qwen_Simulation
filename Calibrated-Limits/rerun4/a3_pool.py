"""Read-only A3 MTP3 decode memory audit. Run python3 -B a3_pool.py.

All batches are per DP. Q4 TP1 reproduces deployment/replay/common.py.
TP2 holds the old TP1 pool fixed as a sensitivity. Q38 has only the old
TensorCast scan, so its affine trend is for planning where to sample.
No memory result here certifies throughput, scheduler or service capacity.
"""
from __future__ import annotations

import json
import re
import runpy
import tarfile
from fractions import Fraction
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REPLAY = ROOT / "Qwen4-35b-a3b-Simulation/deployment/replay/common.py"
ARCHIVE = ROOT / "Qwen3.8-flash-next/raw/pytorch210-and-audit.tar.gz"
LENGTHS = {"D1": 16384, "D2": 131072}
LINE = re.compile(
    r"Concurrency: (\d+), parallel: TP=(\d+) \| PP=1 \| DP=(\d+) \| EP=8 "
    r"\| MOE-TP=1 \| MOE-DP=1 \| MTP=3/acc=2\.1, Memory Left: (-?\d+\.\d\d) GB"
)


def q4(case, tp):
    """Single physical card, one or two DP replicas, independent C8 KV."""
    if tp not in (1, 2):
        raise ValueError(tp)
    length = LENGTHS[case]
    aligned = ((length + 1024 + 3 + 1023) // 1024) * 1024
    # 10 main QSA layers + 1 reused MTP layer. The indexer is TP replicated.
    unit = 11 * 2 * (2 // tp) * 256 + 10 * 132 // 4
    fixed = 30 * (32 // tp) * 128 * 128 * 2 + 10 * 1024 * unit
    cost = aligned * unit + fixed
    upper = int(33.89 * 2**30 // cost)
    if tp == 1 and upper != runpy.run_path(str(REPLAY))["cap"]("A3", 8, length):
        raise ValueError("Q4 TP1 deployment model changed")
    return dict(tp=tp, dp=2 // tp, max_b=upper, pool_gib=33.89,
                aligned_tokens=aligned, token_bytes=unit, fixed_bytes=fixed,
                bytes_per_request=cost, source="deployment_replay" if tp == 1 else "same_pool_sensitivity")


def _crossing(points):
    """Bounds on A/B for remaining GiB = A - B*b, using all rounded labels.

    The feasible polygon is an intersection of ±0.005 GiB strips. Its
    extrema for A/B occur at vertices since B is positive throughout.
    """
    e = Fraction(1, 200)
    edges = [(b, y + d) for b, y in points.items() for d in (-e, e)]
    roots = []
    for (x, y), (z, w) in combinations(edges, 2):
        if x == z:
            continue
        slope = (y - w) / (z - x)
        intercept = y + slope * x
        if slope > 0 and all(abs(intercept - slope * b - m) <= e for b, m in points.items()):
            roots.append(intercept / slope)
    if not roots:
        raise ValueError("No common affine trend for the rounded memory labels")
    return min(roots), max(roots)


def _q38(tar, case):
    folder = f"decode210/scan/D{LENGTHS[case] // 1024}K_A3_8_mtp3/"
    command = tar.extractfile(folder + "command.txt").read().decode()
    required = ("--reserved-memory-gb 6.4", "--quantize-attention-action INT8",
                "--device ATLAS_800_A3_752T_128G_DIE", "--output-length 1024")
    if not all(x in command for x in required) or tar.extractfile(folder + "exit").read().strip() != b"0":
        raise ValueError(folder)
    by_tp = {1: {}, 2: {}, 4: {}}
    for raw in tar.extractfile(folder + "run.log"):
        match = LINE.search(raw.decode())
        if not match:
            continue
        active, tp, dp = map(int, match.groups()[:3])
        if tp * dp != 8 or active % dp or active // dp in by_tp[tp]:
            raise ValueError(match.group())
        by_tp[tp][active // dp] = Fraction(match[4])
    result = {}
    for tp, points in by_tp.items():
        lo, hi = _crossing(points)
        last = max(b for b, left in points.items() if left >= 0)
        fail = min((b for b, left in points.items() if left < 0), default=None)
        result[tp] = dict(tp=tp, dp=8 // tp, n=len(points), last_nonnegative_b=last,
                          left_gib=float(points[last]), first_negative_b=fail,
                          first_negative_gib=float(points[fail]) if fail else None,
                          affine_zero_b=[float(lo), float(hi)],
                          affine_max_b_range=[int(lo), int(hi)],
                          extrapolated=fail is None, source=folder + "run.log")
    return result


def build():
    with tarfile.open(ARCHIVE) as tar:
        return {"Q4": {case: {tp: q4(case, tp) for tp in (1, 2)} for case in LENGTHS},
                "Q38": {case: _q38(tar, case) for case in LENGTHS}}


if __name__ == "__main__":
    print(json.dumps(build(), indent=2, allow_nan=False))
