"""Exact ModelSlim mixed-precision quantization patch for Qwen4-35B-A3B & Qwen3.8-Flash-Next C8/C4."""
import copy, re
import tensor_cast.transformers.transformations as tr
import tensor_cast.quantize_utils as qu
from tensor_cast.core.quantization.config import create_linear_quant_config
from tensor_cast.core.quantization.datatypes import QuantizeLinearAction as Q
from tensor_cast.model_config import QuantGranularity

_installed_mode = None

def install(recipe='c8'):
    global _installed_mode
    _installed_mode = recipe
    if getattr(tr, '_calib_quant_installed', False):
        return
    tr._calib_quant_installed = True
    orig = qu.quantize_linear_modules

    def mapped(root, cls, cfg, *a, **kw):
        import torch
        if not cls or root is None:
            return orig(root, cls, cfg, *a, **kw)
        mode = _installed_mode
        cfg = copy.deepcopy(cfg)
        if mode in ('c8', 'c8_prof'):
            exp_cfg = create_linear_quant_config(Q.W4A8_MXFP, weight_group_size=32)
        elif mode == 'c4':
            exp_cfg = create_linear_quant_config(Q.W4A4_MXFP, weight_group_size=32, weight_quant_granularity=QuantGranularity.PER_GROUP, dynamic_quant_granularity=QuantGranularity.PER_GROUP)
        else:
            raise ValueError(f'Unknown recipe: {mode}')
        w8_cfg = create_linear_quant_config(Q.W8A8_MXFP, weight_group_size=32)

        patterns = {}
        for name, module in root.named_modules():
            if not isinstance(module, torch.nn.Linear):
                continue
            key = name.replace('_inner.', '')
            if '.experts.' in key and 'shared_expert' not in key:
                patterns['*.' + key.split('.experts.', 1)[0].split('.')[-1] + '.experts.*'] = exp_cfg
                patterns['*experts.*'] = exp_cfg
            elif re.search(r'(indexer\.index_qk_proj|self_attn\.index_qk_linear|indexer\.index_qk_linear)$', key):
                patterns['*index_qk*'] = w8_cfg
            elif mode == 'c8_prof':
                if re.search(r'self_attn\.(q_proj|k_proj|v_proj)$', key):
                    patterns['*.self_attn.' + key.split('.')[-1]] = w8_cfg
            else:
                if re.search(r'self_attn\.(q_proj|k_proj|v_proj|o_proj)$', key):
                    patterns['*.self_attn.' + key.split('.')[-1]] = w8_cfg
                elif re.search(r'shared_experts?\.(gate_proj|up_proj|down_proj)$', key):
                    patterns['*shared_expert*'] = w8_cfg
                elif re.search(r'linear_attn\.(in_proj_qkv|in_proj_z)$', key):
                    patterns['*.linear_attn.' + key.split('.')[-1]] = w8_cfg
        cfg.linear_configs = patterns
        cfg.modules_to_not_convert = [
            '*lm_head*', '*embed_tokens*', '*hyper_connection*', '*ple*',
            '*.mlp.gate', '*shared_expert_gate*', '*shared_experts_gate*',
            '*in_proj_a*', '*in_proj_b*', '*linear_attn.out_proj*',
        ]
        if mode == 'c8_prof':
            cfg.modules_to_not_convert.extend(['*o_proj*', '*shared_expert*', '*linear_attn*'])
        return orig(root, cls, cfg, *a, **kw)

    qu.quantize_linear_modules = mapped
    tr.quantize_linear_modules = mapped
