"""Compact meta lowering of routed expert grouped_matmul while preserving exact per-expert split timing."""
import torch
from tensor_cast.performance_model.analytic import AnalyticPerformanceModel
from tensor_cast.performance_model.op_invoke_info import OpInvokeInfo

expanded = {}
splits = {}
cache = {}
orig_process_op = AnalyticPerformanceModel.process_op
_weights_cache = {}

def get_weights(kind, k, n, count):
    key = (kind, k, n, count)
    if key not in _weights_cache:
        with torch.utils._python_dispatch._disable_current_modes():
            if kind == 'w4a8_mx' or kind == 'w4a4_mx':
                dt, sc_dt, k_rows = torch.int4, torch.float8_e8m0fnu, k // 32
            elif kind == 'w8a8_mx':
                dt, sc_dt, k_rows = torch.float8_e4m3fn, torch.float8_e8m0fnu, k // 32
            elif kind == 'fp':
                dt, sc_dt, k_rows = torch.float8_e4m3fn, torch.float32, 1
            elif kind == 'i4':
                dt, sc_dt, k_rows = torch.int8, torch.float32, 1
            else:
                dt, sc_dt, k_rows = torch.bfloat16, torch.float32, 1
            w = [torch.empty((k // 2 if kind == 'i4' else k, n), device='meta', dtype=dt) for _ in range(count)]
            sc = [torch.empty((k_rows, n), device='meta', dtype=sc_dt) for _ in range(count)]
            _weights_cache[key] = (w, sc)
    return _weights_cache[key]

def register(sizes):
    key = sum(sizes)
    if key in splits:
        assert splits[key] == sizes, f'Mismatch split {key}: {splits[key]} vs {sizes}'
    splits[key] = sizes

def clear():
    splits.clear()
    cache.clear()

def process(self, info):
    name = str(info.func)
    if not name.startswith('tensor_cast.grouped_matmul'):
        return orig_process_op(self, info)
    args = list(info.args)
    x = args[0][0]
    sizes = splits[x.shape[0]]
    N = len(sizes)
    key = (self.device_profile.name, info.cache_key, tuple(sizes))
    if key not in cache:
        if 'w4a8_mxfp' in name:
            kind = 'w4a8_mx'
        elif 'mxfp4' in name:
            kind = 'w4a4_mx'
        elif 'mxfp8' in name:
            kind = 'w8a8_mx'
        elif 'fp8' in name:
            kind = 'fp'
        elif 'int4' in name:
            kind = 'i4'
        else:
            kind = 'bf'
        with torch.utils._python_dispatch._disable_current_modes():
            w, s = get_weights(kind, x.shape[1], args[1][0].shape[1], N)
            args[0] = list(x.split(sizes))
            args[1] = w
            if kind != 'bf':
                args[2] = s
                j = 4 if kind == 'i4' else 3
                args[j] = list(args[j][0].split(sizes))
            for i, a in enumerate(args):
                if isinstance(a, list) and len(a) == 1 and a[0] is None:
                    args[i] = [None] * N
            full = OpInvokeInfo(info.func, tuple(args), info.kwargs, info.out)
            cache[key] = orig_process_op(self, full)
    return cache[key]

def install():
    AnalyticPerformanceModel.process_op = process
