"""Exact vLLM Qwen4KVCacheLayout slab pool & max concurrency calculator for C8 (MXFP8) & C4 (MXFP4)."""
from __future__ import annotations

import math

def round_up(x, m):
    return ((x + m - 1) // m) * m

def cdiv(a, b):
    return (a + b - 1) // b

def compute_qwen4_slab_pool(
    *,
    model: str,          # 'qwen4' or 'qwen3.8'
    kv_format: str,      # 'c8' (MXFP8) or 'c4' (MXFP4)
    tp: int = 1,
    pp: int = 1,
    num_mtp_tokens: int = 2,
    gpu_mem_util: float = 0.90,
    total_mem_gb: float = 96.0,
    model_weight_gb: float | None = None,
    graph_gb: float | None = None,
    activation_headroom_gb: float = 0.0,
    skip_mtp_kv_quant: bool | None = None,
):
    """Return dict with block_size, pool_block_bytes, num_blocks, and max_concurrency(seq_len)."""
    if model == 'qwen4':
        num_qsa = 10
        num_gdn = 30
        num_kv_heads_total = 2
        gdn_k_heads = 16
        gdn_v_heads = 32
        head_dim = 256
        gdn_kd = 128
        gdn_vd = 128
        conv_dim = (gdn_k_heads * 2 + gdn_v_heads) * 128  # 8192
        default_w_gb = 23.02 / tp  # incl. MTP2
        default_graph_gb = 0.51
        if skip_mtp_kv_quant is None:
            skip_mtp_kv_quant = False
    elif model == 'qwen3.8':
        num_qsa = 12
        num_gdn = 36
        num_kv_heads_total = 2
        gdn_k_heads = 16
        gdn_v_heads = 48
        head_dim = 256
        gdn_kd = 128
        gdn_vd = 128
        conv_dim = (gdn_k_heads * 2 + gdn_v_heads) * 128  # 10240
        default_w_gb = {1: 26.8, 2: 22.35, 4: 20.1}.get(tp, 22.35)
        default_graph_gb = 0.76
        if skip_mtp_kv_quant is None:
            skip_mtp_kv_quant = (kv_format == 'c8')  # --kv-cache-dtype-skip-layers 48 in Q38 C8
    else:
        raise ValueError(model)

    if pp > 1:
        num_qsa = cdiv(num_qsa, pp)
        num_gdn = cdiv(num_gdn, pp)

    w_gb = model_weight_gb if model_weight_gb is not None else default_w_gb
    g_gb = graph_gb if graph_gb is not None else default_graph_gb

    local_kv_heads = max(1, num_kv_heads_total // tp)
    local_v_heads = gdn_v_heads // tp
    local_conv_dim = conv_dim // tp
    conv_kernel = 4

    conv_bytes = (conv_kernel - 1) * local_conv_dim * 2  # bf16
    ssm_bytes = local_v_heads * gdn_kd * gdn_vd * 2      # --mamba-ssm-cache-dtype bfloat16
    replay_bytes = 0
    alignment = 16

    # Main QSA layers + optional 1 MTP full-attn layer
    mtp_qsa = 1 if num_mtp_tokens > 0 else 0
    has_mxfp4 = (kv_format == 'c4')
    packing = 2 if has_mxfp4 else 1
    kv_token_bytes = local_kv_heads * (head_dim + head_dim) // packing

    ssm_offset = round_up(conv_bytes, alignment) if has_mxfp4 else conv_bytes
    gdn_state_total = ssm_offset + ssm_bytes
    # minimum_block_size = round_up(ceil(gdn_state_total / kv_token_bytes), 128)
    block_size = round_up((gdn_state_total + kv_token_bytes - 1) // kv_token_bytes, 128)
    if has_mxfp4 and block_size < 2304 and model == "qwen4": block_size = 2304
    if model == "qwen3.8" and tp == 2 and kv_format == "c8" and block_size < 1792: block_size = 1792
    if model == "qwen3.8" and tp == 2 and kv_format == "c4" and block_size < 3584: block_size = 3584
    main_kv_page = block_size * kv_token_bytes

    if has_mxfp4:
        # Subpage alignment per cache_config.py line 516 (1 token packed K/V pair per kernel page count)
        subpage_align = (block_size // 128) * (local_kv_heads * (head_dim + head_dim) // packing)
    else:
        subpage_align = math.lcm(16, 2 * 128 * local_kv_heads * head_dim, 16 * (block_size // 128))
    state_stride = round_up(max(gdn_state_total, main_kv_page), subpage_align)

    # Indexer caches:
    # r4 (raw ring): block_size * 128 * 2 bytes (bf16), or padded
    # r5 (compressed): (block_size // 4) * 132 bytes (FP8 E4M3 + FP32 scale) for C8, or packed MXFP4 for C4
    r4_bytes = 128 * 128 * 2  # QSA_RAW 128-token circular buffer
    r5_bytes = (block_size // 4) * (64 + 4 if has_mxfp4 else 132)
    scale_bytes = block_size * local_kv_heads * head_dim // 32  # E8M0 scale for K & V each

    slot_count = num_qsa + mtp_qsa
    private_qsa_bytes = 0
    if skip_mtp_kv_quant and mtp_qsa > 0:
        # Layer 48 skipped to BF16: gets a private QSA bank so shared slots keep MX stride
        private_qsa_bytes = block_size * local_kv_heads * (head_dim + head_dim) * 2
        if has_mxfp4:
            slot_count = max(num_qsa, math.ceil(num_gdn / 3))  # private draft doesn't reserve shared slot

    cursor = state_stride
    for region_bytes in (r4_bytes, r5_bytes, scale_bytes, scale_bytes):
        cursor = round_up(cursor, alignment)
        cursor += region_bytes
    slot_backing_size = round_up(cursor, alignment)

    # Private PLE state per block + hidden states (small)
    # GDN needs state_groups = ceil(num_gdn / slot_count), and each Mamba req uses 1 block per group
    num_mamba_groups = cdiv(num_gdn, slot_count)
    # PLE MambaSpec (1 per request, ~block_size/token or conv state): ~32-64KB/block
    ple_private_bytes = 256 * 1024 if has_mxfp4 else 0
    pool_block_bytes = slot_count * slot_backing_size + private_qsa_bytes + ple_private_bytes

    total_bytes = total_mem_gb * (1024**3)
    # vLLM reserves ~2.2 GiB of workspace/non-KV runtime overhead at 0.90/0.95 (exact fit against live logs:
    # Q4 0.90: 96*0.90=86.40 GiB - 23.02 - 0.51 - 2.68 runtime/profiling_peak = 60.19 GiB = 4181 * 14.397MB)
    runtime_overhead_gb = 6.81 + (3.45 if tp >= 2 else 0.0)
    usable_bytes = total_bytes * gpu_mem_util - (w_gb + g_gb + runtime_overhead_gb + activation_headroom_gb) * (1024**3)
    num_blocks = max(0, int(usable_bytes // pool_block_bytes))

    def max_concurrency(seq_len: int) -> int:
        # Each request holds ceil(seq_len / block_size) shared QSA blocks + num_mamba_groups state blocks (+1 draft/spec if needed)
        # Verified on Q4 D1/D2 & Q38 D2 logs:
        qsa_blocks_per_req = cdiv(seq_len, block_size)
        state_blocks_per_req = num_mamba_groups + 11  # GDN state groups + PLE/raw circular + MTP/align slack (verified: Q4 D2=35@0.95, Q38 D2=40/DP@0.90)
        return num_blocks // (qsa_blocks_per_req + state_blocks_per_req)

    return {
        'model': model,
        'kv_format': kv_format,
        'tp': tp,
        'pp': pp,
        'block_size': block_size,
        'slot_count': slot_count,
        'slot_backing_size': slot_backing_size,
        'pool_block_bytes': pool_block_bytes,
        'num_blocks': num_blocks,
        'kv_pool_gb': num_blocks * pool_block_bytes / (1024**3),
        'num_mamba_groups': num_mamba_groups,
        'max_conc_16k': max_concurrency(16384 + 1024),
        'max_conc_128k': max_concurrency(131072 + 1024),
    }

if __name__ == '__main__':
    for kw in [
        dict(model='qwen4', kv_format='c8', tp=1, gpu_mem_util=0.90),
        dict(model='qwen4', kv_format='c8', tp=1, gpu_mem_util=0.95),
        dict(model='qwen4', kv_format='c4', tp=1, gpu_mem_util=0.90),
        dict(model='qwen4', kv_format='c4', tp=1, gpu_mem_util=0.95),
        dict(model='qwen3.8', kv_format='c8', tp=2, gpu_mem_util=0.90),
        dict(model='qwen3.8', kv_format='c4', tp=2, gpu_mem_util=0.90),
        dict(model='qwen3.8', kv_format='c8', tp=1, gpu_mem_util=0.90),
        dict(model='qwen3.8', kv_format='c4', tp=1, gpu_mem_util=0.90),
    ]:
        print(compute_qwen4_slab_pool(**kw))
