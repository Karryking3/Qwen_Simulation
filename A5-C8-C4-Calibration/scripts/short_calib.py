"""Direct Meta lowering of routed expert linears to TensorCast native grouped_matmul ops for W4A8_MXFP / W4A4_MXFP / W8A8_MXFP / BF16."""
import torch
from tensor_cast.model_config import LinearQuantType
import compact_calib

T = torch.ops.tensor_cast

def _detect_kind(proj, default_hw='A5_950DT'):
    if isinstance(proj, torch.nn.Linear) and not hasattr(proj, 'quant_config'):
        return 'bf'
    inner = proj
    while hasattr(inner, '_inner'):
        inner = inner._inner
    qc = getattr(inner, 'quant_config', None)
    if qc is None:
        return 'bf'
    qt = qc.quant_type
    if qt == LinearQuantType.W4A8_MXFP:
        return 'w4a8_mx'
    if qt == LinearQuantType.MXFP4:
        return 'w4a4_mx'
    if qt == LinearQuantType.MXFP8:
        return 'w8a8_mx'
    if qt == LinearQuantType.FP8:
        return 'fp'
    if qt in (LinearQuantType.W4A8,):
        return 'i4'
    return 'bf'

def install(hw='A5_950DT'):
    compact_calib.install()
    import tensor_cast.transformers.transformations as tr
    from tensor_cast.layers.moe_layer import FusedMoETensorCast

    if not getattr(tr, '_short_calib_shared_tp_patched', False):
        tr._short_calib_shared_tp_patched = True
        _orig_get_shared_group = tr._get_shared_expert_tp_group

        def _get_shared_expert_tp_group_local(parallel_config, group_manager):
            if (
                parallel_config.expert_parallel_size > 1
                and parallel_config.moe_tensor_parallel_size == 1
                and parallel_config.shared_expert_tp_size == 1
            ):
                # Replicate shared_experts on local token shards under EP>1 & moe_tp==1
                # before the single routed all_gather, avoiding redundant full-token all_reduce.
                return group_manager.shared_expert_tp_group
            return _orig_get_shared_group(parallel_config, group_manager)

        tr._get_shared_expert_tp_group = _get_shared_expert_tp_group_local

    def forward(self, hidden_states, topk_indices, topk_weights, skip_shared_experts=False):
        split = self.get_split_sizes(topk_indices.numel(), self.top_k)
        routed = T.init_routing_v2(hidden_states, topk_indices, self.allow_dispatch_ffn_combine)
        x = self.ep_group.all_to_all(routed, split[1], split[0])
        sizes = [sum(col) for col in zip(*split[3])]
        sizes = [i for i in sizes if i]
        assert sum(sizes) == x.shape[0]
        mod = self.experts.experts[0]
        proj = mod.gate_proj
        kind = _detect_kind(proj, hw)
        k = x.shape[-1]
        n = getattr(proj, 'out_features_per_partition', getattr(proj, 'out_features', 512))
        compact_calib.register(sizes)
        N = 1
        none = [None] * N
        dt = x.dtype
        w, s = compact_calib.get_weights(kind, k, n * 2, N)
        v, t = compact_calib.get_weights(kind, n, k, N)
        def parts(a):
            return [a]
        if kind == 'bf':
            y = T.grouped_matmul_swiglu(parts(x), w, none)
            z = T.grouped_matmul(parts(y), v, none)
        elif kind == 'w4a8_mx':
            a, r = T.dynamic_quantize_mxfp8(x, 32)
            y, u = T.grouped_matmul_w4a8_mxfp_swiglu_quant(parts(a), w, s, parts(r), none, dt, 32)
            z = T.grouped_matmul_w4a8_mxfp(parts(y), v, t, parts(u), none, dt)
        elif kind == 'w4a4_mx':
            a, r = T.dynamic_quantize_mxfp4(x, 32)
            y, u = T.grouped_matmul_mxfp4_swiglu_quant(parts(a), w, s, parts(r), none, dt, 32)
            z = T.grouped_matmul_mxfp4(parts(y), v, t, parts(u), none, dt)
        elif kind == 'w8a8_mx':
            a, r = T.dynamic_quantize_mxfp8(x, 32)
            y, u = T.grouped_matmul_mxfp8_swiglu_quant(parts(a), w, s, parts(r), none, dt, 32)
            z = T.grouped_matmul_mxfp8(parts(y), v, t, parts(u), none, dt)
        elif kind == 'fp':
            a, r = T.dynamic_quantize_symmetric(x, [-1], torch.float32, torch.float8_e4m3fn)
            y = T.grouped_matmul_fp8_swiglu(parts(a), w, s, parts(r), none, dt)
            a, r = T.dynamic_quantize_symmetric(y, [-1], torch.float32, torch.float8_e4m3fn)
            z = T.grouped_matmul_fp8(parts(a), v, t, parts(r), none, dt)
        else:
            a, r = T.dynamic_quantize_symmetric(x, [-1], torch.float32, torch.int8)
            y = T.grouped_matmul_quant_int4_swiglu(parts(a), w, s, none, parts(r), none, none, dt)
            a, r = T.dynamic_quantize_symmetric(y, [-1], torch.float32, torch.int8)
            z = T.grouped_matmul_quant_int4(parts(a), v, t, none, parts(r), none, none, dt)
        z = self.ep_group.all_to_all(z, split[0], split[1])
        out = T.unpermute_tokens(z, topk_indices, probs=topk_weights).view(hidden_states.shape)
        if self.shared_experts and not skip_shared_experts:
            out = out + self._run_shared_experts(hidden_states)
        return out.to(dt)

    FusedMoETensorCast.forward = forward
