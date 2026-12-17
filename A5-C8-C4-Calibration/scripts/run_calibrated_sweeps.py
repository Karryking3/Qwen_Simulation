"""Full calibrated C8 (W4A8C8) and C4 (W4A4C4) simulation sweeps for Qwen4-35B-A3B and Qwen3.8-Flash-Next."""
import collections
import csv
import json
import math
import os
import random
import statistics as st
import sys
import time
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CALIB_ROOT = _HERE.parent
_MSMODELING = os.environ.get('MSMODELING_DIR', '/path/to/msmodeling')
if _MSMODELING not in sys.path:
    sys.path.insert(0, _MSMODELING)
sys.path.insert(0, str(_HERE))

import short_calib
import compact_calib
import calib_quant
from cache_slab import compute_qwen4_slab_pool

calib_quant.install('c8')
short_calib.install('A5_950DT')

from tensor_cast.core.user_config import UserInputConfig
from tensor_cast.core.model_runner import ModelRunner
from tensor_cast.core.input_generator import RequestInfo, generate_inputs
from tensor_cast.core.quantization.datatypes import QuantizeLinearAction, QuantizeAttentionAction

OUT_DIR = Path(os.environ.get('CALIB_OUT_DIR', str(_CALIB_ROOT / 'data')))
QWEN4_MODEL = os.environ.get('QWEN4_MODEL_DIR', str(_CALIB_ROOT / 'configs' / 'Qwen4-35B-A3B'))
Q38_MODEL = os.environ.get('Q38_MODEL_DIR', str(_CALIB_ROOT / 'configs' / 'Qwen3.8-Flash-Next'))

_RUNNER_CACHE = {}

