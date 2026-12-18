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
"""Qwen4-35B-A3B operator work per A3 die for PP2 prefill and DP2/EP2 decode.

All times are in microseconds. No global overrides. Byte counts describe
conditional payloads, not counter measurements. One MAC counts as two FLOPs.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from math import isfinite

# ATLAS_800_A3_752T_128G_DIE in tensor_cast/device.py, per die.
PEAK_TFLOPS = {"INT8": 752.0, "BF16": 353.9, "VECTOR_FP32": 11.0}
HBM_BYTES_PER_S = 1.6 * 1024**4


@dataclass(frozen=True)
class Work:
    """Useful FLOPs, assumed bytes and alternative bytes for one call."""

    flops: float
    payload: float
    alternate: float
    precision: str

    def limits(self) -> dict[str, float]:
        """Return conditional compute and memory lower bounds per A3 die."""
        if any(
            not isfinite(v) or v < 0 for v in (self.flops, self.payload, self.alternate)
        ):
            raise ValueError("Expected finite nonnegative work")
        compute = self.flops / (PEAK_TFLOPS[self.precision] * 1e6)
        memory = self.payload * 1e6 / HBM_BYTES_PER_S
        return {
            "compute_us": compute,
            "payload_us": memory,
            "roof_us": max(compute, memory),
            "alternate_io_us": self.alternate * 1e6 / HBM_BYTES_PER_S,
        }


def a3_qwen_work(
    q: int,
    seq: int,
    batch: int = 1,
    *,
    decode: bool = False,
    graph_batch: int | None = None,
    routed_rows: int | None = None,
) -> dict[str, Work]:
    """Estimate a main-layer call for a single chunk or uniform MTP3 verification.

    Batch is local to one DP rank. Decode assumes two equally loaded DP ranks
    sharing two expert partitions. Pass routed_rows if an expert histogram is
    available. Padded dense operators run at graph_batch. Length-aware kernels
    count valid requests. GDN_commit is a separate ten-layer kernel.
    """
    padded = batch if graph_batch is None else graph_batch
    if (
        q < 1
        or seq < q
        or batch < 1
        or padded < batch
        or (routed_rows is not None and routed_rows < 1)
    ):
        raise ValueError("Invalid request or routing dimensions")
    if (decode and q != 4) or (not decode and (batch != 1 or padded != 1)):
        raise ValueError("Expected MTP3 decode or single-request prefill")
    valid = batch * q
    tokens = padded * q
    out = {}
    # K, N, weight and activation precision, output bytes per element.
    for name, k, n, prec, width in (
        ("GDN_in", 2048, 12288, "INT8", 2),
        ("GDN_out", 4096, 2048, "BF16", 2),
        ("QKV", 2048, 9216, "INT8", 2),
        ("QSA_out", 4096, 2048, "INT8", 2),
        ("Index_proj", 2048, 640, "INT8", 2),
        ("Shared_up", 2048, 1024, "INT8", 4),
        ("Shared_down", 512, 2048, "INT8", 2),
        ("Router", 2048, 256, "BF16", 4),
    ):
        size = 1 if prec == "INT8" else 2
        io = size * (tokens * k + k * n) + width * tokens * n
        out[name] = Work(2 * tokens * k * n, io, io, prec)

    # W4A8 routed experts. The 4096-row dispatch output is a capacity.
    # Both DP ranks send top-8 routes, EP2 owns half of all 256 experts.
    ep = 2 if decode else 1
    rows = valid * 8 if routed_rows is None else routed_rows
    active = min(rows, 256 / ep * (1 - (1 - 8 / 256) ** (valid * ep)))
    for name, k, n in (("GMM1", 2048, 1024), ("GMM2", 512, 2048)):
        # GMM1 fuses SwiGLU and INT8 requantization. GMM2 writes BF16.
        io = rows * (k + (512 if name == "GMM1" else 2 * n))
        weight = k * n / 2 + 12 * n
        out[name] = Work(
            2 * rows * k * n,
            io + active * weight,
            io + min(rows, 256 // ep) * weight,
            "INT8",
        )

    # Two low-rank BF16 transforms per TextGatedResidual call.
    hc = 2 * (tokens * (8192 + 2048 + 4) + 2 * 8192 * 256 + 4 * 8192)
    out["HC"] = Work(4 * tokens * 8192 * 256, hc, hc + 4 * tokens * 256, "BF16")

    # Effective delta-rule work. State in these captures is BF16. D verification
    # writes a compact update, followed by three separate commit calls per step.
    state = batch * 32 * 128 * 128 * 2
    acts = tokens * 2 * (2 * 16 + 2 * 32) * 128
    if decode:
        update = batch * 32 * 4 * 257 * 4
        # Q and K projected on the state. Do not charge a full state
        # update per candidate. The Gram and verification epilogue are extra.
        out["GDN"] = Work(
            4 * valid * 32 * 128 * 128,
            acts + state + update,
            acts + q * state + update,
            "BF16",
        )
        # One accepted record and a single final state write. Compare
        # four accepted records in the alternative traffic scenario.
        out["GDN_commit"] = Work(
            10 * 4 * batch * 32 * 128 * 128,
            10 * (2 * state + update // q),
            10 * (2 * state + update),
            "VECTOR_FP32",
        )
    else:
        payload = acts + state * (1 + int(seq > q))
        # Cold inter-kernel traffic using the Prepare, H and O tensor
        # shapes. Exclude small metadata and optional side outputs.
        prepare = 2 * tokens * (8192 + 8192 + 2048 + 4096)
        fwd_h = 2 * tokens * (2048 + 8192 + 4096)
        fwd_o = 2 * tokens * (4096 + 4096 + 4096)
        cold = prepare + fwd_h + fwd_o + 2 * (1 + (q - 1) // 64) * state + 2 * state
        out["GDN"] = Work(6 * valid * 32 * 128 * 128, payload, cold, "BF16")

    # P uses BF16 union GBSA. D uses INT8 Q/K/V. Use only selected pairs
    # for useful attention work. Union expansion is not in the trace metadata.
    lengths = range(seq - q + 1, seq + 1)
    selected = [min(x // 4, 512) * 4 + x % 4 for x in lengths]
    pairs = batch * sum(selected)
    element = 1 if decode else 2
    qo = valid * 16 * 256 * (element + 2)
    kv = 2 * 2 * 256 * element
    out["QSA"] = Work(
        4 * 16 * 256 * pairs,
        qo + batch * max(selected) * kv,
        qo + pairs * kv,
        "INT8" if decode else "BF16",
    )
    candidates = batch * sum(x // 4 for x in lengths)
    # Fused indexer writes top-k indices. Materialized logits are a sensitivity only.
    idx = (valid * 4 + batch * (seq // 4)) * (128 + 2) + valid * (4 * 2 + 512 * 4)
    out["Indexer"] = Work(2 * 4 * 128 * candidates, idx, idx + 4 * candidates, "INT8")
    return out


def estimate_us(work: Work, efficiency: float) -> float:
    """Project only with an efficiency from the matching device and regime."""
    if not isfinite(efficiency) or not 0 < efficiency <= 1:
        raise ValueError("Check workload, dtype and payload before calibrating")
    return work.limits()["roof_us"] / efficiency


PROFILE_ID = "A3_752T_128G_DIE/Qwen4-35B-A3B/PP2-BF16-union8_DP2-EP2-C8-MTP3/v1"


def regime_key(q: int, batch: int, graph_batch: int, decode: bool) -> str:
    """Separate graph padding, active requests, phase and query shape."""
    return f"{'D' if decode else 'P'}/{q}/{batch}/{graph_batch}"


def predict_us(
    profile: Mapping,
    op: str,
    q: int,
    seq: int,
    batch: int = 1,
    *,
    decode: bool = False,
    graph_batch: int | None = None,
) -> float:
    """Apply a matching local A3 profile; never extrapolate outside the anchors.

    Estimate time in microseconds for one main call, or one ten-layer
    commit. Interpolate excess latency over the physical reference only within
    one regime. Profiles contain nested mappings by regime, op and length.
    """
    if profile.get("id") != PROFILE_ID:
        raise ValueError("Incompatible A3 operator profile")
    padded = batch if graph_batch is None else graph_batch
    regime = regime_key(q, batch, padded, decode)
    table = profile["anchors"].get(regime, {}).get(op, {})
    lengths = sorted(map(int, table))
    if not lengths or not lengths[0] <= seq <= lengths[-1]:
        raise ValueError("No matching calibration for this workload")

    def work(length: int) -> Work:
        return a3_qwen_work(q, length, batch, decode=decode, graph_batch=padded)[op]

    if str(seq) in table:
        return estimate_us(work(seq), table[str(seq)])
    lo = max(x for x in lengths if x < seq)
    hi = min(x for x in lengths if x > seq)

    def excess(length: int) -> float:
        w = work(length)
        return estimate_us(w, table[str(length)]) - w.limits()["roof_us"]

    weight = (seq - lo) / (hi - lo)
    return (
        work(seq).limits()["roof_us"] + (1 - weight) * excess(lo) + weight * excess(hi)
    )
