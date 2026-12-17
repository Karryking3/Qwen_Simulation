# -------------------------------------------------------------------------
# This file is part of the MindStudio project.
# Copyright (c) 2026 Huawei Technologies Co.,Ltd.
#
# MindStudio is licensed under Mulan PSL v2.
# You can use this software according to the terms and conditions of the Mulan PSL v2.
# You may obtain a copy of Mulan PSL v2 at:
#
#          http://license.coscl.org.cn/MulanPSL2
#
# THIS SOFTWARE IS PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES OF ANY KIND,
# EITHER EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO NON-INFRINGEMENT,
# MERCHANTABILITY OR FIT FOR A PARTICULAR PURPOSE.
# See the Mulan PSL v2 for more details.
# -------------------------------------------------------------------------
"""Per-rank work estimates for Qwen CUDA kernels. No global estimator overrides.

Times in microseconds. Byte counts describe tensor payload hypotheses, not
hardware counters. The large-payload alternative is a sensitivity check.
"""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Work:
    flops: float
    payload: float
    alternate: float
    precision: str

    def limits(self, peak_tflops: float, bandwidth_tb_s: float) -> dict[str, float]:
        """Compute and cold-payload times overlap in the ideal roofline."""
        if not all(isfinite(v) and v > 0 for v in (peak_tflops, bandwidth_tb_s)):
            raise ValueError("Peaks must be finite and positive")
        compute = self.flops / (peak_tflops * 1e6)
        memory = self.payload / (bandwidth_tb_s * 1e6)
        return {
            "compute_us": compute,
            "payload_us": memory,
            "roof_us": max(compute, memory),
            "alternate_io_us": self.alternate / (bandwidth_tb_s * 1e6),
        }


def qwen_work(
    model: str,
    q: int,
    seq: int,
    batch: int,
    *,
    decode: bool,
    kv_bytes: int = 2,
    index_bytes: int = 1,
) -> dict[str, Work]:
    """Main-model kernels only. Q4 is TP1, Q38 is TP4 with balanced EP4.

    Pass executed batch for padded CUDA graphs, or logical batch for useful
    work. Excludes draft layers, queueing, communication and host time.
    """
    if (
        batch < 1
        or q < 1
        or seq < q
        or (decode and q != 4)
        or (not decode and batch != 1)
    ):
        raise ValueError(
            "Expected a single prefill or four verification positions per request"
        )
    if kv_bytes not in (1, 2) or index_bytes not in (1, 2):
        raise ValueError("Choose FP8 or BF16 cache payload")
    if model == "Q4":
        hidden, ffn, experts, topk, tp, heads, kv, key, value = (
            2048,
            512,
            256,
            8,
            1,
            16,
            2,
            16,
            32,
        )
    elif model == "Q38":
        hidden, ffn, experts, topk, tp, heads, kv, key, value = (
            2560,
            640,
            512,
            10,
            4,
            6,
            1,
            4,
            12,
        )
    else:
        raise ValueError("Unsupported model")
    tokens = batch * q
    work = {}
    # Routing without replacement within a token, independent across tokens.
    rows = tokens * topk / tp
    active = experts / tp * (1 - (1 - topk / experts) ** tokens)
    for op, k, n in (("GMM1", hidden, 2 * ffn), ("GMM2", ffn, hidden)):
        io = rows * (k + 2 * n)
        work[op] = Work(
            2 * rows * k * n,
            io + active * k * n,
            io + min(rows, experts / tp) * k * n,
            "FP8",
        )
    if not decode:
        for op, k, n in (
            ("GDN_in", hidden, 2 * (key + value) * 128),
            ("GDN_out", value * 128, hidden),
        ):
            io = 2 * (tokens * (k + n) + k * n)
            work[op] = Work(2 * tokens * k * n, io, io, "BF16")
    # Equivalent recurrent work: state projection, rank-one update, and output.
    # The chunk algorithm executes additional operations. This is useful work.
    state = 4 * batch * value * 128 * 128
    acts = 2 * tokens * 128 * (2 * key + 2 * value)
    work["GDN"] = Work(
        6 * tokens * value * 128 * 128,
        acts + state * (1 + int(seq > q)),
        acts + state * (q + 1 if decode else 2),
        "FP32" if decode else "BF16",
    )
    visible = range(seq - q + 1, seq + 1)
    selected = [min(x // 4, 512) * 4 + x % 4 for x in visible]
    # No second scan of the indexer's candidates inside sparse attention.
    pairs = batch * sum(selected)
    qo = 4 * tokens * heads * 256
    kv_bytes = 2 * kv_bytes * kv * 256
    work["QSA"] = Work(
        4 * heads * 256 * pairs,
        qo + batch * max(selected) * kv_bytes,
        qo + pairs * kv_bytes,
        "BF16",
    )
    candidates = batch * sum(x // 4 for x in visible)
    idx = index_bytes * 128 * (tokens * 4 + batch * (seq // 4)) + 4 * candidates
    work["IndexScore"] = Work(
        2 * 4 * 128 * candidates,
        idx,
        idx + (2 - index_bytes) * 128 * (tokens * 4 + batch * (seq // 4)),
        "FP8" if index_bytes == 1 else "BF16",
    )
    return work


def estimate_us(roof_us: float, efficiency: float) -> float:
    """Estimate kernel time using a matched, physically admissible calibration."""
    if not isfinite(roof_us) or roof_us < 0 or not 0 < efficiency <= 1:
        raise ValueError("Check work, device peaks and measured efficiency")
    return roof_us / efficiency
