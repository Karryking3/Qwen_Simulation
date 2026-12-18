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
"""Per-rank work and roofline bounds for Qwen on Ascend A5.

No global estimator overrides are registered here. Times are in microseconds.
Byte counts represent minimum cold tensor payload traffic rather than measured
hardware counters, supporting roofline efficiency auditing on 28-core (425T)
and full 32-core (486T) Ascend A5 SKUs.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

# Hardware SKU specs matching tensor_cast/device.py Chip.C425T and Chip.C486T
SPECS: dict[str, dict[str, float]] = {
    "A5_425T_28C": {
        "FP4": 1512.0,
        "FP8": 756.0,
        "BF16": 378.0,
        "FP32": 189.0,
        "FP32_GP": 24.0,
        "BF16_GP": 47.0,
        "HBM": 4.0,
    },
    "A5_486T_32C": {
        "FP4": 1730.0,
        "FP8": 865.0,
        "BF16": 432.0,
        "FP32": 216.0,
        "FP32_GP": 27.0,
        "BF16_GP": 54.0,
        "HBM": 4.0,
    },
}

SCALE_425T_TO_486T = 1.30


@dataclass(frozen=True)
class Work:
    """Minimum mathematical FLOPs and cold payload bytes for an operator."""

    flops: float
    payload: float
    alternate: float
    precision: str

    def limits(self, peak_tflops: float, bandwidth_tb_s: float) -> dict[str, float]:
        """Return compute, payload and ideal roofline bounds in microseconds."""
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


def scale_measured_to_486t_us(measured_425t_us: float, factor: float = SCALE_425T_TO_486T) -> float:
    """Convert 28-core 425T measured latency to 32-core 486T reference (+30% speedup)."""
    if not isfinite(measured_425t_us) or measured_425t_us < 0 or not isfinite(factor) or factor <= 0:
        raise ValueError("Measured latency and scale factor must be valid positive values")
    return measured_425t_us / factor


def a5_qwen_work(
    model: str,
    q: int,
    seq: int,
    batch: int,
    *,
    tp: int = 1,
    ep: int = 1,
    decode: bool = False,
    kv_bytes: float = 1.03125,
    exp_w_bytes: float = 0.53125,
    index_bytes: float = 1.03125,
    shared_prec: str = "FP8",
) -> dict[str, Work]:
    """Estimate per-layer per-rank work on Ascend A5 for Q4 (Qwen4) and Q38 (Qwen3.8).

    Excludes host queueing, cross-card collectives and draft verification layers.
    """
    if batch < 1 or q < 1 or seq < q or tp < 1 or ep < 1:
        raise ValueError("Expected positive batch, query, seq, tp and ep")
    if model == "Q4":
        hidden, ffn, experts, topk, heads, kv, key_h, val_h, hc = (
            2048,
            512,
            256,
            8,
            16,
            2,
            16,
            32,
            4,
        )
    elif model == "Q38":
        hidden, ffn, experts, topk, heads, kv, key_h, val_h, hc = (
            2560,
            640,
            512,
            10,
            24,
            2,
            16,
            48,
            4,
        )
    else:
        raise ValueError(f"Unsupported model: {model}")

    local_heads = max(heads // tp, 1)
    local_kv = max(kv // tp, 1)
    local_key_h = max(key_h // tp, 1)
    local_val_h = max(val_h // tp, 1)
    local_experts = max(experts // ep, 1)
    tokens = batch * q

    work: dict[str, Work] = {}

    # 1. Routed MoE GroupedMatmul (GMM1: gate+up, GMM2: down)
    routed_rows = tokens * topk / max(ep, 1)
    active = local_experts * (1.0 - (1.0 - topk / experts) ** tokens)
    act_elem_bytes = 0.53125 if exp_w_bytes < 0.6 and shared_prec == "FP4" else 1.03125
    exp_prec = "FP4" if (exp_w_bytes < 0.6 and act_elem_bytes < 0.6) else "FP8"
    for op, k_dim, n_dim in (("GMM1", hidden, 2 * ffn), ("GMM2", ffn, hidden)):
        act_io = routed_rows * (k_dim * act_elem_bytes + n_dim * 2.0)
        w_cold = active * k_dim * n_dim * exp_w_bytes
        w_alt = min(routed_rows, local_experts) * k_dim * n_dim * exp_w_bytes
        work[op] = Work(
            flops=2.0 * routed_rows * k_dim * n_dim,
            payload=act_io + w_cold,
            alternate=act_io + w_alt,
            precision=exp_prec,
        )

    # 2. Shared dense linear projections per average hybrid layer:
    # 1/4 of layers run Attn (QKV + O) and 3/4 run GDN (in/out), plus SharedExpert every layer.
    attn_qkv_out = (2 * local_heads + 2 * local_kv) * 256
    attn_o_in = local_heads * 256
    gdn_in_out = 2 * (local_key_h + local_val_h) * 128 + 2 * local_val_h
    gdn_out_in = local_val_h * 128
    se_ffn = ffn
    weighted_linear_specs = [
        (0.25, hidden, attn_qkv_out),
        (0.25, attn_o_in, hidden),
        (0.75, hidden, gdn_in_out),
        (0.75, gdn_out_in, hidden),
        (1.00, hidden, 2 * se_ffn),
        (1.00, se_ffn, hidden),
    ]
    lin_flops = sum(w_frac * 2.0 * tokens * k_d * n_d for w_frac, k_d, n_d in weighted_linear_specs)
    lin_w_bytes = 1.03125 if shared_prec == "FP8" else 2.0
    lin_io = sum(
        w_frac * (tokens * (k_d + n_d) * 2.0 + k_d * n_d * lin_w_bytes)
        for w_frac, k_d, n_d in weighted_linear_specs
    )
    work["DenseLinear"] = Work(
        flops=lin_flops,
        payload=lin_io,
        alternate=lin_io,
        precision="FP8" if shared_prec == "FP8" else "BF16",
    )

    # 3. GDN Linear Attention core (single state read+write per sequence in Decode)
    state_bytes = 4.0 * batch * local_val_h * 128 * 128
    acts_bytes = 2.0 * tokens * 128 * (2 * local_key_h + 2 * local_val_h)
    work["GDN"] = Work(
        flops=6.0 * tokens * local_val_h * 128 * 128,
        payload=acts_bytes + (state_bytes * (1 + int(seq > q)) if not decode else state_bytes),
        alternate=acts_bytes + state_bytes * (q + 1 if decode else 2),
        precision="FP32" if decode else "BF16",
    )

    # 4. QSA Sparse Attention (selected blocks only, quantized KV payload)
    visible = range(seq - q + 1, seq + 1)
    selected = [min(x // 4, 512) * 4 + (x % 4) for x in visible]
    pairs = batch * sum(selected)
    qo_bytes = 4.0 * tokens * local_heads * 256
    kv_pair_bytes = 2.0 * kv_bytes * local_kv * 256
    work["QSA"] = Work(
        flops=4.0 * local_heads * 256 * pairs,
        payload=qo_bytes + batch * max(selected) * kv_pair_bytes,
        alternate=qo_bytes + pairs * kv_pair_bytes,
        precision="BF16",
    )

    # 5. QSA Indexer (4 indexer heads always replicated across TP)
    candidates = batch * sum(x // 4 for x in visible)
    idx_payload = index_bytes * 128 * (tokens * 4 + batch * (seq // 4)) + 4.0 * candidates
    work["IndexScore"] = Work(
        flops=2.0 * 4 * 128 * candidates,
        payload=idx_payload,
        alternate=idx_payload,
        precision="FP8",
    )

    # 6. Hyper-Connection RMSNorm / stream mixing (vector/bandwidth bound)
    hc_bytes = 2.0 * tokens * hc * hidden * 2.0
    work["HC"] = Work(
        flops=8.0 * tokens * hc * hidden,
        payload=hc_bytes,
        alternate=hc_bytes * 1.5,
        precision="BF16_GP",
    )

    return work


def estimate_us(roof_us: float, efficiency: float = 1.0) -> float:
    """Scale ideal roofline microseconds by efficiency in (0, 1]."""
    if not isfinite(roof_us) or roof_us < 0 or not 0 < efficiency <= 1.0:
        raise ValueError("Invalid roofline time or efficiency")
    return roof_us / efficiency
