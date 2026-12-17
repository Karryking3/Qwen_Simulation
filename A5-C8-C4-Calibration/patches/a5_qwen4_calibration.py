# SPDX-License-Identifier: Apache-2.0
"""Physics-calibrated Ascend A5 (ATLAS_950_486T_96G) op & comm estimators for Qwen4 / Qwen3.8."""

from __future__ import annotations

import math
import os
import torch

from ..device import DeviceProfile
from .base import PerformanceModel
from .bound_analyzer import StatsKey
from .comm_analytic import CommAnalyticModel
from .op_estimator_registry import register_op_estimator
from .op_invoke_info import OpInvokeInfo

A5_DEVICE_NAME = 'ATLAS_950_486T_96G'

def is_a5_calib_enabled() -> bool:
    return os.environ.get('TENSOR_CAST_A5_CALIB', '1') == '1'

def _first_tensor_tokens(op_invoke_info: OpInvokeInfo) -> int:
    for a in op_invoke_info.args:
        if isinstance(a, torch.Tensor) and a.ndim >= 2:
            return math.prod(a.shape[:-1])
        if isinstance(a, (list, tuple)) and a and isinstance(a[0], torch.Tensor):
            return sum(t.shape[0] for t in a if t.ndim >= 1)
    return 1

def _build_default_result(
    op_invoke_info: OpInvokeInfo,
    device_profile: DeviceProfile,
    *,
    mma_eff: float | None = None,
    gp_eff: float | None = None,
    mem_eff: float | None = None,
    extra_static_s: float = 0.0,
    extra_mem_rw_bytes: float = 0.0,
    extra_mem_eff: float | None = None,
) -> PerformanceModel.Result:
    from . import _get_device_ops_for_dtype, _estimate_default
    if not is_a5_calib_enabled():
        return _estimate_default(op_invoke_info, device_profile)

    props = op_invoke_info.get_perf_properties()
    mma_time_s = 0.0
    gp_time_s = 0.0
    has_mma = False
    has_gp = False
    for dtype, cop in props.compute_ops.items():
        if cop.mma_ops > 0:
            has_mma = True
            peak = _get_device_ops_for_dtype(device_profile.mma_ops, dtype)
            if peak is not None:
                eff = mma_eff if mma_eff is not None else device_profile.compute_efficiency
                mma_time_s += cop.mma_ops / (peak * eff)
        if cop.gp_ops > 0:
            has_gp = True
            peak = _get_device_ops_for_dtype(device_profile.gp_ops, dtype)
            if peak is not None:
                eff = gp_eff if gp_eff is not None else device_profile.compute_efficiency
                gp_time_s += cop.gp_ops / (peak * eff)
    compute_s = mma_time_s + gp_time_s
    meff = mem_eff if mem_eff is not None else device_profile.memory_efficiency
    bw = device_profile.memory_bandwidth_bytes_ps * meff
    mem_s = (props.memory_read_bytes + props.memory_write_bytes + props.memory_readwrite_bytes) / bw
    if extra_mem_rw_bytes > 0:
        ebw = device_profile.memory_bandwidth_bytes_ps * (extra_mem_eff if extra_mem_eff is not None else meff)
        mem_s += extra_mem_rw_bytes / ebw

    static_s = extra_static_s
    sc = device_profile.static_cost
    static_count = 1 + props.extra_static_cost_count
    if static_count > 0:
        if has_mma:
            static_s += sc.mma_op_cost_s * static_count
        elif has_gp or mem_s > 0:
            static_s += sc.gp_op_cost_s * static_count

    total_s = max(compute_s, mem_s) + static_s
    return PerformanceModel.Result(
        execution_time_s=total_s,
        statistics={
            StatsKey.COMPUTE: compute_s,
            StatsKey.MMA_OPS: mma_time_s,
            StatsKey.GP_OPS: gp_time_s,
            StatsKey.MEMORY_ACCESS: mem_s,
            'static_cost_time_s': static_s,
        },
    )

