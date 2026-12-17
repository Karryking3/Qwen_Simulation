import os, sys, collections
from pathlib import Path
_HERE = Path(__file__).resolve().parent
_CALIB_ROOT = _HERE.parent
sys.path.insert(0, str(_HERE))
_MSMODELING = os.environ.get('MSMODELING_DIR', '/path/to/msmodeling')
if _MSMODELING not in sys.path:
    sys.path.insert(0, _MSMODELING)

import short_calib, compact_calib, calib_quant
calib_quant.install('c8_prof')
short_calib.install('A5_950DT')

from tensor_cast.core.user_config import UserInputConfig
from tensor_cast.core.model_runner import ModelRunner
from tensor_cast.core.input_generator import RequestInfo, generate_inputs
from tensor_cast.core.quantization.datatypes import QuantizeLinearAction, QuantizeAttentionAction

QWEN4_MODEL = os.environ.get('QWEN4_MODEL_DIR', str(_CALIB_ROOT / 'configs' / 'Qwen4-35B-A3B'))
Q38_MODEL = os.environ.get('Q38_MODEL_DIR', str(_CALIB_ROOT / 'configs' / 'Qwen3.8-Flash-Next'))
_CACHE = {}

def get_runner(model_path, recipe, tp, dp, ep, num_dev, num_mtp):
    key = (model_path, recipe, tp, dp, ep, num_dev, num_mtp)
    if key not in _CACHE:
        calib_quant.install(recipe)
        cfg = UserInputConfig(
            device='ATLAS_950_486T_96G', model_id=model_path,
            num_queries=1, query_len=1, context_length=0,
            world_size=num_dev, tp_size=tp, dp_size=dp, ep_size=ep, moe_tp_size=1, moe_dp_size=1,
            enable_redundant_experts=False,
            quantize_linear_action=QuantizeLinearAction.W4A8_MXFP,
            quantize_attention_action=QuantizeAttentionAction.FP8,
            num_mtp_tokens=num_mtp, do_compile=False, language_model_only=True,
        )
        _CACHE[key] = ModelRunner(cfg)
    return _CACHE[key]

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

def run_point(calib_flag, label, model_path, recipe, kv_bytes, tp, dp, ep, num_dev, q_len, seq_len, conc, is_decode, ple_gbps, num_mtp, extra_mtp_prefill_layers=0):
    compact_calib.clear()
    os.environ['TENSOR_CAST_A5_CALIB'] = calib_flag
    os.environ['TENSOR_CAST_QSA_KV_BYTES'] = str(kv_bytes)
    os.environ['TENSOR_CAST_PLE_DDR_GBPS'] = str(ple_gbps)
    runner = get_runner(model_path, recipe, tp, dp, ep, num_dev, num_mtp)
    req = RequestInfo(query_len=q_len, seq_len=seq_len, concurrency=conc, is_decode=is_decode)
    buckets = collections.Counter()
    def obs(rt):
        for ev in rt.event_list:
            buckets[bucket_op(ev.op_invoke_info.func)] += rt._event_duration_s(ev) * 1e3
    perf = runner.run_inference(requests=[req], generate_inputs_func=generate_inputs, with_sampler=False, runtime_observer=obs)
    exec_ms = perf.execution_time_s.get('analytic', 0) * 1e3
    if not is_decode and extra_mtp_prefill_layers > 0:
        # In Prefill with MTP enabled, 1 MTP QSA+MoE layer runs on the chunk (40+1 or 48+1)
        main_layers = 40 if model_path == QWEN4_MODEL else 48
        # Approximate 1 QSA+MoE layer overhead cleanly (~12-16ms for QSA+MoE)
        mtp_add = (buckets['QSA_GBSA'] + buckets['QSA_IDX']) / (10 if main_layers == 40 else 12) + (buckets['MOE_GMM'] + buckets['MOE_ROUTE_Q'] + buckets['HC'] + buckets['LINEAR']*0.35) / main_layers
        exec_ms += mtp_add * extra_mtp_prefill_layers
    return exec_ms, buckets

CASES = [
    # (label, model, recipe, kv_b, tp, dp, ep, n_dev, q, seq, b, is_dec, ple_gbps, mtp, mtp_p_extra, target_ms)
    ('Q4_P1_c0', QWEN4_MODEL, 'c8_prof', 1.03125, 1, 1, 1, 1, 8192, 8192, 1, False, 9.6, 0, 1, 405.0),
    ('Q4_P1_c8K', QWEN4_MODEL, 'c8_prof', 1.03125, 1, 1, 1, 1, 8192, 16384, 1, False, 9.6, 0, 1, 414.0),
    ('Q4_P2_avg', QWEN4_MODEL, 'c8_prof', 1.03125, 1, 1, 1, 1, 8192, 69632, 1, False, 9.6, 0, 1, 485.0),
    ('Q4_D1_b102', QWEN4_MODEL, 'c8_prof', 1.03125, 1, 1, 1, 1, 3, 16896, 102, True, 9.6, 2, 0, 47.90),
    ('Q4_D2_b34', QWEN4_MODEL, 'c8_prof', 1.03125, 1, 1, 1, 1, 3, 131584, 34, True, 9.6, 2, 0, 29.70),
    ('Q38_P1_c0', Q38_MODEL, 'c8', 1.03125, 2, 2, 4, 4, 8192, 8192, 1, False, 3.5, 0, 1, 403.7),
    ('Q38_P2_c115K', Q38_MODEL, 'c8', 1.03125, 2, 2, 4, 4, 8192, 122880, 1, False, 3.5, 0, 1, 475.0),
    ('Q38_D1_b80x2', Q38_MODEL, 'c8', 1.03125, 2, 2, 4, 4, 3, 16896, 160, True, 3.5, 2, 0, 47.40),
    ('Q38_D2_b39x2', Q38_MODEL, 'c8', 1.03125, 2, 2, 4, 4, 3, 131584, 78, True, 3.5, 2, 0, 36.03),
]

print(f'{"Case":14s} | {"Target(ms)":10s} | {"Uncal(ms)":10s} | {"UncalErr":8s} | {"Calib(ms)":10s} | {"CalibErr":8s} | Top Buckets (Calib)')
print('-'*120)
for c in CASES:
    lbl, m, rec, kvb, tp, dp, ep, nd, q, seq, b, dec, ple, mtp, mp, tgt = c
    u_ms, _ = run_point('0', lbl, m, rec, kvb, tp, dp, ep, nd, q, seq, b, dec, ple, mtp, mp)
    c_ms, bk = run_point('1', lbl, m, rec, kvb, tp, dp, ep, nd, q, seq, b, dec, ple, mtp, mp)
    u_err = (u_ms - tgt) / tgt * 100
    c_err = (c_ms - tgt) / tgt * 100
    top = ', '.join(f'{k}:{v:.1f}' for k, v in sorted(bk.items(), key=lambda x: -x[1])[:8])
    print(f'{lbl:14s} | {tgt:10.2f} | {u_ms:10.2f} | {u_err:+7.1f}% | {c_ms:10.2f} | {c_err:+7.1f}% | {top}', flush=True)
