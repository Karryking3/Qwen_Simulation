"""Parallel 486T 32-core Limit-Performance (ATLAS_950_486T_96G) C8 & C4 sweeps."""
from __future__ import annotations

import collections
import concurrent.futures
import csv
import math
import os
import random
import statistics as st
import sys
import time
from pathlib import Path

for _env in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "TORCH_NUM_THREADS"):
    os.environ.setdefault(_env, "1")

_HERE = Path(__file__).resolve().parent
_MSMODELING = os.environ.get("MSMODELING_DIR", str(_HERE.parents[2] / "MindStudio-Modeling_1120"))
for p in (_MSMODELING, str(_HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

OUT_DIR = Path(os.environ.get("LIMIT_OUT_DIR", str(_HERE.parent / "data")))
QWEN4_MODEL = os.environ.get("QWEN4_MODEL_DIR", "/path/to/Qwen4-35B-A3B-W4A8C8-PLE-MXFP8")
Q38_MODEL = os.environ.get("Q38_MODEL_DIR", "/path/to/Qwen3.8-Flash-Next")

_RUNNER_CACHE = {}
_STEP_CACHE = {}
_RUNTIME_READY = False


def _ensure_runtime():
    global _RUNTIME_READY
    if _RUNTIME_READY:
        return
    import calib_quant
    import short_calib
    calib_quant.install("c8")
    short_calib.install("A5_950DT")
    _RUNTIME_READY = True


def get_runner(model_path: str, recipe: str, tp: int, dp: int, ep: int, num_dev: int, num_mtp: int):
    _ensure_runtime()
    import calib_quant
    from tensor_cast.core.model_runner import ModelRunner
    from tensor_cast.core.quantization.datatypes import QuantizeAttentionAction, QuantizeLinearAction
    from tensor_cast.core.user_config import UserInputConfig

    key = (model_path, recipe, tp, dp, ep, num_dev, num_mtp)
    if key not in _RUNNER_CACHE:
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
        _RUNNER_CACHE[key] = ModelRunner(cfg)
    return _RUNNER_CACHE[key]


def bucket_op(name) -> str:
    s = str(name)
    if "qsa_sparse_attention" in s:
        return "QSA_GBSA"
    if "qsa_indexer" in s:
        return "QSA_IDX"
    if "qsa_qk_norm_rope" in s or "siso_reshape_and_cache" in s or "qsa_indexer_" in s:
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


def eval_step(
    model_path: str,
    recipe: str,
    kv_bytes: float,
    tp: int,
    dp: int,
    ep: int,
    num_dev: int,
    q_len: int,
    seq_len: int,
    global_conc: int,
    is_decode: bool,
    num_mtp: int,
    extra_mtp_prefill: bool = True,
    collect_breakdown: bool = False,
):
    _ensure_runtime()
    import compact_calib
    from tensor_cast.core.input_generator import RequestInfo, generate_inputs

    ckey = (model_path, recipe, kv_bytes, tp, dp, ep, num_dev, q_len, seq_len, global_conc, is_decode, num_mtp, extra_mtp_prefill)
    if ckey in _STEP_CACHE and (not collect_breakdown or _STEP_CACHE[ckey][1]):
        return _STEP_CACHE[ckey]
    compact_calib.clear()
    # Prefill GenericBlockSparseAttention consumes restored BF16 pages; Decode reads quantized KV directly.
    os.environ["TENSOR_CAST_QSA_KV_BYTES"] = str(kv_bytes if is_decode else 2.0)
    os.environ["TENSOR_CAST_PLE_ELEM_BYTES"] = "1.03125"
    os.environ["TENSOR_CAST_PLE_DDR_GBPS"] = "80.0"
    runner = get_runner(model_path, recipe, tp, dp, ep, num_dev, num_mtp)
    req = RequestInfo(query_len=q_len, seq_len=seq_len, concurrency=global_conc, is_decode=is_decode)
    buckets = collections.Counter()
    obs = None
    if collect_breakdown or (not is_decode):
        def obs(rt):
            for ev in rt.event_list:
                buckets[bucket_op(ev.op_invoke_info.func)] += rt._event_duration_s(ev) * 1e3
    perf = runner.run_inference(requests=[req], generate_inputs_func=generate_inputs, with_sampler=False, runtime_observer=obs)
    ms = perf.execution_time_s.get("analytic", 0.0) * 1e3
    if not is_decode:
        main_layers = 40 if model_path == QWEN4_MODEL else 48
        qsa_layers = 10 if main_layers == 40 else 12
        eff_qsa_layers = qsa_layers + (1 if extra_mtp_prefill else 0)
        if extra_mtp_prefill:
            mtp_add = (buckets["QSA_GBSA"] + buckets["QSA_IDX"]) / qsa_layers + (
                buckets["MOE_GMM"] + buckets["MOE_ROUTE_Q"] + buckets["HC"] + buckets["LINEAR"] * 0.35
            ) / main_layers
            ms += mtp_add
            buckets["MTP_PREFILL_1L"] = mtp_add
        history = max(0, seq_len - q_len)
        if history > 0:
            local_kv_heads = max(1, 2 // tp)
            hbm_eff_bps = 4 * (1024 ** 4) * 0.8
            restore_bytes = eff_qsa_layers * history * (2 * local_kv_heads * 256) * (kv_bytes + 2.0)
            restore_ms = (restore_bytes / hbm_eff_bps + eff_qsa_layers * 2e-6) * 1e3
            ms += restore_ms
            buckets["QSA_PREP"] += restore_ms
        if num_dev > 1:
            # 32-core TP2/DP2/EP4 traces confirmed AllGather/ReduceScatter EP (no quantized Dispatch)
            # and 0% / 0% EP/TP compute overlap. Default to serialized collectives unless explicitly overridden.
            overlap_ratio = float(os.environ.get("TENSOR_CAST_PREFILL_COMM_OVERLAP", "0.0"))
            comm_total = buckets["COMM_EP"] + buckets["COMM_TP"]
            compute_ms = max(0.0, ms - comm_total)
            comm_hidden = min(compute_ms, overlap_ratio * comm_total)
            if comm_total > 0 and comm_hidden > 0:
                keep = (comm_total - comm_hidden) / comm_total
                buckets["COMM_EP"] *= keep
                buckets["COMM_TP"] *= keep
                ms -= comm_hidden
    res = (ms, buckets, runner.model_weight_size_gb)
    _STEP_CACHE[ckey] = res
    return res


def estimate_host_prefix_load_ms(model_path: str, kv_bytes: float, tp: int, aligned_prefix: int) -> float:
    """Optional standalone Host/Connector prefix KV+GDN load estimate (112 GB/s * 0.8 = 89.6 GB/s)."""
    if aligned_prefix <= 0:
        return 0.0
    eff_qsa_layers = 11 if model_path == QWEN4_MODEL else 13
    gdn_layers = 30 if model_path == QWEN4_MODEL else 36
    local_kv_heads = max(1, 2 // tp)
    local_val_heads = 32 // tp
    host_bw_bps = 112e9 * 0.8
    prefix_qsa_bytes = eff_qsa_layers * aligned_prefix * (2 * local_kv_heads * 256 * kv_bytes + 128 * 1.03125)
    prefix_gdn_bytes = gdn_layers * local_val_heads * 128 * 128 * 2.0
    return ((prefix_qsa_bytes + prefix_gdn_bytes) / host_bw_bps + (eff_qsa_layers + gdn_layers) * 5e-6) * 1e3


def eval_prefill_ttft(
    model_path: str,
    recipe: str,
    kv_bytes: float,
    tp: int,
    dp: int,
    ep: int,
    num_dev: int,
    new_tokens: int,
    prefix_len: int,
    chunk_size: int = 8192,
    include_host_prefix_load: bool | None = None,
):
    chunks = []
    total_bk = collections.Counter()
    total_ms = 0.0
    w_gb = 0.0
    if include_host_prefix_load is None:
        include_host_prefix_load = os.environ.get("TENSOR_CAST_INCLUDE_HOST_PREFIX_LOAD", "0") == "1"
    if prefix_len > 0:
        # Align cached prefix to 1536-token hybrid block boundary (confirmed 100% by 32-core P3 capture).
        # 32-core P3 steady-state window measured 0 external KV transfers (local HBM hit), so keep Host/Connector
        # PREFIX_KV_LOAD out of pure device_limit by default unless explicitly opted in.
        total_seq = prefix_len + new_tokens
        aligned_prefix = (prefix_len // 1536) * 1536
        phys_new_tokens = total_seq - aligned_prefix
        if include_host_prefix_load:
            prefix_load_ms = estimate_host_prefix_load_ms(model_path, kv_bytes, tp, aligned_prefix)
            total_ms += prefix_load_ms
            total_bk["PREFIX_KV_LOAD"] += prefix_load_ms
        pos = aligned_prefix
        rem = phys_new_tokens
    else:
        pos = 0
        rem = new_tokens
    while rem > 0:
        q = min(chunk_size, rem)
        seq = pos + q
        ms, bk, w_gb = eval_step(model_path, recipe, kv_bytes, tp, dp, ep, num_dev, q, seq, dp, False, 0, True, True)
        total_ms += ms
        for k, v in bk.items():
            total_bk[k] += v
        chunks.append((q, seq, round(ms, 2)))
        pos += q
        rem -= q
    return total_ms, total_bk, chunks, w_gb


def replay_prefill_queue(ttft_ms: float, sla_ms: float, num_requests: int = 1024):
    """Simulate uniform and Poisson sustainable QPS under mean_ttft <= sla_ms (recording p99)."""
    dt_s = ttft_ms / 1000.0
    closed_qps = 1.0 / dt_s

    def max_qps(seed: int | None = None):
        lo, hi = 0.05 * closed_qps, 0.998 * closed_qps
        best = (0.0, ttft_ms, ttft_ms)
        for _ in range(20):
            mid = 0.5 * (lo + hi)
            rng = random.Random(seed) if seed is not None else None
            t = 0.0
            next_free = 0.0
            tts = []
            for i in range(num_requests):
                ia = rng.expovariate(mid) if rng is not None else 1.0 / mid
                t += ia
                start = max(t, next_free)
                fin = start + dt_s
                next_free = fin
                if 64 <= i < num_requests - 64:
                    tts.append((fin - t) * 1000.0)
            mean_tt = st.mean(tts)
            tts_sorted = sorted(tts)
            p99 = tts_sorted[int(0.99 * (len(tts_sorted) - 1))]
            if mean_tt <= sla_ms:
                best = (mid, mean_tt, p99)
                lo = mid
            else:
                hi = mid
        return best

    u_qps, u_mean, u_p99 = max_qps(None)
    p_vals = [max_qps(s) for s in (17, 29, 43)]
    return {
        "closed_qps": closed_qps,
        "uniform_max_qps": u_qps,
        "uniform_mean_ms": u_mean,
        "poisson_max_qps": st.median(x[0] for x in p_vals),
        "poisson_mean_ms": st.median(x[1] for x in p_vals),
        "poisson_p99_ms": st.median(x[2] for x in p_vals),
    }


def best_joint_ratio(rp: float, rd: float, lin: int, lout: int, max_total: int = 36):
    best = None
    for total in range(2, max_total + 1):
        for x in range(1, total):
            y = total - x
            sys_rps = min(x * rp, y * rd)
            out_tps_card = sys_rps * lout / (x + y)
            in_tps_card = sys_rps * lin / (x + y)
            cand = (out_tps_card, x, y, in_tps_card, "P" if x * rp < y * rd else "D")
            if best is None or cand[0] > best[0] + 1e-9:
                best = cand
    return best


def run_q4_shard(task: tuple):
    _, var_name, recipe, kv_b = task
    t_start = time.time()
    from cache_slab import compute_qwen4_slab_pool
    from tensor_cast.performance_model.a5_qwen_calibration import SCALE_425T_TO_486T

    summary_rows = []
    decode_rows = []
    op_rows = []
    logs = []

    q4_prefill_425t_tps = {"P1": 8192 / 0.4095, "P2": 8192 / 0.485}
    q4_prefill_specs = [
        ("P1", 16384, 16384, 0, 2000.0),
        ("P2", 131072, 131072, 0, 15000.0),
        ("P3", 13107, 131072, 117965, 7000.0),
    ]
    for sc_name, new_tok, equiv_tok, pfx, sla_ms in q4_prefill_specs:
        ttft_ms, bk, chunks, w_gb = eval_prefill_ttft(QWEN4_MODEL, recipe, kv_b, 1, 1, 1, 1, new_tok, pfx, 8192)
        qinfo = replay_prefill_queue(ttft_ms, sla_ms)
        new_tps = new_tok / (ttft_ms / 1000.0)
        equiv_tps = equiv_tok / (ttft_ms / 1000.0)
        p_new_tps = new_tok * qinfo["poisson_max_qps"]
        p_equiv_tps = equiv_tok * qinfo["poisson_max_qps"]
        scaled_ref = round(q4_prefill_425t_tps[sc_name] * SCALE_425T_TO_486T, 1) if (sc_name in q4_prefill_425t_tps and var_name.startswith("C8")) else "-"
        if pfx > 0:
            aligned_hit = (pfx // 1536) * 1536
            opt_host_ms = estimate_host_prefix_load_ms(QWEN4_MODEL, kv_b, 1, aligned_hit)
            row_notes = f"chunks={len(chunks)};aligned_hit={aligned_hit};opt_host_kv_load_ms={opt_host_ms:.2f}"
        else:
            row_notes = f"chunks={len(chunks)}"
        summary_rows.append({
            "model": "Qwen4-35B-A3B", "quant": var_name, "scenario": sc_name, "phase": "Prefill",
            "tier": "device_limit", "mode": "chunk8192", "mem_util": "0.90", "concurrency": 1,
            "kv_blocks": "-", "block_size": "-", "weight_gb": round(w_gb, 2),
            "device_latency_ms": round(ttft_ms, 2), "sla_ms": sla_ms, "sla_pass": ttft_ms < sla_ms,
            "eff_acc": 1.0, "tpot_ms": "-", "device_ttft_ms": round(ttft_ms, 2),
            "new_tps_per_card": round(new_tps, 1), "equiv_tps_per_card": round(equiv_tps, 1),
            "tps_total": round(new_tps, 1), "scaled_486t_1p3x_tps_card": scaled_ref,
            "uniform_qps": round(qinfo["uniform_max_qps"], 3), "poisson_qps": round(qinfo["poisson_max_qps"], 3),
            "poisson_new_tps_card": round(p_new_tps, 1), "poisson_equiv_tps_card": round(p_equiv_tps, 1),
            "poisson_p99_ms": round(qinfo["poisson_p99_ms"], 1), "notes": row_notes,
        })
        if var_name in ("C8_std", "C4_std"):
            tot_bk = sum(bk.values())
            for k, v in sorted(bk.items(), key=lambda x: -x[1]):
                op_rows.append({
                    "model": "Qwen4-35B-A3B", "quant": var_name, "scenario": sc_name,
                    "topology": "TP1/DP1/EP1", "concurrency": 1,
                    "bucket": k, "time_ms": round(v, 3), "pct": round(100.0 * v / max(tot_bk, 1e-6), 2),
                    "total_ms": round(ttft_ms, 2),
                })
        logs.append(f"  [Q4 {var_name:7s} {sc_name}] TTFT={ttft_ms:7.2f}ms | newTPS={new_tps:8.1f} equivTPS={equiv_tps:9.1f} | Poisson_new={p_new_tps:8.1f} ({qinfo['poisson_max_qps']:.3f} rps)")

    if os.environ.get("LIMIT_PREFILL_ONLY") == "1":
        print("\n".join(logs) + f"\n  [DONE Q4 {var_name} prefill-only in {time.time() - t_start:.1f}s]", flush=True)
        return summary_rows, decode_rows, op_rows

    kv_fmt = "c4" if recipe == "c4" else "c8"
    b_dense = sorted(set(
        [1, 32, 34, 35, 56, 61, 102, 112, 128, 141, 153, 184, 200]
        + list(range(4, 257, 4))
        + list(range(264, 385, 8))
    ))
    pools = {u: compute_qwen4_slab_pool(model="qwen4", kv_format=kv_fmt, tp=1, num_mtp_tokens=2, gpu_mem_util=u) for u in (0.90, 0.95)}
    for sc_name, seq_len in [("D1", 16896), ("D2", 131584)]:
        max_90 = pools[0.90]["max_conc_16k" if sc_name == "D1" else "max_conc_128k"]
        max_95 = pools[0.95]["max_conc_16k" if sc_name == "D1" else "max_conc_128k"]
        b_grid = sorted(set(b_dense + [max_90, max_95]))
        mtp_modes = [
            ("MTP2_real", 2, 2.561 if (kv_fmt == "c8" and sc_name == "D1") else (2.494 if kv_fmt == "c8" else 2.395)),
            ("MTP0", 0, 1.0),
            ("MTP3_ref", 3, 2.8),
        ]
        if kv_fmt == "c4":
            mtp_modes.append(("MTP2_aligned250", 2, 2.50))

        for mode_name, n_mtp, acc in mtp_modes:
            q_len = 1 + n_mtp
            evals = {}
            w_gb = 0.0
            for b in b_grid:
                want_bk = (var_name in ("C8_std", "C4_std") and mode_name == "MTP2_real" and b in (34, 56, 61, 102, 128, max_90, max_95))
                step_ms, bk, w_gb = eval_step(QWEN4_MODEL, recipe, kv_b, 1, 1, 1, 1, q_len, seq_len, b, True, n_mtp, False, want_bk)
                tpot_ms = step_ms / acc
                tps = b * 1000.0 / tpot_ms
                evals[b] = (step_ms, tpot_ms, tps, bk)
                if tpot_ms > 21.5 and b >= max_95:
                    break

            for util in (0.90, 0.95):
                pool = pools[util]
                max_b_pool = pool["max_conc_16k" if sc_name == "D1" else "max_conc_128k"]
                best_cap128 = best_kv = best_comp20 = None
                for b, (step_ms, tpot_ms, tps, bk) in evals.items():
                    sla_ok = tpot_ms < 20.0
                    if util == 0.95:
                        decode_rows.append({
                            "model": "Qwen4-35B-A3B", "quant": var_name, "scenario": sc_name,
                            "mem_util": util, "mode": mode_name, "acc": acc, "b": b,
                            "step_ms": round(step_ms, 3), "tpot_ms": round(tpot_ms, 3),
                            "tps": round(tps, 1), "sla_pass": sla_ok,
                            "kv_blocks": pool["num_blocks"], "block_size": pool["block_size"],
                            "within_kv_limit": b <= max_b_pool,
                        })
                    if sla_ok:
                        cand = dict(b=b, step_ms=step_ms, tpot_ms=tpot_ms, tps_per_card=tps, bk=bk)
                        if b <= min(128, max_b_pool) and (best_cap128 is None or tps > best_cap128["tps_per_card"]):
                            best_cap128 = cand
                        if b <= max_b_pool and (best_kv is None or tps > best_kv["tps_per_card"]):
                            best_kv = cand
                        if best_comp20 is None or tps > best_comp20["tps_per_card"]:
                            best_comp20 = cand
                for tier_tag, pick in [("cap128", best_cap128), ("kv_limit", best_kv), ("compute_20ms_limit", best_comp20)]:
                    if pick is None:
                        continue
                    sc_486_tps = "-"
                    if var_name.startswith("C8") and mode_name == "MTP2_real" and tier_tag == "kv_limit":
                        m_tps = 5453.4 if sc_name == "D1" else 2855.1
                        sc_486_tps = round(m_tps * SCALE_425T_TO_486T, 1)
                    summary_rows.append({
                        "model": "Qwen4-35B-A3B", "quant": var_name, "scenario": sc_name, "phase": "Decode",
                        "tier": tier_tag, "mode": mode_name,
                        "mem_util": f"{util:.2f}" if tier_tag != "compute_20ms_limit" else "unconstrained",
                        "concurrency": pick["b"], "kv_blocks": pool["num_blocks"], "block_size": pool["block_size"],
                        "weight_gb": round(w_gb, 2), "device_latency_ms": round(pick["step_ms"], 2),
                        "sla_ms": 20.0, "sla_pass": True, "eff_acc": acc, "tpot_ms": round(pick["tpot_ms"], 2),
                        "device_ttft_ms": "-", "new_tps_per_card": round(pick["tps_per_card"], 1),
                        "equiv_tps_per_card": round(pick["tps_per_card"], 1),
                        "tps_total": round(pick["tps_per_card"], 1), "scaled_486t_1p3x_tps_card": sc_486_tps,
                        "uniform_qps": "-", "poisson_qps": "-", "poisson_new_tps_card": "-",
                        "poisson_equiv_tps_card": "-", "poisson_p99_ms": "-", "notes": f"b_max_kv={max_b_pool}",
                    })
                if var_name in ("C8_std", "C4_std") and util == 0.95 and mode_name == "MTP2_real":
                    pick_bk = best_kv if sc_name == "D2" else (best_cap128 or best_kv)
                    if pick_bk and pick_bk["bk"]:
                        tot_bk = sum(pick_bk["bk"].values())
                        for k, v in sorted(pick_bk["bk"].items(), key=lambda x: -x[1]):
                            op_rows.append({
                                "model": "Qwen4-35B-A3B", "quant": var_name, "scenario": sc_name,
                                "topology": f"TP1/DP1/EP1 (b={pick_bk['b']})", "concurrency": pick_bk["b"],
                                "bucket": k, "time_ms": round(v, 3), "pct": round(100.0 * v / max(tot_bk, 1e-6), 2),
                                "total_ms": round(pick_bk["step_ms"], 2),
                            })
                if util == 0.90 or sc_name == "D2":
                    logs.append(
                        f"  [Q4 {var_name:7s} {sc_name} u={util:.2f} {mode_name:15s}] "
                        f"kv_b={best_kv['b'] if best_kv else 0} ({best_kv['tps_per_card'] if best_kv else 0:.1f} tps, TPOT={best_kv['tpot_ms'] if best_kv else 0:.2f}ms) | "
                        f"comp20_b={best_comp20['b'] if best_comp20 else 0} ({best_comp20['tps_per_card'] if best_comp20 else 0:.1f} tps, TPOT={best_comp20['tpot_ms'] if best_comp20 else 0:.2f}ms)"
                    )

    print("\n".join(logs) + f"\n  [DONE Q4 {var_name} in {time.time() - t_start:.1f}s]", flush=True)
    return summary_rows, decode_rows, op_rows


def run_q38_shard(task: tuple):
    _, var_name, recipe, kv_b, topo_name, tp, dp, ep = task
    t_start = time.time()
    from cache_slab import compute_qwen4_slab_pool
    from tensor_cast.performance_model.a5_qwen_calibration import SCALE_425T_TO_486T

    kv_fmt = "c4" if recipe == "c4" else "c8"
    q38_rows = []
    op_rows = []
    logs = []

    for sc_name, new_tok, equiv_tok, pfx, sla_ms in [
        ("P1", 16384, 16384, 0, 2000.0),
        ("P2", 131072, 131072, 0, 15000.0),
        ("P3", 13107, 131072, 117965, 7000.0),
    ]:
        ttft_ms, bk, chunks, w_gb = eval_prefill_ttft(Q38_MODEL, recipe, kv_b, tp, dp, ep, 4, new_tok, pfx, 8192)
        sla_ok = ttft_ms < sla_ms
        tot_new_tps = dp * new_tok / (ttft_ms / 1000.0)
        card_new_tps = tot_new_tps / 4.0
        card_equiv_tps = (dp * equiv_tok / (ttft_ms / 1000.0)) / 4.0
        pool = compute_qwen4_slab_pool(model="qwen3.8", kv_format=kv_fmt, tp=tp, num_mtp_tokens=2, gpu_mem_util=0.90)
        scaled_ref = "-"
        if topo_name == "TP2/DP2/EP4" and var_name == "C8_std" and sc_name in ("P1", "P2"):
            m_tps = (8192 * 2 / 0.4037 / 4.0) if sc_name == "P1" else (8192 * 2 / 0.475 / 4.0)
            scaled_ref = round(m_tps * SCALE_425T_TO_486T, 1)
        q38_rows.append({
            "model": "Qwen3.8-Flash-Next", "quant": var_name, "scenario": sc_name, "phase": "Prefill",
            "tier": "device_limit", "topology": topo_name, "tp": tp, "dp": dp, "ep": ep,
            "mem_util": "0.90", "mode": "chunk8192", "eff_acc": 1.0,
            "b_per_dp": 1, "b_global": dp, "kv_blocks_per_dp": pool["num_blocks"], "block_size": pool["block_size"],
            "weight_gb": round(w_gb, 2), "device_latency_ms": round(ttft_ms, 2),
            "tpot_ms": "-", "device_ttft_ms": round(ttft_ms, 2), "sla_pass": sla_ok,
            "new_tps_per_card": round(card_new_tps, 1), "equiv_tps_per_card": round(card_equiv_tps, 1),
            "tps_total": round(tot_new_tps, 1), "scaled_486t_1p3x_tps_card": scaled_ref,
            "kv_max_b_global": dp * pool["max_conc_128k"],
        })
        if topo_name in ("TP1/DP4/EP4", "TP2/DP2/EP4"):
            tot_bk = sum(bk.values())
            for k, v in sorted(bk.items(), key=lambda x: -x[1]):
                op_rows.append({
                    "model": "Qwen3.8-Flash-Next", "quant": var_name, "scenario": sc_name,
                    "topology": topo_name, "concurrency": dp,
                    "bucket": k, "time_ms": round(v, 3), "pct": round(100.0 * v / max(tot_bk, 1e-6), 2),
                    "total_ms": round(ttft_ms, 2),
                })
        logs.append(f"  [Q38 {var_name:6s} {topo_name:11s} {sc_name}] TTFT={ttft_ms:8.2f}ms ({sla_ok}) | new/card={card_new_tps:7.1f} equiv/card={card_equiv_tps:8.1f}")

    if os.environ.get("LIMIT_PREFILL_ONLY") == "1":
        print("\n".join(logs) + f"\n  [DONE Q38 {var_name} {topo_name} prefill-only in {time.time() - t_start:.1f}s]", flush=True)
        return q38_rows, op_rows

    b_dp_dense = sorted(set(
        [1, 21, 23, 39, 41, 42, 45, 46, 50, 78, 80, 81, 90, 98, 116, 154, 211]
        + list(range(4, 161, 4))
        + list(range(168, 321, 8))
    ))
    pools_q38 = {u: compute_qwen4_slab_pool(model="qwen3.8", kv_format=kv_fmt, tp=tp, num_mtp_tokens=2, gpu_mem_util=u) for u in (0.90, 0.95)}
    for sc_name, seq_len in [("D1", 16896), ("D2", 131584)]:
        max_90 = pools_q38[0.90]["max_conc_16k" if sc_name == "D1" else "max_conc_128k"]
        max_95 = pools_q38[0.95]["max_conc_16k" if sc_name == "D1" else "max_conc_128k"]
        b_dp_grid = sorted(set(b_dp_dense + [max_90, max_95]))
        modes = [
            ("MTP2_real", 2, 2.413 if sc_name == "D1" else 2.247),
            ("MTP0", 0, 1.0),
            ("MTP3_ref", 3, 3.1),
        ]
        for mode_name, n_mtp, acc in modes:
            q_len = 1 + n_mtp
            evals = {}
            w_gb = 0.0
            for b_dp in b_dp_grid:
                b_glob = b_dp * dp
                want_bk = (topo_name in ("TP1/DP4/EP4", "TP2/DP2/EP4") and mode_name == "MTP2_real" and b_dp in (21, 39, 41, 42, 64, 80, max_90, max_95))
                step_ms, bk, w_gb = eval_step(Q38_MODEL, recipe, kv_b, tp, dp, ep, 4, q_len, seq_len, b_glob, True, n_mtp, False, want_bk)
                tpot_ms = step_ms / acc
                tot_tps = b_glob * 1000.0 / tpot_ms
                card_tps = tot_tps / 4.0
                evals[b_dp] = (b_glob, step_ms, tpot_ms, tot_tps, card_tps, bk)
                if tpot_ms > 21.5 and b_dp >= max_95:
                    break

            for util in (0.90, 0.95):
                pool = pools_q38[util]
                max_b_dp = pool["max_conc_16k" if sc_name == "D1" else "max_conc_128k"]
                best_kv = best_comp20 = None
                for b_dp, (b_glob, step_ms, tpot_ms, tot_tps, card_tps, bk) in evals.items():
                    if tpot_ms < 20.0:
                        cand = dict(b_dp=b_dp, b_glob=b_glob, step_ms=step_ms, tpot_ms=tpot_ms, tps_total=tot_tps, tps_per_card=card_tps, bk=bk)
                        if b_dp <= max_b_dp and (best_kv is None or card_tps > best_kv["tps_per_card"]):
                            best_kv = cand
                        if best_comp20 is None or card_tps > best_comp20["tps_per_card"]:
                            best_comp20 = cand
                for tier_tag, pick in [("kv_limit", best_kv), ("compute_20ms_limit", best_comp20)]:
                    if pick is None:
                        continue
                    sc_ref = "-"
                    if topo_name == "TP2/DP2/EP4" and var_name == "C8_std" and mode_name == "MTP2_real" and tier_tag == "kv_limit":
                        m_tps = (160 * 1000.0 / (47.40 / 2.413) / 4.0) if sc_name == "D1" else (78 * 1000.0 / (36.03 / 2.247) / 4.0)
                        sc_ref = round(m_tps * SCALE_425T_TO_486T, 1)
                    q38_rows.append({
                        "model": "Qwen3.8-Flash-Next", "quant": var_name, "scenario": sc_name, "phase": "Decode",
                        "tier": tier_tag, "topology": topo_name, "tp": tp, "dp": dp, "ep": ep,
                        "mem_util": f"{util:.2f}" if tier_tag == "kv_limit" else "unconstrained", "mode": mode_name,
                        "eff_acc": acc, "b_per_dp": pick["b_dp"], "b_global": pick["b_glob"],
                        "kv_blocks_per_dp": pool["num_blocks"], "block_size": pool["block_size"],
                        "weight_gb": round(w_gb, 2), "device_latency_ms": round(pick["step_ms"], 2),
                        "tpot_ms": round(pick["tpot_ms"], 2), "device_ttft_ms": "-", "sla_pass": True,
                        "new_tps_per_card": round(pick["tps_per_card"], 1), "equiv_tps_per_card": round(pick["tps_per_card"], 1),
                        "tps_total": round(pick["tps_total"], 1), "scaled_486t_1p3x_tps_card": sc_ref,
                        "kv_max_b_global": dp * max_b_dp,
                    })
                if util == 0.90 and topo_name in ("TP1/DP4/EP4", "TP2/DP2/EP4") and mode_name == "MTP2_real" and best_kv and best_kv["bk"]:
                    tot_bk = sum(best_kv["bk"].values())
                    for k, v in sorted(best_kv["bk"].items(), key=lambda x: -x[1]):
                        op_rows.append({
                            "model": "Qwen3.8-Flash-Next", "quant": var_name, "scenario": sc_name,
                            "topology": f"{topo_name} (b={best_kv['b_glob']})", "concurrency": best_kv["b_glob"],
                            "bucket": k, "time_ms": round(v, 3), "pct": round(100.0 * v / max(tot_bk, 1e-6), 2),
                            "total_ms": round(best_kv["step_ms"], 2),
                        })
                if (util == 0.90 or sc_name == "D2") and mode_name in ("MTP2_real", "MTP3_ref"):
                    logs.append(
                        f"  [Q38 {var_name:6s} {topo_name:11s} {sc_name} u={util:.2f} {mode_name:9s}] "
                        f"kv: b={best_kv['b_glob'] if best_kv else 0} ({best_kv['tps_per_card'] if best_kv else 0:.1f}/card TPOT={best_kv['tpot_ms'] if best_kv else 0:.2f}ms) | "
                        f"comp20: b={best_comp20['b_glob'] if best_comp20 else 0} ({best_comp20['tps_per_card'] if best_comp20 else 0:.1f}/card)"
                    )

    print("\n".join(logs) + f"\n  [DONE Q38 {var_name} {topo_name} in {time.time() - t_start:.1f}s]", flush=True)
    return q38_rows, op_rows


def _dispatch(task: tuple):
    return run_q4_shard(task) if task[0] == "q4" else run_q38_shard(task)


def check_csvs_clean(paths: list[Path]):
    bad = []
    for p in paths:
        if not p.exists():
            bad.append(f"missing:{p.name}")
            continue
        with p.open() as f:
            rows = list(csv.DictReader(f))
        if not rows:
            bad.append(f"empty:{p.name}")
        for idx, r in enumerate(rows):
            for k, v in r.items():
                if v is None:
                    continue
                sv = str(v).strip().lower()
                if sv in ("nan", "inf", "-inf", "infinity"):
                    bad.append(f"{p.name}#row{idx}[{k}]={v}")
    assert not bad, f"CSV validation failed: {bad}"
    print(f"=== CSV VALIDATION PASSED ({len(paths)} files, 0 nan/inf) ===", flush=True)


def main():
    t0 = time.time()
    prefill_only = "--prefill-only" in sys.argv[1:]
    if prefill_only:
        os.environ["LIMIT_PREFILL_ONLY"] = "1"
    tasks = [
        ("q4", "C8_std", "c8", 1.03125),
        ("q4", "C8_prof", "c8_prof", 1.03125),
        ("q4", "C4_std", "c4", 0.53125),
        ("q38", "C8_std", "c8", 1.03125, "TP1/DP4/EP4", 1, 4, 4),
        ("q38", "C8_std", "c8", 1.03125, "TP2/DP2/EP4", 2, 2, 4),
        ("q38", "C8_std", "c8", 1.03125, "TP4/DP1/EP4", 4, 1, 4),
        ("q38", "C4_std", "c4", 0.53125, "TP1/DP4/EP4", 1, 4, 4),
        ("q38", "C4_std", "c4", 0.53125, "TP2/DP2/EP4", 2, 2, 4),
        ("q38", "C4_std", "c4", 0.53125, "TP4/DP1/EP4", 4, 1, 4),
    ]
    mode_tag = "PREFILL-ONLY" if prefill_only else "FULL"
    print(f"=== Launching 9-worker parallel 486T 32C Limit Sweeps [{mode_tag}] ({len(tasks)} shards) ===", flush=True)

    q4_summary_rows, q4_decode_rows = [], []
    q38_rows = []
    op_breakdown_rows = []

    with concurrent.futures.ProcessPoolExecutor(max_workers=len(tasks)) as pool:
        results = list(pool.map(_dispatch, tasks))

    for task, res in zip(tasks, results):
        if task[0] == "q4":
            s_rows, d_rows, o_rows = res
            q4_summary_rows.extend(s_rows)
            q4_decode_rows.extend(d_rows)
            op_breakdown_rows.extend(o_rows)
        else:
            r_rows, o_rows = res
            q38_rows.extend(r_rows)
            op_breakdown_rows.extend(o_rows)

    if prefill_only:
        with (OUT_DIR / "qwen4_c8_c4_summary.csv").open() as f:
            existing_q4_d = [r for r in csv.DictReader(f) if r["phase"] == "Decode"]
        with (OUT_DIR / "qwen38_c8_c4_topologies.csv").open() as f:
            existing_q38_d = [r for r in csv.DictReader(f) if r["phase"] == "Decode"]
        with (OUT_DIR / "operator_breakdowns.csv").open() as f:
            existing_bk_d = [r for r in csv.DictReader(f) if r["scenario"].startswith("D")]
        q4_merged = []
        for qvar in ("C8_std", "C8_prof", "C4_std"):
            q4_merged.extend(r for r in q4_summary_rows if r["quant"] == qvar)
            q4_merged.extend(r for r in existing_q4_d if r["quant"] == qvar)
        q4_summary_rows = q4_merged
        q38_merged = []
        for qvar in ("C8_std", "C4_std"):
            for tname in ("TP1/DP4/EP4", "TP2/DP2/EP4", "TP4/DP1/EP4"):
                q38_merged.extend(r for r in q38_rows if r["quant"] == qvar and r["topology"] == tname)
                q38_merged.extend(r for r in existing_q38_d if r["quant"] == qvar and r["topology"] == tname)
        q38_rows = q38_merged
        op_breakdown_rows.extend(existing_bk_d)

    q38_best_rows = []
    grouped = collections.defaultdict(list)
    for r in q38_rows:
        if str(r["sla_pass"]).lower() == "true":
            grouped[(r["quant"], r["scenario"], r["tier"], r["mem_util"], r["mode"])].append(r)
    for _, lst in sorted(grouped.items()):
        q38_best_rows.append(max(lst, key=lambda x: float(x["new_tps_per_card"])))

    joint_rows = []
    seen_joint = set()

    def _kv_max_q4(row: dict) -> int:
        note = str(row.get("notes", ""))
        if "b_max_kv=" in note:
            return int(note.split("b_max_kv=", 1)[1])
        return int(row["concurrency"])

    def add_joint(
        model,
        quant,
        wl,
        prefix_hit_rate,
        new_in_len,
        full_in_len,
        mu,
        tier,
        topo_mode,
        p_topo,
        d_topo,
        d_mode,
        tp_peak_new,
        tp_peak_equiv,
        td,
        lout,
        p_ttft,
        d_tpot,
        d_b_dp,
        d_conc,
        d_kv_max,
    ):
        jkey = (model, quant, wl, prefix_hit_rate, mu, tier, p_topo, d_topo, d_mode)
        if jkey in seen_joint:
            return
        seen_joint.add(jkey)
        rp = tp_peak_new / new_in_len
        rp_equiv = tp_peak_equiv / full_in_len
        assert abs(rp - rp_equiv) <= max(1e-3, 1e-4 * rp), f"P rps mismatch: {rp} vs {rp_equiv}"
        rd = td / lout
        cont_qps = 1.0 / (new_in_len / tp_peak_new + lout / td)
        cont_out = lout * cont_qps
        cont_pd = rd / rp
        rps_11 = min(rp, rd)
        out_11 = rps_11 * lout / 2.0
        in_new_11 = rps_11 * new_in_len / 2.0
        in_equiv_11 = rps_11 * full_in_len / 2.0
        max_u = 12 if full_in_len <= 32768 else 36
        opt_out, opt_x, opt_y, opt_in, bneck = best_joint_ratio(rp, rd, new_in_len, lout, max_u)
        assert round(cont_out, 1) >= round(opt_out, 1) - 0.1 and round(opt_out, 1) >= round(out_11, 1) - 0.1, (
            f"Ordering violated: cont={cont_out:.2f}, opt={opt_out:.2f}, p1d1={out_11:.2f}"
        )
        joint_rows.append({
            "model": model,
            "quant": quant,
            "workload": wl,
            "prefix_hit_rate": prefix_hit_rate,
            "new_in_len": new_in_len,
            "full_in_len": full_in_len,
            "mem_util": mu,
            "decode_tier": tier,
            "topo_mode": topo_mode,
            "p_topology": p_topo,
            "d_topology": d_topo,
            "d_mode": d_mode,
            "p_device_ttft_ms": round(p_ttft, 2),
            "p_in_tps_card": round(tp_peak_new, 1),
            "p_in_equiv_tps_card": round(tp_peak_equiv, 1),
            "d_b_per_dp": d_b_dp,
            "d_conc_global": d_conc,
            "d_kv_max_b_global": d_kv_max,
            "d_tpot_ms": round(d_tpot, 2),
            "d_out_tps_card": round(td, 1),
            "ideal_p_per_1d": round(cont_pd, 2),
            "cont_max_qps_card": round(cont_qps, 4),
            "cont_max_out_tps_card": round(cont_out, 1),
            "p1d1_in_new_tps_card": round(in_new_11, 1),
            "p1d1_in_equiv_tps_card": round(in_equiv_11, 1),
            "p1d1_out_tps_card": round(out_11, 1),
            "opt_ratio_p_d": f"{opt_x}P:{opt_y}D",
            "opt_bottleneck": bneck,
            "opt_out_tps_card": round(opt_out, 1),
            "opt_total_tps_card": round(opt_out + opt_in, 1),
        })

    joint_workloads = [
        ("P1", "D1", "16K+1K", 0.0, 16384, 16384, 1024),
        ("P2", "D2", "128K+1K", 0.0, 131072, 131072, 1024),
        ("P3", "D2", "128K+1K(hit90%)", 0.90, 13107, 131072, 1024),
    ]

    for quant in ("C8_std", "C4_std"):
        p_map = {r["scenario"]: r for r in q4_summary_rows if r["quant"] == quant and r["phase"] == "Prefill"}
        for sp, sd, wl, hit, n_lin, f_lin, lout in joint_workloads:
            pr = p_map[sp]
            for dr in q4_summary_rows:
                if dr["quant"] == quant and dr["scenario"] == sd and dr["phase"] == "Decode" and dr["mode"] in ("MTP2_real", "MTP2_aligned250"):
                    c = int(dr["concurrency"])
                    add_joint(
                        "Qwen4-35B-A3B", quant, wl, hit, n_lin, f_lin, dr["mem_util"], dr["tier"],
                        "homogeneous", "TP1/DP1/EP1", "TP1/DP1/EP1", dr["mode"],
                        float(pr["new_tps_per_card"]), float(pr["equiv_tps_per_card"]), float(dr["new_tps_per_card"]), lout,
                        float(pr["device_ttft_ms"]), float(dr["tpot_ms"]), c, c, _kv_max_q4(dr),
                    )
        q38_pairs = [
            ("homogeneous", "TP1/DP4/EP4", "TP1/DP4/EP4"),
            ("homogeneous", "TP2/DP2/EP4", "TP2/DP2/EP4"),
            ("mixed", "TP2/DP2/EP4", "TP1/DP4/EP4"),
        ]
        for tmode, p_topo, d_topo in q38_pairs:
            p_map38 = {r["scenario"]: r for r in q38_rows if r["quant"] == quant and r["phase"] == "Prefill" and r["topology"] == p_topo}
            for sp, sd, wl, hit, n_lin, f_lin, lout in joint_workloads:
                pr = p_map38[sp]
                for dr in q38_rows:
                    if dr["quant"] == quant and dr["scenario"] == sd and dr["phase"] == "Decode" and dr["topology"] == d_topo and dr["mode"] in ("MTP2_real", "MTP3_ref"):
                        add_joint(
                            "Qwen3.8-Flash-Next", quant, wl, hit, n_lin, f_lin, dr["mem_util"], dr["tier"],
                            tmode, p_topo, d_topo, dr["mode"],
                            float(pr["new_tps_per_card"]), float(pr["equiv_tps_per_card"]), float(dr["new_tps_per_card"]), lout,
                            float(pr["device_ttft_ms"]), float(dr["tpot_ms"]),
                            int(dr["b_per_dp"]), int(dr["b_global"]), int(dr["kv_max_b_global"]),
                        )

    def write_csv(path: Path, rows: list[dict]):
        if not rows:
            return
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)

    write_csv(OUT_DIR / "qwen4_c8_c4_summary.csv", q4_summary_rows)
    if not prefill_only:
        write_csv(OUT_DIR / "qwen4_decode_curves.csv", q4_decode_rows)
    write_csv(OUT_DIR / "qwen38_c8_c4_topologies.csv", q38_rows)
    write_csv(OUT_DIR / "qwen38_best_c8_c4.csv", q38_best_rows)
    write_csv(OUT_DIR / "joint_pd_summary.csv", joint_rows)
    write_csv(OUT_DIR / "operator_breakdowns.csv", op_breakdown_rows)

    check_csvs_clean([
        OUT_DIR / "anchor_3tier_comparison.csv",
        OUT_DIR / "operator_roofline_audit.csv",
        OUT_DIR / "same_concurrency_check.csv",
        OUT_DIR / "qwen4_c8_c4_summary.csv",
        OUT_DIR / "qwen4_decode_curves.csv",
        OUT_DIR / "qwen38_c8_c4_topologies.csv",
        OUT_DIR / "qwen38_best_c8_c4.csv",
        OUT_DIR / "joint_pd_summary.csv",
        OUT_DIR / "operator_breakdowns.csv",
    ])
    print(f"=== ALL 486T LIMIT SWEEPS DONE in {time.time() - t0:.1f}s ===", flush=True)


if __name__ == "__main__":
    main()
