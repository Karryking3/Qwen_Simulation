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

# Work.limits accepts decimal TB/s. DeviceProfile specifies 4 TiB/s.
HBM_TB_S = 4 * 1024**4 / 1e12

# Hardware SKU specs matching tensor_cast/device.py Chip.C425T and Chip.C486T
SPECS: dict[str, dict[str, float]] = {
    "A5_425T_28C": {
        "FP4": 1512.0,
        "FP8": 756.0,
        "BF16": 378.0,
        "FP32": 189.0,
        "FP32_GP": 24.0,
        "BF16_GP": 47.0,
        "HBM": HBM_TB_S,
    },
    "A5_486T_32C": {
        "FP4": 1730.0,
        "FP8": 865.0,
        "BF16": 432.0,
        "FP32": 216.0,
        "FP32_GP": 27.0,
        "BF16_GP": 54.0,
        "HBM": HBM_TB_S,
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


def scale_measured_to_486t_us(
    measured_425t_us: float, factor: float = SCALE_425T_TO_486T
) -> float:
    """Convert 28-core 425T measured latency to 32-core 486T reference (+30% speedup)."""
    if (
        not isfinite(measured_425t_us)
        or measured_425t_us < 0
        or not isfinite(factor)
        or factor <= 0
    ):
        raise ValueError(
            "Measured latency and scale factor must be valid positive values"
        )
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
    lin_flops = sum(
        w_frac * 2.0 * tokens * k_d * n_d for w_frac, k_d, n_d in weighted_linear_specs
    )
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
        payload=acts_bytes
        + (state_bytes * (1 + int(seq > q)) if not decode else state_bytes),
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
    idx_payload = (
        index_bytes * 128 * (tokens * 4 + batch * (seq // 4)) + 4.0 * candidates
    )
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


# Only this Qwen4 W4A8C8 path has been observed on the 32-core A5. The
# historical 425T and hypothetical C4 profiles above remain separate.
PROFILE_486T = "Qwen4-35B-A3B/A5-486T-32C/W4A8C8-MXFP/TP1-MTP2/v1"
Layout = tuple[tuple[int, int, int], ...]


def _attention_486t(layout: Layout, decode: bool, active: int) -> dict[str, Work]:
    pairs = kv_once = candidates = index_keys = valid = 0
    for q, end, count in layout:
        requests = active if decode else count
        lengths = range(end - q + 1, end + 1)
        selected = [4 * min(512, x // 4) + x % 4 for x in lengths]
        pairs += requests * sum(selected)
        kv_once += requests * max(selected)
        candidates += requests * sum(x // 4 for x in lengths)
        index_keys += requests * (end // 4)
        valid += requests * q
    # The prefill GBSA receives restored BF16 pages, separately from
    # UnionSparseGen and page restoration. Decode consumes MXFP8 directly.
    width = 1 + 1 / 32 if decode else 2
    qo = valid * 16 * 256 * (width + 2)
    kv = 2 * 2 * 256 * width
    # QuantLightningIndexerV2 has FP32 scales and weights, INT32 indices.
    # Materializing all candidate scores is an alternative, not compulsory.
    idx = (valid * 4 + index_keys) * (128 + 4) + valid * (4 * 4 + 512 * 4)
    return {
        "QSA": Work(
            4 * 16 * 256 * pairs,
            qo + kv * kv_once,
            qo + kv * pairs,
            "FP8" if decode else "BF16",
        ),
        "IndexScore": Work(2 * 4 * 128 * candidates, idx, idx + 4 * candidates, "FP8"),
    }


def qwen4_486t_work(
    layout: Layout,
    *,
    decode: bool = False,
    active_batch: int | None = None,
    commit_tokens: float = 1.0,
) -> dict[str, Work]:
    """Compute work per main-model call for a single A5 486T rank.

    Each tuple is (query tokens, end position including query, graph requests).
    Use separate entries for packed prefill. For MTP2 decode, active_batch
    excludes padding. commit_tokens is the mean accepted length including the
    guaranteed position. State commit is one ten-layer launch. Traffic counts
    are conditional tensor payloads, not measured HBM transactions.
    """
    if not layout or any(q < 1 or end < q or count < 1 for q, end, count in layout):
        raise ValueError("Invalid query length, end position or graph batch")
    graph = sum(count for _, _, count in layout)
    active = graph if active_batch is None else active_batch
    if not 1 <= active <= graph or not 1 <= commit_tokens <= 3:
        raise ValueError("Invalid active batch or MTP2 acceptance")
    if (decode and (len(layout) != 1 or layout[0][0] != 3)) or (
        not decode and active != graph
    ):
        raise ValueError("Expected uniform MTP2 verification or unpadded prefill")
    tokens = sum(q * count for q, _, count in layout)
    result = _attention_486t(layout, decode, active)
    # The profiler shows actual routed matrices with 8 * graph_tokens rows.
    # GMM1 writes 1024 BF16 channels. SwiGLU and requantization are separate.
    mx8 = 1 + 1 / 32
    mx4 = 0.5 + 1 / 32
    rows = tokens * 8
    touched = 256 * (1 - (1 - 8 / 256) ** tokens)
    for name, k, n in (("GMM1", 2048, 1024), ("GMM2", 512, 2048)):
        io = rows * (k * mx8 + n * 2)
        result[name] = Work(
            2 * rows * k * n,
            io + touched * k * n * mx4,
            io + min(256, rows) * k * n * mx4,
            "FP8",
        )
    io = rows * (1024 * 2 + 512 * mx8)
    # Two multiplies per output, excluding the nonlinear evaluation.
    result["RoutedSwiGLU"] = Work(2 * rows * 512, io, io, "BF16_GP")
    # Distinguish BF16 GDN output from FP8 attention output, even at the
    # same dimensions. MatMulV3 router output is FP32.
    for name, k, n, precision in (
        ("GDN_in", 2048, 12288, "FP8"),
        ("GDN_out", 4096, 2048, "BF16"),
        ("QKV", 2048, 9216, "FP8"),
        ("QSA_out", 4096, 2048, "FP8"),
        ("Index_proj", 2048, 640, "FP8"),
        ("Shared_up", 2048, 1024, "FP8"),
        ("Shared_down", 512, 2048, "FP8"),
        ("Router", 2048, 256, "BF16"),
    ):
        width = mx8 if precision == "FP8" else 2
        io = width * (tokens * k + k * n) + (4 if name == "Router" else 2) * tokens * n
        result[name] = Work(2 * tokens * k * n, io, io, precision)

    # Both low-rank projections are visible in TextGatedResidual.
    hc = 2 * (tokens * (8192 + 2048 + 4) + 2 * 8192 * 256 + 4 * 8192)
    result["HC"] = Work(4 * tokens * 8192 * 256, hc, hc + 4 * tokens * 256, "BF16")
    elements = 32 * 128 * 128
    state = active * elements * 2
    acts = tokens * 2 * 128 * (2 * 16 + 2 * 32)
    if decode:
        # RecoverSSM verifies against a BF16 checkpoint and emits FP32
        # correction, key and decay records. The commit uses three vector
        # operations per accepted position, with optional boundary writes.
        record = active * 32 * (128 + 128 + 1) * 4
        io = acts + state + 3 * record
        result["GDN"] = Work(4 * active * 3 * elements, io, io + 2 * state, "BF16")
        traffic = 10 * (2 * state + commit_tokens * record)
        result["GDN_commit"] = Work(
            10 * 3 * active * elements * commit_tokens,
            traffic,
            10 * (3 * state + 3 * record),
            "FP32_GP",
        )
    else:
        prior = sum(count for q, end, count in layout if end > q)
        io = acts + state + prior * elements * 2
        chunks = sum(((q + 63) // 64) * count for q, _, count in layout)
        result["GDN"] = Work(
            6 * tokens * elements, io, io + 2 * chunks * elements * 2, "BF16"
        )
    return result


def bounds_486t(work: Work) -> dict[str, float]:
    """Conditional 32-core bounds, in microseconds, without a 425T scale factor."""
    spec = SPECS["A5_486T_32C"]
    return work.limits(spec[work.precision], spec["HBM"])


def calibration_key_486t(
    layout: Layout, decode: bool, active_batch: int
) -> tuple[str, int]:
    """Return a regime and position for this measured single-rank profile."""
    if decode:
        if len(layout) != 1 or layout[0][0] != 3:
            raise ValueError("Unsupported decode layout")
        _, end, batch = layout[0]
        return f"D/{active_batch}/{batch}", end
    if len(layout) == 1 and layout[0][2] == active_batch == 1:
        return f"P/{layout[0][0]}", layout[0][1]
    if len(layout) == active_batch == 2 and all(
        count == 1 and 116736 <= end - q < end <= 131072 for q, end, count in layout
    ):
        # A shared-prefix bucket, with no inference of a single logical length
        # from compacted physical pages.
        return "P90/packed", sum(q for q, _, _ in layout)
    raise ValueError("No matching prefill regime")


def predict_486t_us(
    profile: dict,
    layout: Layout,
    *,
    decode: bool = False,
    active_batch: int | None = None,
    commit_tokens: float | None = None,
) -> dict[str, float]:
    """Apply local operator coefficients, without overriding TensorCast globally.

    Only interpolate single-request prefill at a fixed chunk size. Match
    decode by graph and logical batch. Use the captured mean commit length
    unless explicitly supplied. Older profiles without acceptance data need
    an explicit value for decode. Restrict packed splits when recorded.
    """
    if profile.get("id") != PROFILE_486T:
        raise ValueError("Wrong A5 calibration profile")
    active = sum(n for _, _, n in layout) if active_batch is None else active_batch
    key, x = calibration_key_486t(layout, decode, active)
    table = profile["anchors"].get(key, {})
    points = sorted(map(int, table))
    if (
        not points
        or x < points[0]
        or x > points[-1]
        or (x not in points and not key.startswith("P/"))
    ):
        raise ValueError("Workload is outside the calibrated A5 range")
    if key == "P90/packed" and "packed_queries" in profile:
        queries = sorted(q for q, _, _ in layout)
        if queries not in profile["packed_queries"].get(str(x), []):
            raise ValueError("Unmeasured packed query split")
    if commit_tokens is None:
        if decode:
            commit_tokens = profile.get("commit_tokens", {}).get(key, {}).get(str(x))
            if commit_tokens is None:
                raise ValueError(
                    "Provide commit_tokens for profiles without MTP acceptance"
                )
        else:
            commit_tokens = 1.0
    work = qwen4_486t_work(
        layout, decode=decode, active_batch=active, commit_tokens=commit_tokens
    )
    lower = max(v for v in points if v <= x)
    upper = min(v for v in points if v >= x)
    if lower == upper:
        return {
            op: estimate_us(bounds_486t(w)["roof_us"], table[str(x)][op])
            for op, w in work.items()
            if op in table[str(x)]
        }

    def excess(pos: int) -> dict[str, float]:
        refs = qwen4_486t_work(((layout[0][0], pos, 1),))
        result = {}
        for op, eta in table[str(pos)].items():
            roof = bounds_486t(refs[op])["roof_us"]
            result[op] = estimate_us(roof, eta) - roof
        return result

    left, right = excess(lower), excess(upper)
    weight = (x - lower) / (upper - lower)
    return {
        op: bounds_486t(w)["roof_us"] + (1 - weight) * left[op] + weight * right[op]
        for op, w in work.items()
        if op in left and op in right
    }
