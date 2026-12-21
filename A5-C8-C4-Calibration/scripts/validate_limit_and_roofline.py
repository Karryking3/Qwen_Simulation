"""3-tier A5 comparison (425T measured / x1.30 scaled / 486T native limit), operator roofline audit, and fixed-b verification."""
from __future__ import annotations

import collections
import csv
import json
import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_MSMODELING = os.environ.get("MSMODELING_DIR", str(_HERE.parents[2] / "MindStudio-Modeling_1120"))
for p in (str(_HERE), _MSMODELING):
    if p not in sys.path:
        sys.path.insert(0, p)

# Allow the 486T capture audit to run without loading the model or any
# simulator overrides. The legacy 425T report remains available separately.
if __name__ == "__main__" and sys.argv[1:2] == ["--measured-486t"]:
    from audit_486t import main as measured_486t
    measured_486t(sys.argv[2:])
    raise SystemExit(0)

import short_calib
import compact_calib
import calib_quant
calib_quant.install("c8_prof")
short_calib.install("A5_950DT")

from tensor_cast.core.user_config import UserInputConfig
from tensor_cast.core.model_runner import ModelRunner
from tensor_cast.core.input_generator import RequestInfo, generate_inputs
from tensor_cast.core.quantization.datatypes import QuantizeLinearAction, QuantizeAttentionAction
from tensor_cast.performance_model.a5_qwen_calibration import (
    SCALE_425T_TO_486T,
    SPECS,
    a5_qwen_work,
    scale_measured_to_486t_us,
)

OUT_DIR = Path(os.environ.get("LIMIT_OUT_DIR", str(_HERE.parent / "data")))
QWEN4_MODEL = os.environ.get("QWEN4_MODEL_DIR", "/path/to/Qwen4-35B-A3B-W4A8C8-PLE-MXFP8")
Q38_MODEL = os.environ.get("Q38_MODEL_DIR", "/path/to/Qwen3.8-Flash-Next")

_CACHE = {}


def get_runner(model_path: str, recipe: str, tp: int, dp: int, ep: int, num_dev: int, num_mtp: int):
    key = (model_path, recipe, tp, dp, ep, num_dev, num_mtp)
    if key not in _CACHE:
        calib_quant.install(recipe)
        q_act = QuantizeLinearAction.W4A4_MXFP if recipe == "c4" else QuantizeLinearAction.W4A8_MXFP
        cfg = UserInputConfig(
            device="ATLAS_950_486T_96G",
            model_id=model_path,
            num_queries=1,
            query_len=1,
            context_length=0,
            world_size=num_dev,
            tp_size=tp,
            dp_size=dp,
            ep_size=ep,
            moe_tp_size=1,
            moe_dp_size=1,
            enable_redundant_experts=False,
            quantize_linear_action=q_act,
            quantize_attention_action=QuantizeAttentionAction.FP8,
            num_mtp_tokens=num_mtp,
            do_compile=False,
            language_model_only=True,
        )
        _CACHE[key] = ModelRunner(cfg)
    return _CACHE[key]


def bucket_op(name) -> str:
    s = str(name)
    if "qsa_sparse_attention" in s:
        return "QSA_GBSA"
    if "qsa_indexer" in s:
        return "QSA_IDX"
    if "qsa_qk_norm_rope" in s or "siso_reshape_and_cache" in s:
        return "QSA_PREP"
    if "linear_attn_recurrent" in s:
        return "GDN_REC"
    if "linear_attn_chunk" in s:
        return "GDN_CHUNK"
    if "linear_attn_" in s:
        return "GDN_AUX"
    if "grouped_rmsnorm" in s or "hc_gated_stream_mean" in s or "hyper_connection" in s:
        return "HC"
    if "grouped_matmul" in s:
        return "MOE_GMM"
    if "init_routing" in s or "unpermute" in s or "moe_gating" in s or "dynamic_quantize" in s or "swiglu" in s:
        return "MOE_ROUTE_Q"
    if "qwen4_ple_ddr" in s:
        return "PLE_DDR"
    if "qwen4_" in s:
        return "PLE_OP"
    if "all_to_all" in s or "dispatch_ffn" in s:
        return "COMM_EP"
    if "all_reduce" in s or "all_gather" in s or "reduce_scatter" in s:
        return "COMM_TP"
    if "linear" in s or "addmm" in s or "mm." in s or "matmul" in s:
        return "LINEAR"
    return "OTHER"