# 1. PLE host DDR lookup
@register_op_estimator(torch.ops.tensor_cast.qwen4_ple_ddr_lookup.default, A5_DEVICE_NAME, override=True)
def _calib_a5_ple_ddr(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    from .builtin_model.qwen4_exp import _estimate_ple_ddr_lookup
    if not is_a5_calib_enabled():
        return _estimate_ple_ddr_lookup(op_invoke_info, device)
    weight, indices, ddr_gbps = op_invoke_info.args
    payload_bytes_per_elem = 1.03125
    result_bytes = indices.numel() * weight.shape[-1] * payload_bytes_per_elem
    ddr_bw = float(ddr_gbps) * 1e9
    t_s = 12e-6 + result_bytes / max(ddr_bw, 1e6)
    return PerformanceModel.Result(execution_time_s=t_s, statistics={'ddr_read_bytes': result_bytes})

# 2. QSA GenericBlockSparseAttention + UnionSparseGen / metadata
@register_op_estimator(torch.ops.tensor_cast.qsa_sparse_attention.default, A5_DEVICE_NAME, override=True)
def _calib_a5_qsa_gbsa(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    from . import _estimate_default, _estimate_qsa_sparse_attention_breakdown, _qsa_is_prefill_request
    if not is_a5_calib_enabled():
        return _estimate_default(op_invoke_info, device)
    query = op_invoke_info.args[0]
    key_cache = op_invoke_info.args[1]
    seq_lens = op_invoke_info.args[4]
    query_lens = op_invoke_info.args[5]
    num_q_heads = int(op_invoke_info.kwargs['num_q_heads'])
    num_kv_heads = int(op_invoke_info.kwargs['num_kv_heads'])
    head_dim = int(op_invoke_info.kwargs['head_dim'])
    topk_blocks = int(op_invoke_info.kwargs['topk_blocks'])
    compress_ratio = int(op_invoke_info.kwargs['compress_ratio'])
    kv_element_bytes = key_cache.element_size() if isinstance(key_cache, torch.Tensor) else query.element_size()
    env_kv = os.environ.get('TENSOR_CAST_QSA_KV_BYTES', '')
    s_kv = float(env_kv) if env_kv else float(kv_element_bytes)

    bd = _estimate_qsa_sparse_attention_breakdown(
        query, seq_lens, query_lens, num_q_heads, num_kv_heads, head_dim, topk_blocks, compress_ratio,
        op_invoke_info.kwargs.get('seq_lens_values'),
        op_invoke_info.kwargs.get('query_lens_values'),
        op_invoke_info.kwargs.get('is_decode_values'),
        kv_element_bytes=s_kv,
    )
    Q_b_list = bd['Q_b_list']
    L_b_list = bd['L_b_list']
    is_dec_vals = bd['is_decode_values']
    has_prefill = any(_qsa_is_prefill_request(qb, i, is_dec_vals) for i, qb in enumerate(Q_b_list))
    T = math.prod(query.shape[:-1])

    if has_prefill:
        avg_ctx_k = sum(max(lb - qb, 0) for qb, lb in zip(Q_b_list, L_b_list)) / max(len(L_b_list), 1) / 1024.0
        meta_s = 0.00044 * (T / 8192.0) * (1.0 + 0.002 * avg_ctx_k)
        kv_scale_factor = 0.40 + 0.60 * (s_kv / 1.03125)
        base_s = (bd['mma_total'] / (432e12 * 0.30) + (bd['qo_bytes'] + bd['kv_bytes']) / (4.0e12 * 0.25))
        # Union-block gather grows with N_kv * (N_q / 16) * ctx
        union_gather_s = (0.000074 * ((num_kv_heads / 2.0) ** 1.65) * (num_q_heads / 16.0) * avg_ctx_k * (T / 8192.0)) * kv_scale_factor
        ramp_s = 0.00018 * math.sqrt(max(avg_ctx_k, 0.0)) * (num_kv_heads / 2.0) * (T / 8192.0) * kv_scale_factor
        total_s = meta_s + base_s + union_gather_s + ramp_s + 20e-6
    else:
        attended_tok = min(topk_blocks * compress_ratio, max(L_b_list)) if L_b_list else topk_blocks * compress_ratio
        decode_kv_bytes = T * 2 * attended_tok * num_kv_heads * head_dim * s_kv
        decode_mma = T * 4 * num_q_heads * attended_tok * head_dim
        total_s = 48e-6 + decode_kv_bytes / 0.73e12 + decode_mma / 92e12
    return PerformanceModel.Result(execution_time_s=total_s, statistics={StatsKey.MEMORY_ACCESS: total_s})

# 3. QSA Indexer
@register_op_estimator(torch.ops.tensor_cast.qsa_indexer.default, A5_DEVICE_NAME, override=True)
def _calib_a5_qsa_indexer(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    from . import _estimate_default, _estimate_qsa_indexer_breakdown, _qsa_is_prefill_request
    if not is_a5_calib_enabled():
        return _estimate_default(op_invoke_info, device)
    idx_q = op_invoke_info.args[0]
    seq_lens = op_invoke_info.args[2]
    query_lens = op_invoke_info.args[3]
    topk_blocks = int(op_invoke_info.kwargs['topk_blocks'])
    compress_ratio = int(op_invoke_info.kwargs['compress_ratio'])
    bd = _estimate_qsa_indexer_breakdown(
        idx_q, seq_lens, query_lens, topk_blocks, compress_ratio,
        op_invoke_info.kwargs.get('seq_lens_values'),
        op_invoke_info.kwargs.get('query_lens_values'),
        op_invoke_info.kwargs.get('is_decode_values'),
        quantized=bool(op_invoke_info.kwargs.get('quantized', False)),
    )
    Q_b_list = [int(x) for x in (op_invoke_info.kwargs.get('query_lens_values') or [idx_q.shape[0]])]
    is_dec = op_invoke_info.kwargs.get('is_decode_values')
    has_prefill = any(_qsa_is_prefill_request(qb, i, is_dec) for i, qb in enumerate(Q_b_list))
    T = idx_q.shape[0]
    env_kv = os.environ.get('TENSOR_CAST_QSA_KV_BYTES', '')
    s_idx = float(env_kv) if env_kv else 1.03125
    k_comp_scale = 0.55 + 0.45 * (s_idx / 1.03125)

    if has_prefill:
        meta_s = 0.00046 * (T / 8192.0)
        compute_s = bd['mma_total'] / (865e12 * 0.48) + (bd['gp_total'] + bd['quant_gp']) / (24e12 * 0.36)
        mem_s = (bd['bytes_total'] * k_comp_scale) / (4.0e12 * 0.56)
        total_s = meta_s + max(compute_s, mem_s) + 0.12 * min(compute_s, mem_s)
    else:
        compute_s = bd['mma_total'] / (865e12 * 0.42) + (bd['gp_total'] + bd['quant_gp']) / (24e12 * 0.38)
        mem_s = (bd['bytes_total'] * k_comp_scale) / (4.0e12 * 0.68)
        total_s = 25e-6 + compute_s + mem_s
    return PerformanceModel.Result(execution_time_s=total_s, statistics={StatsKey.COMPUTE: total_s})

# 4. GDN Linear Attention
@register_op_estimator(torch.ops.tensor_cast.linear_attn_recurrent_gated_delta_rule.default, A5_DEVICE_NAME, override=True)
def _calib_a5_gdn_recurrent(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    from . import _estimate_default
    if not is_a5_calib_enabled():
        return _estimate_default(op_invoke_info, device)
    props = op_invoke_info.get_perf_properties()
    state_rw = props.memory_read_bytes + props.memory_write_bytes
    # Effective non-contiguous paged FP32 state R+W BW ~1.42 TB/s + 16us launch
    mem_s = state_rw / 1.54e12
    compute_s = sum((c.mma_ops / (432e12 * 0.50) + c.gp_ops / (24e12 * 0.50)) for c in props.compute_ops.values())
    return PerformanceModel.Result(execution_time_s=max(mem_s, compute_s) + 11e-6, statistics={StatsKey.MEMORY_ACCESS: mem_s})

@register_op_estimator(torch.ops.tensor_cast.linear_attn_chunk_gated_delta_rule.default, A5_DEVICE_NAME, override=True)
def _calib_a5_gdn_chunk(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    return _build_default_result(op_invoke_info, device, mma_eff=0.34, gp_eff=0.35, mem_eff=0.34, extra_static_s=12e-6)

@register_op_estimator(torch.ops.tensor_cast.linear_attn_causal_conv.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.linear_attn_causal_conv_update.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.linear_attn_fused_gdn_gating.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.linear_attn_gated_rmsnorm.default, A5_DEVICE_NAME, override=True)
def _calib_a5_gdn_aux(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    return _build_default_result(op_invoke_info, device, gp_eff=0.48, mem_eff=0.48, extra_static_s=4e-6)

# 5. Hyper-Connection
@register_op_estimator(torch.ops.tensor_cast.grouped_rmsnorm.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.hc_gated_stream_mean.default, A5_DEVICE_NAME, override=True)
def _calib_a5_hc(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    tok = _first_tensor_tokens(op_invoke_info)
    if tok >= 1024:
        return _build_default_result(op_invoke_info, device, gp_eff=0.62, mem_eff=0.60, extra_static_s=0.0)
    return _build_default_result(op_invoke_info, device, gp_eff=0.36, mem_eff=0.36, extra_static_s=1.5e-6)

# 6. MoE GroupedMatmul & Routing
@register_op_estimator(torch.ops.tensor_cast.grouped_matmul_w4a8_mxfp.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.grouped_matmul_w4a8_mxfp_swiglu.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.grouped_matmul_w4a8_mxfp_swiglu_quant.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.grouped_matmul_mxfp4.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.grouped_matmul_mxfp4_swiglu.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.grouped_matmul_mxfp8.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.grouped_matmul_mxfp8_swiglu_quant.default, A5_DEVICE_NAME, override=True)
def _calib_a5_gmm(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    from . import _estimate_default
    if not is_a5_calib_enabled():
        return _estimate_default(op_invoke_info, device)
    x = op_invoke_info.args[0]
    total_tokens = sum(t.shape[0] for t in x) if isinstance(x, (list, tuple)) else x.shape[0]
    is_swiglu = 'swiglu' in str(op_invoke_info.func)
    is_prefill = total_tokens >= 12000
    extra_rw = 0.0
    if is_prefill and is_swiglu and isinstance(x, (list, tuple)) and total_tokens > 0:
        w = op_invoke_info.args[1]
        n_half = w[0].shape[1] // 2 if w else 512
        act_elem = 0.5 if 'mxfp4' in str(op_invoke_info.func) else 1.0
        extra_rw = total_tokens * (n_half * 2 * 2 + n_half * act_elem) * 1.2
    if is_prefill:
        return _build_default_result(op_invoke_info, device, mma_eff=0.50, gp_eff=0.45, mem_eff=0.54, extra_static_s=5e-6, extra_mem_rw_bytes=extra_rw, extra_mem_eff=0.50)
    return _build_default_result(op_invoke_info, device, mma_eff=0.70, gp_eff=0.65, mem_eff=0.78, extra_static_s=8e-6)

@register_op_estimator(torch.ops.tensor_cast.init_routing_v2.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.unpermute_tokens.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.moe_gating_top_k_softmax.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.moe_gating_top_k_sigmoid.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.dynamic_quantize_mxfp8.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.dynamic_quantize_mxfp4.default, A5_DEVICE_NAME, override=True)
def _calib_a5_moe_routing(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    tok = _first_tensor_tokens(op_invoke_info)
    if tok >= 1024:
        return _build_default_result(op_invoke_info, device, gp_eff=0.54, mem_eff=0.54, extra_static_s=1.5e-6)
    return _build_default_result(op_invoke_info, device, gp_eff=0.56, mem_eff=0.56, extra_static_s=1.0e-6)

# 7. Dense Linear
@register_op_estimator(torch.ops.aten.mm.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.aten.addmm.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.aten.bmm.default, A5_DEVICE_NAME, override=True)
def _calib_a5_bf16_linear(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    tok = _first_tensor_tokens(op_invoke_info)
    if tok >= 1024:
        return _build_default_result(op_invoke_info, device, mma_eff=0.39, gp_eff=0.58, mem_eff=0.60, extra_static_s=0.0)
    return _build_default_result(op_invoke_info, device, mma_eff=0.68, gp_eff=0.68, mem_eff=0.72, extra_static_s=0.0)

@register_op_estimator(torch.ops.tensor_cast.w8a8_mxfp_linear.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.w4a8_mxfp_linear.default, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.w4a4_mxfp_linear.default, A5_DEVICE_NAME, override=True)
def _calib_a5_mxfp_linear(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    tok = _first_tensor_tokens(op_invoke_info)
    if tok >= 1024:
        return _build_default_result(op_invoke_info, device, mma_eff=0.92, gp_eff=0.80, mem_eff=0.78, extra_static_s=0.0)
    return _build_default_result(op_invoke_info, device, mma_eff=0.70, gp_eff=0.70, mem_eff=0.75, extra_static_s=0.0)

@register_op_estimator(torch.ops.aten.mul.Tensor, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.aten.add.Tensor, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.aten.sum.dim_IntList, A5_DEVICE_NAME, override=True)
@register_op_estimator(torch.ops.tensor_cast.rms_norm.default, A5_DEVICE_NAME, override=True)
def _calib_a5_eltwise(op_invoke_info: OpInvokeInfo, device: DeviceProfile) -> PerformanceModel.Result:
    tok = _first_tensor_tokens(op_invoke_info)
    if tok >= 1024:
        return _build_default_result(op_invoke_info, device, gp_eff=0.80, mem_eff=0.76, extra_static_s=0.0)
    return _build_default_result(op_invoke_info, device, gp_eff=0.52, mem_eff=0.50, extra_static_s=0.0)

# 8. A5 Collective Communication hook
_orig_comm_process = CommAnalyticModel.process_op

def _calib_comm_process_op(self: CommAnalyticModel, op_invoke_info: OpInvokeInfo) -> PerformanceModel.Result:
    res = _orig_comm_process(self, op_invoke_info)
    if not is_a5_calib_enabled() or self.device_profile.name != A5_DEVICE_NAME:
        return res
    stats = dict(res.statistics or {})
    msg_bytes = float(stats.get('message_size_bytes', 0.0))
    group_size = int(stats.get('group_size', 1))
    if group_size <= 1 or msg_bytes <= 0:
        return res
    is_ep = op_invoke_info.func == torch.ops.tensor_cast.all_to_all.default
    if is_ep:
        lat_s = 16e-6 if msg_bytes < 8_000_000 else 18e-6
        bw = 135e9 if msg_bytes < 8_000_000 else 680e9
        t_s = lat_s + msg_bytes / bw
    else:
        lat_s = 5e-6 if msg_bytes < 8_000_000 else 10e-6
        bw = 480e9 if msg_bytes < 8_000_000 else 1400e9
        eff_factor = 1.0 if op_invoke_info.func != torch.ops.tensor_cast.all_reduce.default else 1.35
        t_s = lat_s + (msg_bytes * eff_factor) / bw
    return PerformanceModel.Result(execution_time_s=t_s, statistics={**stats, StatsKey.COMMUNICATION: t_s})

CommAnalyticModel.process_op = _calib_comm_process_op