def get_runner(model_path: str, recipe: str, tp: int, dp: int, ep: int, num_dev: int, num_mtp: int):
    key = (model_path, recipe, tp, dp, ep, num_dev, num_mtp)
    if key not in _RUNNER_CACHE:
        calib_quant.install(recipe)
        q_act = QuantizeLinearAction.W4A4_MXFP if recipe == 'c4' else QuantizeLinearAction.W4A8_MXFP
        cfg = UserInputConfig(
            device='ATLAS_950_486T_96G',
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

def bucket_op(name):
    s = str(name)
    if 'qsa_sparse_attention' in s: return 'QSA_GBSA'
    if 'qsa_indexer' in s: return 'QSA_IDX'
    if 'qsa_qk_norm_rope' in s or 'siso_reshape_and_cache' in s: return 'QSA_PREP'
    if 'linear_attn_recurrent' in s: return 'GDN_REC'
    if 'linear_attn_chunk' in s: return 'GDN_CHUNK'
    if 'linear_attn_' in s: return 'GDN_AUX'
    if 'grouped_rmsnorm' in s or 'hc_gated_stream_mean' in s or 'hyper_connection' in s: return 'HC'
    if 'grouped_matmul' in s: return 'MOE_GMM'
    if 'init_routing' in s or 'unpermute' in s or 'moe_gating' in s or 'dynamic_quantize' in s: return 'MOE_ROUTE_Q'
    if 'qwen4_ple_ddr' in s: return 'PLE_DDR'
    if 'qwen4_' in s: return 'PLE_OP'
    if 'all_to_all' in s or 'dispatch_ffn' in s: return 'COMM_EP'
    if 'all_reduce' in s or 'all_gather' in s or 'reduce_scatter' in s: return 'COMM_TP'
    if 'linear' in s or 'addmm' in s or 'mm.' in s or 'matmul' in s: return 'LINEAR'
    return 'OTHER'

_STEP_CACHE = {}

def eval_step(model_path, recipe, kv_bytes, tp, dp, ep, num_dev, q_len, seq_len, global_conc, is_decode, ple_gbps, num_mtp, extra_mtp_prefill=True, collect_breakdown=False):
    ckey = (model_path, recipe, kv_bytes, tp, dp, ep, num_dev, q_len, seq_len, global_conc, is_decode, ple_gbps, num_mtp, extra_mtp_prefill)
    if ckey in _STEP_CACHE and (not collect_breakdown or _STEP_CACHE[ckey][1]):
        return _STEP_CACHE[ckey]
    compact_calib.clear()
    os.environ['TENSOR_CAST_A5_CALIB'] = '1'
    os.environ['TENSOR_CAST_QSA_KV_BYTES'] = str(kv_bytes)
    os.environ['TENSOR_CAST_PLE_DDR_GBPS'] = str(ple_gbps)
    runner = get_runner(model_path, recipe, tp, dp, ep, num_dev, num_mtp)
    req = RequestInfo(query_len=q_len, seq_len=seq_len, concurrency=global_conc, is_decode=is_decode)
    buckets = collections.Counter()
    obs = None
    if collect_breakdown or (not is_decode and extra_mtp_prefill):
        def obs(rt):
            for ev in rt.event_list:
                buckets[bucket_op(ev.op_invoke_info.func)] += rt._event_duration_s(ev) * 1e3
    perf = runner.run_inference(requests=[req], generate_inputs_func=generate_inputs, with_sampler=False, runtime_observer=obs)
    ms = perf.execution_time_s.get('analytic', 0.0) * 1e3
    if not is_decode and extra_mtp_prefill:
        main_layers = 40 if model_path == QWEN4_MODEL else 48
        qsa_layers = 10 if main_layers == 40 else 12
        mtp_add = (buckets['QSA_GBSA'] + buckets['QSA_IDX']) / qsa_layers + (
            buckets['MOE_GMM'] + buckets['MOE_ROUTE_Q'] + buckets['HC'] + buckets['LINEAR'] * 0.35
        ) / main_layers
        ms += mtp_add
        buckets['MTP_PREFILL_1L'] = mtp_add
    res = (ms, buckets, runner.model_weight_size_gb)
    _STEP_CACHE[ckey] = res
    return res

def eval_prefill_ttft(model_path, recipe, kv_bytes, tp, dp, ep, num_dev, ple_gbps, new_tokens, prefix_len, chunk_size=8192):
    """Sum chunked prefill times over [prefix_len, prefix_len + new_tokens) cleanly."""
    chunks = []
    pos = prefix_len
    rem = new_tokens
    total_ms = 0.0
    total_bk = collections.Counter()
    while rem > 0:
        q = min(chunk_size, rem)
        seq = pos + q
        ms, bk, w_gb = eval_step(model_path, recipe, kv_bytes, tp, dp, ep, num_dev, q, seq, dp, False, ple_gbps, 0, True, True)
        total_ms += ms
        for k, v in bk.items():
            total_bk[k] += v
        chunks.append((q, seq, round(ms, 2)))
        pos += q
        rem -= q
    return total_ms, total_bk, chunks, w_gb

def replay_prefill_queue(ttft_ms: float, sla_ms: float, num_requests: int = 1024):
    """Simulate closed / uniform / poisson arrival max sustainable QPS within TTFT SLA (p99 <= sla_ms)."""
    dt_s = ttft_ms / 1000.0
    closed_qps = 1.0 / dt_s
    # Closed (single request at a time, continuous pipelined chunks): throughput = 1/dt
    def max_qps(mode: str, seed: int | None = None):
        lo, hi = 0.05 * closed_qps, 0.995 * closed_qps
        best = (0.0, ttft_ms, ttft_ms)
        for _ in range(18):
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
                if i >= 64 and i < num_requests - 64:
                    tts.append((fin - t) * 1000.0)
            tts_sorted = sorted(tts)
            p50 = tts_sorted[len(tts_sorted) // 2]
            p99 = tts_sorted[int(0.99 * (len(tts_sorted) - 1))]
            if p99 <= sla_ms:
                best = (mid, p50, p99)
                lo = mid
            else:
                hi = mid
        return best
    u_qps, u_p50, u_p99 = max_qps('uniform')
    p_vals = [max_qps('poisson', s) for s in (17, 29, 43)]
    p_qps = st.median(x[0] for x in p_vals)
    p_p99 = st.median(x[2] for x in p_vals)
    return {
        'closed_qps': closed_qps,
        'uniform_max_qps': u_qps, 'uniform_p50_ms': u_p50, 'uniform_p99_ms': u_p99,
        'poisson_max_qps': p_qps, 'poisson_p99_ms': p_p99,
    }

def main():
    t0 = time.time()
    print('=== 1. Running Qwen4-35B-A3B Prefill & Decode (C8 & C4) ===', flush=True)
    q4_variants = [
        ('C8_std', 'c8', 1.03125),        # W4A8C8-20261214 (W4A8 routed + W8A8 shared/attn/gdn_qkvz + MXFP8 KV)
        ('C8_prof', 'c8_prof', 1.03125),  # W4A8C8-PLE-MXFP8 (profiled checkpoint: W8A8 only on attn qkv/idx)
        ('C4_std', 'c4', 0.53125),        # W4A4C4-20261214 (W4A4 routed + W8A8 shared/attn/gdn_qkvz + MXFP4 KV)
    ]
    q4_summary_rows = []
    q4_decode_rows = []
    op_breakdown_rows = []

    q4_prefill_specs = [
        ('P1', 16384, 0, 2000.0, '16K (16384 tok, 0% hit)'),
        ('P2', 131072, 0, 15000.0, '128K (131072 tok, 0% hit)'),
        ('P3', 13107, 117965, 7000.0, '128K 90% hit (13107 new)'),
    ]
    q4_prefill_tps = {}  # (variant, scenario) -> steady_tps

    for var_name, recipe, kv_b in q4_variants:
        for sc_name, new_tok, pfx, sla_ms, desc in q4_prefill_specs:
            ttft_ms, bk, chunks, w_gb = eval_prefill_ttft(QWEN4_MODEL, recipe, kv_b, 1, 1, 1, 1, 9.6, new_tok, pfx, 8192)
            qinfo = replay_prefill_queue(ttft_ms, sla_ms)
            peak_tps = new_tok / (ttft_ms / 1000.0)
            poisson_tps = new_tok * qinfo['poisson_max_qps']
            q4_prefill_tps[(var_name, sc_name)] = (ttft_ms, peak_tps, poisson_tps)
            row = {
                'model': 'Qwen4-35B-A3B', 'quant': var_name, 'scenario': sc_name, 'phase': 'Prefill',
                'topology': 'TP1/DP1/EP1 (1 card)', 'mode': 'chunk8192', 'mem_util': '0.90',
                'concurrency': 1, 'kv_blocks': '-', 'block_size': '-', 'weight_gb': round(w_gb, 2),
                'latency_ms': round(ttft_ms, 2), 'sla_ms': sla_ms, 'sla_pass': ttft_ms <= sla_ms,
                'eff_acc': 1.0, 'tpot_ms': '-', 'ttft_ms': round(ttft_ms, 2),
                'tps_per_card': round(peak_tps, 1), 'tps_total': round(peak_tps, 1),
                'poisson_qps': round(qinfo['poisson_max_qps'], 3), 'poisson_tps_card': round(poisson_tps, 1),
                'uniform_qps': round(qinfo['uniform_max_qps'], 3), 'notes': f'chunks={len(chunks)}',
            }
            q4_summary_rows.append(row)
            if var_name in ('C8_std', 'C4_std'):
                tot_bk = sum(bk.values())
                for k, v in sorted(bk.items(), key=lambda x: -x[1]):
                    op_breakdown_rows.append({
                        'model': 'Qwen4-35B-A3B', 'quant': var_name, 'scenario': sc_name,
                        'topology': 'TP1/DP1/EP1', 'concurrency': 1,
                        'bucket': k, 'time_ms': round(v, 3), 'pct': round(100.0 * v / max(tot_bk, 1e-6), 2),
                        'total_ms': round(ttft_ms, 2),
                    })
            print(f'  [Q4 {var_name:7s} {sc_name}] TTFT={ttft_ms:8.1f}ms | PeakTPS={peak_tps:8.1f} tok/s | Poisson={poisson_tps:8.1f} tok/s ({qinfo["poisson_max_qps"]:.3f} req/s)', flush=True)

        # Decode sweeps for Q4
        kv_fmt = 'c4' if recipe == 'c4' else 'c8'
        for util in (0.90, 0.95):
            pool = compute_qwen4_slab_pool(model='qwen4', kv_format=kv_fmt, tp=1, num_mtp_tokens=2, gpu_mem_util=util)
            b_grid_base = [1, 4, 8, 16, 24, 32, 34, 35, 48, 56, 61, 64, 80, 96, 102, 112, 128, 141, 153, 184, 200]
            for sc_name, seq_len, max_b_pool in [('D1', 16896, pool['max_conc_16k']), ('D2', 131584, pool['max_conc_128k'])]:
                b_grid = sorted(set([b for b in b_grid_base if b <= max_b_pool] + [max_b_pool]))
                mtp_modes = [
                    ('MTP2_real', 2, 2.561 if (kv_fmt == 'c8' and sc_name == 'D1') else (2.494 if kv_fmt == 'c8' else 2.395)),
                    ('MTP0', 0, 1.0),
                    ('MTP3_ref', 3, 2.8),
                ]
                if kv_fmt == 'c4':
                    mtp_modes.append(('MTP2_aligned250', 2, 2.50))

                for mode_name, n_mtp, acc in mtp_modes:
                    q_len = 1 + n_mtp
                    best_cfg = None
                    best_rel = None
                    for b in b_grid:
                        if mode_name != 'MTP2_real' and b not in (1, 16, 32, 34, 35, 48, 56, 61, 64, 96, 102, 128, max_b_pool):
                            continue
                        step_ms, bk, w_gb = eval_step(QWEN4_MODEL, recipe, kv_b, 1, 1, 1, 1, q_len, seq_len, b, True, 9.6, n_mtp, False, (b in (34, 56, 102, 128, max_b_pool) and util == 0.95 and mode_name == 'MTP2_real'))
                        tpot_ms = step_ms / acc
                        tps = b * 1000.0 / tpot_ms
                        sla_ok = tpot_ms < 20.0
                        if util == 0.95 and mode_name in ('MTP2_real', 'MTP2_aligned250', 'MTP0'):
                            q4_decode_rows.append({
                                'model': 'Qwen4-35B-A3B', 'quant': var_name, 'scenario': sc_name,
                                'mem_util': util, 'mode': mode_name, 'acc': acc, 'b': b,
                                'step_ms': round(step_ms, 3), 'tpot_ms': round(tpot_ms, 3),
                                'tps': round(tps, 1), 'sla_pass': sla_ok,
                                'kv_blocks': pool['num_blocks'], 'block_size': pool['block_size'],
                            })
                        if sla_ok:
                            if b <= 128 and (best_cfg is None or tps > best_cfg['tps_per_card']):
                                best_cfg = dict(b=b, step_ms=step_ms, tpot_ms=tpot_ms, tps_per_card=tps)
                            if best_rel is None or tps > best_rel['tps_per_card']:
                                best_rel = dict(b=b, step_ms=step_ms, tpot_ms=tpot_ms, tps_per_card=tps)
                        if var_name in ('C8_std', 'C4_std') and util == 0.95 and mode_name == 'MTP2_real' and ((sc_name == 'D1' and b in (102, 128)) or (sc_name == 'D2' and b in (34, max_b_pool))):
                            if b == (102 if sc_name == 'D1' else (34 if var_name == 'C8_std' else max_b_pool)):
                                tot_bk = sum(bk.values())
                                for k, v in sorted(bk.items(), key=lambda x: -x[1]):
                                    op_breakdown_rows.append({
                                        'model': 'Qwen4-35B-A3B', 'quant': var_name, 'scenario': sc_name,
                                        'topology': 'TP1/DP1/EP1', 'concurrency': b,
                                        'bucket': k, 'time_ms': round(v, 3), 'pct': round(100.0 * v / max(tot_bk, 1e-6), 2),
                                        'total_ms': round(step_ms, 2),
                                    })
                    for cap_tag, pick in [('cap128', best_cfg), ('relaxed_kv', best_rel)]:
                        if pick is None:
                            continue
                        q4_summary_rows.append({
                            'model': 'Qwen4-35B-A3B', 'quant': var_name, 'scenario': sc_name, 'phase': 'Decode',
                            'topology': f'TP1/DP1/EP1 ({cap_tag})', 'mode': mode_name, 'mem_util': f'{util:.2f}',
                            'concurrency': pick['b'], 'kv_blocks': pool['num_blocks'], 'block_size': pool['block_size'],
                            'weight_gb': round(w_gb, 2), 'latency_ms': round(pick['step_ms'], 2), 'sla_ms': 20.0,
                            'sla_pass': True, 'eff_acc': acc, 'tpot_ms': round(pick['tpot_ms'], 2), 'ttft_ms': '-',
                            'tps_per_card': round(pick['tps_per_card'], 1), 'tps_total': round(pick['tps_per_card'], 1),
                            'poisson_qps': '-', 'poisson_tps_card': '-', 'uniform_qps': '-',
                            'notes': f'b_max_kv={max_b_pool}',
                        })
                    if mode_name in ('MTP2_real', 'MTP2_aligned250', 'MTP0'):
                        print(f'  [Q4 {var_name:7s} {sc_name} u={util:.2f} {mode_name:14s}] max_kv_b={max_b_pool} | cap128: b*={best_cfg["b"] if best_cfg else 0} TPOT={best_cfg["tpot_ms"] if best_cfg else 0:.2f}ms TPS={best_cfg["tps_per_card"] if best_cfg else 0:.1f} | relaxed: b*={best_rel["b"] if best_rel else 0} TPOT={best_rel["tpot_ms"] if best_rel else 0:.2f}ms TPS={best_rel["tps_per_card"] if best_rel else 0:.1f}', flush=True)

    print('=== 2. Running Qwen3.8-Flash-Next 4-Card Topologies (C8 & C4) ===', flush=True)
    q38_topos = [
        ('TP1/DP4/EP4', 1, 4, 4, 2.4),
        ('TP2/DP2/EP4', 2, 2, 4, 3.5),
        ('TP4/DP1/EP4', 4, 1, 4, 1.8),
    ]
    q38_variants = [
        ('C8_std', 'c8', 1.03125),
        ('C4_std', 'c4', 0.53125),
    ]
    q38_rows = []
    q38_best_rows = []

    for var_name, recipe, kv_b in q38_variants:
        kv_fmt = 'c4' if recipe == 'c4' else 'c8'
        for topo_name, tp, dp, ep, ple_bw in q38_topos:
            # Prefill scenarios on 4 cards (each DP replica runs 1 prompt concurrently)
            for sc_name, new_tok, pfx, sla_ms in [
                ('P1', 16384, 0, 2000.0),
                ('P2', 131072, 0, 15000.0),
                ('P3', 13107, 117965, 7000.0),
            ]:
                ttft_ms, bk, chunks, w_gb = eval_prefill_ttft(Q38_MODEL, recipe, kv_b, tp, dp, ep, 4, ple_bw, new_tok, pfx, 8192)
                sla_ok = ttft_ms <= sla_ms
                tot_tps = dp * new_tok / (ttft_ms / 1000.0)
                card_tps = tot_tps / 4.0
                pool = compute_qwen4_slab_pool(model='qwen3.8', kv_format=kv_fmt, tp=tp, num_mtp_tokens=2, gpu_mem_util=0.90)
                q38_rows.append({
                    'model': 'Qwen3.8-Flash-Next', 'quant': var_name, 'scenario': sc_name, 'phase': 'Prefill',
                    'topology': topo_name, 'tp': tp, 'dp': dp, 'ep': ep, 'mem_util': '0.90', 'mode': 'chunk8192',
                    'eff_acc': 1.0, 'b_per_dp': 1, 'b_global': dp, 'kv_blocks_per_dp': pool['num_blocks'], 'block_size': pool['block_size'],
                    'weight_gb': round(w_gb, 2), 'latency_ms': round(ttft_ms, 2), 'tpot_ms': '-', 'ttft_ms': round(ttft_ms, 2),
                    'sla_pass': sla_ok, 'tps_per_card': round(card_tps, 1), 'tps_total': round(tot_tps, 1),
                    'kv_max_b_global': dp * pool['max_conc_128k'],
                })
                if topo_name == 'TP2/DP2/EP4':
                    tot_bk = sum(bk.values())
                    for k, v in sorted(bk.items(), key=lambda x: -x[1]):
                        op_breakdown_rows.append({
                            'model': 'Qwen3.8-Flash-Next', 'quant': var_name, 'scenario': sc_name,
                            'topology': topo_name, 'concurrency': dp,
                            'bucket': k, 'time_ms': round(v, 3), 'pct': round(100.0 * v / max(tot_bk, 1e-6), 2),
                            'total_ms': round(ttft_ms, 2),
                        })
                print(f'  [Q38 {var_name:6s} {topo_name:11s} {sc_name}] TTFT={ttft_ms:8.1f}ms ({sla_ok}) | 4card={tot_tps:8.1f} | per_card={card_tps:7.1f}', flush=True)

            # Decode scenarios on 4 cards
            for util in (0.90, 0.95):
                pool = compute_qwen4_slab_pool(model='qwen3.8', kv_format=kv_fmt, tp=tp, num_mtp_tokens=2, gpu_mem_util=util)
                for sc_name, seq_len, max_b_dp in [('D1', 16896, pool['max_conc_16k']), ('D2', 131584, pool['max_conc_128k'])]:
                    b_dp_grid_base = [1, 8, 16, 24, 32, 39, 40, 42, 56, 64, 78, 80, 96, 112, 128, 154, 211]
                    b_dp_grid = sorted(set([b for b in b_dp_grid_base if b <= max_b_dp] + [max_b_dp]))
                    modes = [
                        ('MTP2_real', 2, 2.413 if sc_name == 'D1' else 2.247),
                        ('MTP0', 0, 1.0),
                        ('MTP3_ref', 3, 2.1),
                    ]
                    for mode_name, n_mtp, acc in modes:
                        q_len = 1 + n_mtp
                        best = None
                        for b_dp in b_dp_grid:
                            if mode_name != 'MTP2_real' and b_dp not in (1, 16, 24, 32, 39, 40, 56, 64, 80, 96, 128, max_b_dp):
                                continue
                            b_glob = b_dp * dp
                            want_bk = (util == 0.90 and topo_name == 'TP2/DP2/EP4' and mode_name == 'MTP2_real' and b_dp in (39, 40, 80, max_b_dp))
                            step_ms, bk, w_gb = eval_step(Q38_MODEL, recipe, kv_b, tp, dp, ep, 4, q_len, seq_len, b_glob, True, ple_bw, n_mtp, False, want_bk)
                            tpot_ms = step_ms / acc
                            tot_tps = b_glob * 1000.0 / tpot_ms
                            card_tps = tot_tps / 4.0
                            if tpot_ms < 20.0:
                                if best is None or card_tps > best['tps_per_card']:
                                    best = dict(b_dp=b_dp, b_glob=b_glob, step_ms=step_ms, tpot_ms=tpot_ms, tps_total=tot_tps, tps_per_card=card_tps, bk=bk)
                        if best is not None:
                            q38_rows.append({
                                'model': 'Qwen3.8-Flash-Next', 'quant': var_name, 'scenario': sc_name, 'phase': 'Decode',
                                'topology': topo_name, 'tp': tp, 'dp': dp, 'ep': ep, 'mem_util': f'{util:.2f}', 'mode': mode_name,
                                'eff_acc': acc, 'b_per_dp': best['b_dp'], 'b_global': best['b_glob'],
                                'kv_blocks_per_dp': pool['num_blocks'], 'block_size': pool['block_size'],
                                'weight_gb': round(w_gb, 2), 'latency_ms': round(best['step_ms'], 2),
                                'tpot_ms': round(best['tpot_ms'], 2), 'ttft_ms': '-', 'sla_pass': True,
                                'tps_per_card': round(best['tps_per_card'], 1), 'tps_total': round(best['tps_total'], 1),
                                'kv_max_b_global': dp * max_b_dp,
                            })
                            if want_bk and best['bk']:
                                tot_bk = sum(best['bk'].values())
                                for k, v in sorted(best['bk'].items(), key=lambda x: -x[1]):
                                    op_breakdown_rows.append({
                                        'model': 'Qwen3.8-Flash-Next', 'quant': var_name, 'scenario': sc_name,
                                        'topology': topo_name, 'concurrency': best['b_glob'],
                                        'bucket': k, 'time_ms': round(v, 3), 'pct': round(100.0 * v / max(tot_bk, 1e-6), 2),
                                        'total_ms': round(best['step_ms'], 2),
                                    })
                        if util == 0.90 and mode_name == 'MTP2_real':
                            b_str = f'b={best["b_glob"]}({best["b_dp"]}/DP)' if best else 'NONE'
                            tpot_str = f'{best["tpot_ms"]:.2f}ms' if best else 'OOM/SLA'
                            tps_str = f'{best["tps_per_card"]:.1f}' if best else '0'
                            print(f'  [Q38 {var_name:6s} {topo_name:11s} {sc_name} u={util:.2f} {mode_name}] {b_str:15s} | TPOT={tpot_str:8s} | per_card={tps_str} | max_kv={dp*max_b_dp}', flush=True)

    # Pick winners per (quant, scenario, mem_util, mode) for Q38
    grouped = collections.defaultdict(list)
    for r in q38_rows:
        if r['sla_pass']:
            grouped[(r['quant'], r['scenario'], r['mem_util'], r['mode'])].append(r)
    for k, lst in sorted(grouped.items()):
        winner = max(lst, key=lambda x: x['tps_per_card'])
        q38_best_rows.append(winner)

    def write_csv(path: Path, rows: list[dict]):
        if not rows:
            return
        keys = list(rows[0].keys())
        with path.open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)

    write_csv(OUT_DIR / 'qwen4_c8_c4_summary.csv', q4_summary_rows)
    write_csv(OUT_DIR / 'qwen4_decode_curves.csv', q4_decode_rows)
    write_csv(OUT_DIR / 'qwen38_c8_c4_topologies.csv', q38_rows)
    write_csv(OUT_DIR / 'qwen38_best_c8_c4.csv', q38_best_rows)
    write_csv(OUT_DIR / 'operator_breakdowns.csv', op_breakdown_rows)
    print(f'=== ALL SWEEPS DONE in {time.time() - t0:.1f}s ===', flush=True)

if __name__ == '__main__':
    main()