def run_limit_point(model_path: str, recipe: str, kv_bytes: float, tp: int, dp: int, ep: int, num_dev: int, q_len: int, seq_len: int, conc: int, is_decode: bool, num_mtp: int, extra_mtp_prefill_layers: int = 0):
    compact_calib.clear()
    # Prefill GenericBlockSparseAttention consumes restored BF16 pages; Decode reads quantized KV directly.
    os.environ["TENSOR_CAST_QSA_KV_BYTES"] = str(kv_bytes if is_decode else 2.0)
    os.environ["TENSOR_CAST_PLE_ELEM_BYTES"] = "1.03125"
    os.environ["TENSOR_CAST_PLE_DDR_GBPS"] = "80.0"
    runner = get_runner(model_path, recipe, tp, dp, ep, num_dev, num_mtp)
    req = RequestInfo(query_len=q_len, seq_len=seq_len, concurrency=conc, is_decode=is_decode)
    buckets = collections.Counter()

    def obs(rt):
        for ev in rt.event_list:
            buckets[bucket_op(ev.op_invoke_info.func)] += rt._event_duration_s(ev) * 1e3

    perf = runner.run_inference(requests=[req], generate_inputs_func=generate_inputs, with_sampler=False, runtime_observer=obs)
    exec_ms = perf.execution_time_s.get("analytic", 0.0) * 1e3
    if not is_decode:
        main_layers = 40 if model_path == QWEN4_MODEL else 48
        qsa_layers = 10 if main_layers == 40 else 12
        eff_qsa_layers = qsa_layers + extra_mtp_prefill_layers
        if extra_mtp_prefill_layers > 0:
            mtp_add = (buckets["QSA_GBSA"] + buckets["QSA_IDX"]) / qsa_layers + (
                buckets["MOE_GMM"] + buckets["MOE_ROUTE_Q"] + buckets["HC"] + buckets["LINEAR"] * 0.35
            ) / main_layers
            exec_ms += mtp_add * extra_mtp_prefill_layers
            buckets["MTP_PREFILL_1L"] = mtp_add * extra_mtp_prefill_layers
        history = max(0, seq_len - q_len)
        if history > 0:
            local_kv_heads = max(1, 2 // tp)
            hbm_eff_bps = 4 * (1024 ** 4) * 0.8
            restore_bytes = eff_qsa_layers * history * (2 * local_kv_heads * 256) * (kv_bytes + 2.0)
            restore_ms = (restore_bytes / hbm_eff_bps + eff_qsa_layers * 2e-6) * 1e3
            exec_ms += restore_ms
            buckets["QSA_PREP"] += restore_ms
        if num_dev > 1:
            # 32-core TP2/DP2/EP4 traces confirmed AllGather/ReduceScatter EP (no quantized Dispatch)
            # and 0% / 0% EP/TP compute overlap. Default to serialized collectives unless explicitly overridden.
            overlap_ratio = float(os.environ.get("TENSOR_CAST_PREFILL_COMM_OVERLAP", "0.0"))
            comm_total = buckets["COMM_EP"] + buckets["COMM_TP"]
            compute_ms = max(0.0, exec_ms - comm_total)
            comm_hidden = min(compute_ms, overlap_ratio * comm_total)
            if comm_total > 0 and comm_hidden > 0:
                keep = (comm_total - comm_hidden) / comm_total
                buckets["COMM_EP"] *= keep
                buckets["COMM_TP"] *= keep
                exec_ms -= comm_hidden
    return exec_ms, buckets


ANCHOR_CASES = [
    ("Q4_P1_c0", QWEN4_MODEL, "c8_prof", 1.03125, 1, 1, 1, 1, 8192, 8192, 1, False, 0, 1, 405.00, "Qwen4 P 8K chunk ctx=0"),
    ("Q4_P1_c8K", QWEN4_MODEL, "c8_prof", 1.03125, 1, 1, 1, 1, 8192, 16384, 1, False, 0, 1, 414.00, "Qwen4 P 8K chunk ctx=8K"),
    ("Q4_P2_avg", QWEN4_MODEL, "c8_prof", 1.03125, 1, 1, 1, 1, 8192, 69632, 1, False, 0, 1, 485.00, "Qwen4 P 8K chunk ctx=60K"),
    ("Q4_D1_b102", QWEN4_MODEL, "c8_prof", 1.03125, 1, 1, 1, 1, 3, 16896, 102, True, 2, 0, 47.90, "Qwen4 D1 b=102 MTP2"),
    ("Q4_D2_b34", QWEN4_MODEL, "c8_prof", 1.03125, 1, 1, 1, 1, 3, 131584, 34, True, 2, 0, 29.70, "Qwen4 D2 b=34 MTP2"),
    ("Q38_P1_c0", Q38_MODEL, "c8", 1.03125, 2, 2, 4, 4, 8192, 8192, 2, False, 0, 1, 403.70, "Qwen3.8 TP2/DP2/EP4 P c0"),
    ("Q38_P2_c115K", Q38_MODEL, "c8", 1.03125, 2, 2, 4, 4, 8192, 122880, 2, False, 0, 1, 475.00, "Qwen3.8 TP2/DP2/EP4 P c115K"),
    ("Q38_D1_b80x2", Q38_MODEL, "c8", 1.03125, 2, 2, 4, 4, 3, 16896, 160, True, 2, 0, 47.40, "Qwen3.8 TP2/DP2/EP4 D1 b=160"),
    ("Q38_D2_b39x2", Q38_MODEL, "c8", 1.03125, 2, 2, 4, 4, 3, 131584, 78, True, 2, 0, 36.03, "Qwen3.8 TP2/DP2/EP4 D2 b=78"),
]


MEASURED_486T_32C_MS = {
    # Direct 32-core 486T no-stack single-step span_ms references from Issue #8.
    "Q4_P1_c0": 264.22,   # p16,2 repeat nostack span_ms=264.22025 (busy=258.62075)
    "Q4_P1_c8K": 287.99,  # mean of p16,1 (282.30625) & p128,0 (293.6805) nostack span_ms (busy=277.472125)
    "Q38_P1_c0": 414.35,  # 32C inferred 0/8192 single-chunk span_ms=414.35 (COMM_EP=70.98 + COMM_TP=35.44, 0%/0% overlap)
}


def build_anchor_comparison():
    rows = []
    for c in ANCHOR_CASES:
        lbl, m, rec, kvb, tp, dp, ep, nd, q, seq, b, dec, mtp, mp, meas_ms, desc = c
        lim_ms, bk = run_limit_point(m, rec, kvb, tp, dp, ep, nd, q, seq, b, dec, mtp, mp)
        scaled_ms = scale_measured_to_486t_us(meas_ms * 1000.0) / 1000.0
        headroom_pct = (scaled_ms / lim_ms - 1.0) * 100.0
        m486 = MEASURED_486T_32C_MS.get(lbl)
        headroom_486 = round((m486 / lim_ms - 1.0) * 100.0, 2) if m486 is not None else "-"
        top = "; ".join(f"{k}:{v:.2f}ms" for k, v in sorted(bk.items(), key=lambda x: -x[1])[:6])
        rows.append({
            "case": lbl,
            "description": desc,
            "model": "Qwen4-35B-A3B" if m == QWEN4_MODEL else "Qwen3.8-Flash-Next",
            "topology": f"TP{tp}/DP{dp}/EP{ep}",
            "phase": "Decode" if dec else "Prefill",
            "q_len": q,
            "seq_len": seq,
            "concurrency": b,
            "measured_425t_28c_ms": round(meas_ms, 2),
            "scaled_486t_1p3x_ms": round(scaled_ms, 2),
            "limit_486t_sim_ms": round(lim_ms, 2),
            "sw_headroom_vs_limit_pct": round(headroom_pct, 2),
            "measured_486t_32c_ms": round(m486, 2) if m486 is not None else "-",
            "headroom_vs_486t_meas_pct": headroom_486,
            "top_buckets_486t_limit": top,
        })
    out = OUT_DIR / "anchor_3tier_comparison.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("=== 3-TIER ANCHOR COMPARISON ===", flush=True)
    for r in rows:
        extra = f" | 32C_meas={r['measured_486t_32c_ms']}ms ({r['headroom_vs_486t_meas_pct']:+.2f}%)" if r["measured_486t_32c_ms"] != "-" else ""
        print(f"  {r['case']:14s} | 425T_meas={r['measured_425t_28c_ms']:6.2f}ms -> x1.30={r['scaled_486t_1p3x_ms']:6.2f}ms | 486T_limit={r['limit_486t_sim_ms']:6.2f}ms (headroom {r['sw_headroom_vs_limit_pct']:+5.1f}%){extra}", flush=True)


def build_operator_roofline_audit():
    prof = json.loads((_HERE / "profiled_op_durations.json").read_text())
    audit_cases = [
        ("Q4", "P/16384", prof["Q4"]["./P/16384"]["ops"], 8192, 16384, 1, 1, 1, False, 40, 10, 30, "FP8"),
        ("Q4", "D/16384", prof["Q4"]["./D/16384"]["ops"], 3, 16896, 102, 1, 1, True, 40, 10, 30, "FP8"),
        ("Q4", "D/131072", prof["Q4"]["./D/131072"]["ops"], 3, 131584, 34, 1, 1, True, 40, 10, 30, "FP8"),
        ("Q38", "P/16384", prof["Q38_P"]["./P/16384"]["ops"], 8192, 16384, 1, 2, 4, False, 48, 12, 36, "FP8"),
        ("Q38", "D/16384", prof["Q38_D"]["./D/16384"]["ops"], 3, 16896, 80, 2, 4, True, 48, 12, 36, "FP8"),
    ]
    rows = []
    s425, s486 = SPECS["A5_425T_28C"], SPECS["A5_486T_32C"]
    for m, sc, ops, q, seq, b, tp, ep, dec, n_lay, n_qsa, n_gdn, sh_prec in audit_cases:
        wmap = a5_qwen_work(m, q, seq, b, tp=tp, ep=ep, decode=dec, kv_bytes=1.03125, exp_w_bytes=0.53125, index_bytes=1.03125, shared_prec=sh_prec)
        gmm_step_us = ops.get("GroupedMatmul", {}).get("per_step_ms", 0.0) * 1000.0
        gdn_step_us = ops.get("ChunkGatedDeltaRuleFwd" if not dec else "RecurrentGatedDeltaRule", {}).get("per_step_ms", 0.0) * 1000.0
        qsa_step_us = ops.get("GenericBlockSparseAttention", {}).get("per_step_ms", 0.0) * 1000.0
        idx_step_us = ops.get("QuantLightningIndexerV2", {}).get("per_step_ms", 0.0) * 1000.0
        lin_step_us = (ops.get("MatMulV3", {}).get("per_step_ms", 0.0) + ops.get("QuantBatchMatmulV3", {}).get("per_step_ms", 0.0)) * 1000.0
        hc_step_us = (ops.get("TextGatedResidual", {}).get("per_step_ms", 0.0) + ops.get("_hc_combine_final_rowpair_kernel", {}).get("per_step_ms", 0.0)) * 1000.0
        eff_gmm_layers = n_lay + 1
        eff_qsa_layers = n_qsa + (2 if dec else 1)
        actual_per_layer = {
            "GMM1+GMM2": gmm_step_us / eff_gmm_layers,
            "DenseLinear": lin_step_us / eff_gmm_layers,
            "GDN": gdn_step_us / n_gdn,
            "QSA": qsa_step_us / eff_qsa_layers,
            "IndexScore": idx_step_us / max(n_qsa, 1),
            "HC": hc_step_us / eff_gmm_layers,
        }
        for op_name in ("GMM1+GMM2", "DenseLinear", "GDN", "QSA", "IndexScore", "HC"):
            if op_name == "GMM1+GMM2":
                w1, w2 = wmap["GMM1"], wmap["GMM2"]
                l425_1 = w1.limits(s425[w1.precision], s425["HBM"])
                l425_2 = w2.limits(s425[w2.precision], s425["HBM"])
                l486_1 = w1.limits(s486[w1.precision], s486["HBM"])
                l486_2 = w2.limits(s486[w2.precision], s486["HBM"])
                roof_425 = l425_1["roof_us"] + l425_2["roof_us"]
                roof_486 = l486_1["roof_us"] + l486_2["roof_us"]
                gflop = (w1.flops + w2.flops) / 1e9
                mb = (w1.payload + w2.payload) / 1e6
                prec = w1.precision
            else:
                w = wmap[op_name]
                pk_k = w.precision if w.precision in s425 else "BF16_GP"
                l425 = w.limits(s425[pk_k], s425["HBM"])
                l486 = w.limits(s486[pk_k], s486["HBM"])
                roof_425, roof_486 = l425["roof_us"], l486["roof_us"]
                gflop, mb, prec = w.flops / 1e9, w.payload / 1e6, w.precision
            act_425 = actual_per_layer[op_name]
            scaled_486 = scale_measured_to_486t_us(act_425)
            rows.append({
                "model": m,
                "workload": sc,
                "op": op_name,
                "precision": prec,
                "gflop_per_layer": round(gflop, 3),
                "payload_mb_per_layer": round(mb, 3),
                "actual_425t_28c_us": round(act_425, 2),
                "roof_425t_us": round(roof_425, 2),
                "achieved_425t_eff_pct": round(100.0 * (roof_425 / act_425) if act_425 > 0 else 0.0, 1),
                "scaled_486t_1p3x_us": round(scaled_486, 2),
                "roof_486t_us": round(roof_486, 2),
            })
    out = OUT_DIR / "operator_roofline_audit.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("=== OPERATOR ROOFLINE AUDIT SAVED:", out, f"({len(rows)} rows) ===", flush=True)


def build_same_concurrency_check():
    checks = [
        ("Q4_C8_D1_b102", QWEN4_MODEL, "c8", 1.03125, 1, 1, 1, 1, 102, 16384, 17408, 2.561, 47.90, 5228.9),
        ("Q4_C8_D2_b34", QWEN4_MODEL, "c8", 1.03125, 1, 1, 1, 1, 34, 131072, 132096, 2.494, 29.70, 2660.0),
        ("Q38_C8_D1_b160_TP2DP2", Q38_MODEL, "c8", 1.03125, 2, 2, 4, 4, 160, 16384, 17408, 2.413, 47.40, None),
        ("Q38_C8_D2_b78_TP2DP2", Q38_MODEL, "c8", 1.03125, 2, 2, 4, 4, 78, 131072, 132096, 2.247, 36.03, None),
        ("Q38_C8_D2_b84_TP2DP2", Q38_MODEL, "c8", 1.03125, 2, 2, 4, 4, 84, 131072, 132096, 2.247, None, None),
    ]
    rows = []
    for lbl, mp, rec, kvb, tp, dp, ep, nd, conc, s0, s1, acc, m425_ms, _ in checks:
        mid_seq = (s0 + s1) // 2
        mid_ms, _ = run_limit_point(mp, rec, kvb, tp, dp, ep, nd, 3, mid_seq, conc, True, 2, 0)
        pts = [s0 + int((s1 - s0) * f) for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
        p_ms = [run_limit_point(mp, rec, kvb, tp, dp, ep, nd, 3, sq, conc, True, 2, 0)[0] for sq in pts]
        avg_5pt_ms = (0.5 * p_ms[0] + p_ms[1] + p_ms[2] + p_ms[3] + 0.5 * p_ms[4]) / 4.0
        avg_5pt_tpot = avg_5pt_ms / acc
        lim_tps_card = conc * 1000.0 / avg_5pt_tpot / nd
        sc_ms = round(m425_ms / SCALE_425T_TO_486T, 2) if m425_ms else "-"
        sc_tps = round((conc * 1000.0 / (m425_ms / SCALE_425T_TO_486T / acc) / nd) if m425_ms else 0.0, 1) if m425_ms else "-"
        rows.append({
            "case": lbl,
            "concurrency_global": conc,
            "num_devices": nd,
            "eff_acc": acc,
            "measured_425t_step_ms": m425_ms if m425_ms else "-",
            "scaled_486t_1p3x_step_ms": sc_ms,
            "scaled_486t_1p3x_tps_card": sc_tps,
            "limit_486t_mid_step_ms": round(mid_ms, 2),
            "limit_486t_5pt_step_ms": round(avg_5pt_ms, 2),
            "mid_vs_5pt_diff_pct": round((mid_ms / avg_5pt_ms - 1.0) * 100.0, 3),
            "limit_486t_tpot_ms": round(avg_5pt_tpot, 2),
            "limit_486t_tps_card": round(lim_tps_card, 1),
        })
    out = OUT_DIR / "same_concurrency_check.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("=== SAME-CONCURRENCY CHECK ===", flush=True)
    for r in rows:
        print(f"  {r['case']:22s} | 425T_ms={str(r['measured_425t_step_ms']):>6s} | 486T_mid={r['limit_486t_mid_step_ms']:5.2f}ms 5pt={r['limit_486t_5pt_step_ms']:5.2f}ms (diff={r['mid_vs_5pt_diff_pct']:+.2f}%) | TPOT={r['limit_486t_tpot_ms']:5.2f}ms | limit_TPS/card={r['limit_486t_tps_card']}", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--roofline-only"]:
        build_operator_roofline_audit()
    else:
        build_anchor_comparison()
        build_operator_roofline_audit()
        build_same_concurrency_check()
