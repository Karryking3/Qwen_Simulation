"""Conditional peak-rate floors for one PP stage on one hardware rank.

Inputs are geometry from rerun4.model.read_graphs, never measured or simulated
durations. See tensor_cast/device.py (A3_752T_128G_DIE, C486T) and the
a3_qwen_work and qwen4_486t_work payload audits for the precision assumptions.
Q38 uses its own dimensions and borrows the Q4 kernel precision split.

Assumes balanced routing, cold local weights on each causal forward pass,
ideal fusion, no padding, and full overlap of Cube, Vector and HBM. Counts
only useful attention pairs and cache traffic, with one historical KV union
per request/pass, no intermediate activation spills or BF16 restore buffers.
Omits top-k, normalization, sampling, elementwise ops, host PLE table reads,
communication and scheduling. This is a conditional roofline, not a physical
guarantee. A more skewed expert distribution or resident weights can reduce
the payload. The rate of accepted proposals affects output, not verification.
"""
from functools import lru_cache
import json
import math
from pathlib import Path


CONFIG = Path(__file__).resolve().parents[2] / 'A5-C8-C4-Calibration' / 'configs'
MODELS = {'Q4': 'Qwen4-35B-A3B', 'Q38': 'Qwen3.8-Flash-Next'}
# 8-bit Cube, BF16 Cube, FP32 Vector (TFLOPS), HBM (TiB/s). W4A8 uses 8-bit MMA.
PEAK = {'A3': (752, 353.9, 11, 1.6), 'A5': (865, 432, 27, 4)}


@lru_cache(None)
def config(model):
    path = CONFIG / MODELS[model] / 'config.json'
    return json.loads(path.read_text(encoding='utf-8'))['text_config']


@lru_cache(None)
def _visible(history, query, ratio, budget):
    # Last incomplete block is always visible, even after saturating top-k.
    lengths = range(history + 1, history + query + 1)
    candidates = sum(x // ratio for x in lengths)
    selected = [min(x // ratio * ratio, budget) + x % ratio for x in lengths]
    # Ideal reuse of historical keys. New positions are available in SRAM.
    prior = max(n - i for i, n in enumerate(selected, 1))
    return sum(selected), candidates, prior


def stage(row, i, active=None):
    """Return flat numeric audit fields. active is effective requests PER DP.

    The A3 physical card contains two ranks. Do not divide returned time by
    cards, DP or PP. The caller handles useful output, PP and scheduling.
    """
    hw = row['hw']
    m = config(row['model'])
    tp, dp = row['tp'], row['dp']
    ep = tp * dp
    q, history = row['query'], row['history']
    b = float(row['b'] if active is None else active)
    decode = row['case'].startswith('D')
    k = row['mtp']
    if not math.isfinite(b) or b <= 0 or q <= 0 or history < 0:
        raise ValueError('invalid batch or sequence geometry')
    if (decode and q != k + 1) or (not decode and k != 0):
        raise ValueError('invalid MTP geometry')
    if row.get('ep', ep) != ep or i < 0 or i >= row['pp']:
        raise ValueError('invalid EP or PP stage')
    first, end = row['stage_layers'][i]
    last = end == m['num_hidden_layers']
    layers = m['layer_types'][first:end]
    linear = layers.count('linear_attention')
    full = layers.count('full_attention')
    if linear + full != end - first or not layers:
        raise ValueError('unsupported layer range')
    h, e, top = m['hidden_size'], m['num_experts'], m['num_experts_per_tok']
    f, shared = m['moe_intermediate_size'], m['shared_expert_intermediate_size']
    v, a = m['linear_num_value_heads'] // tp, m['linear_num_key_heads'] // tp
    vd, ad = m['linear_value_head_dim'], m['linear_key_head_dim']
    heads, dim = m['num_attention_heads'] // tp, m['head_dim']
    kv = max(1, m['num_key_value_heads'] // tp)
    idx, idim = m['indexer_n_heads'], m['indexer_head_dim']
    ratio, budget = m['indexer_compress_ratio'], m['indexer_budget']
    hc = h * m['hc_count']
    t8, t16, tv, bw = PEAK[hw]
    w8, w4 = (1, 0.5) if hw == 'A3' else (33 / 32, 17 / 32)
    # A3 P caches BF16. A5 P reads MXFP8 and computes BF16 on restored KV.
    kv_width = 2 if hw == 'A3' and not decode else w8
    # A5-C8-C4-Calibration/scripts/cache_slab.py reserves private BF16 KV
    # for Q38's layer 48 (--kv-cache-dtype-skip-layers 48).
    draft_width = 2 if hw == 'A5' and row['model'] == 'Q38' else kv_width
    idx_width = idim + (2 if hw == 'A3' else 4)
    # Weight metadata from the local W4A8 payload audits.
    expert_bytes = 3 * h * f * w4 + (12 * (2 * f + h) if hw == 'A3' else 0)
    # Two HC calls per block, each with down and up. The final mixer is separate.
    hc_params = 2 * hc * m['hc_lowrank']
    # TP splits dense projections. Indexer and HC stay replicated.
    qsa_proj = h * ((3 * heads + 2 * kv) * dim + (idx + m['indexer_kv_heads']) * idim)
    gdn_proj = h * 2 * (a * ad + v * vd)
    gdn_out_gate = h * v * (vd + 2)
    state = v * vd * ad
    n = b * q

    def block(count, attn_count, tokens, query, start, width):
        # All DP senders feed EP=TP*DP. The expectation uses top distinct
        # experts per token, independent across tokens. No second TP divide.
        rows = tokens * dp * top / ep
        touched = e / ep * (-math.expm1(tokens * dp * math.log1p(-top / e)))
        dense8 = count * 3 * h * shared / tp + attn_count * qsa_proj
        # Router is replicated, with evenly sequence-sharded input.
        dense16 = count * (h * e + 2 * hc_params)
        f8 = 2 * (tokens * dense8 + count * rows * 3 * h * f)
        f16 = 2 * tokens * (dense16 - count * h * e * (1 - 1 / tp))
        pairs, scores, prior = _visible(start, query, ratio, budget)
        qsa = 4 * heads * dim * b * pairs * attn_count
        indexer = 2 * idx * idim * b * scores * attn_count
        qsa8 = decode and width < 2
        f8 += indexer + (qsa if qsa8 else 0)
        f16 += 0 if qsa8 else qsa
        return dict(
            flops8=f8, flops16=f16, expert_rows=rows, experts_touched=touched,
            expert_flops=count * 6 * rows * h * f, qsa_flops=qsa, index_flops=indexer,
            expert_bytes=count * touched * expert_bytes,
            dense_bytes=dense8 * w8 + 2 * dense16,
            kv_bytes=attn_count * b * (prior + query) * 2 * kv * dim * width,
            index_bytes=attn_count * b * ((start + query) // ratio) * idx_width,
        )

    main = block(len(layers), full, n, q, history, kv_width)
    # Verification projects Q and K on the saved state. Count one guaranteed
    # FP32 commit, allowing all accepted updates to share one state read/write.
    gdn_flops = (4 if decode else 6) * n * state * linear
    vector = ((4 if hw == 'A3' else 3) * b * state * linear) if decode else 0
    main['flops8'] += 2 * n * linear * gdn_proj
    main['flops16'] += 2 * n * linear * gdn_out_gate + gdn_flops
    main['dense_bytes'] += linear * (w8 * gdn_proj + 2 * gdn_out_gate)
    # BF16 checkpoint in Q4 captures and both A5 deployment slabs.
    # A3 Q38 has only the config's mamba_ssm_dtype, not a trace override.
    state_width = 4 if hw == 'A3' and row['model'] == 'Q38' else 2
    state_bytes = linear * b * state * state_width * (1 + int(history > 0))
    # PLE key and value projections. Table lookup on host is out of scope.
    ple_params = sum(first <= j < end for j in m['ple_layer_ids']) * 2 * m['ple_embed_dim'] * hc
    extra = ple_params + (hc_params if last else 0)
    main['flops16'] += 2 * n * extra
    main['dense_bytes'] += 2 * extra

    # The raw A5 P graph explicitly includes one draft prefill. A3 P does
    # not. D proposes k positions sequentially with a reused attention layer.
    # Count only new proposal tokens, no padded or rejected-context replay.
    passes = (k if decode else int(hw == 'A5')) if last else 0
    dq = 1 if decode else q
    drafts = []
    for j in range(passes):
        start = history + q - 1 + j if decode else history
        draft = block(1, 1, b * dq, dq, start, draft_width)
        # MTP embedding/hidden projection. No extra stateful GDN in draft layer.
        draft['flops16'] += 2 * b * dq * 2 * h * h
        draft['dense_bytes'] += 2 * 2 * h * h
        drafts.append(draft)
    # BF16 vocabulary projection is TP-sharded. P needs logits only on its
    # final chunk. On D the target verifies q positions and each draft emits 1.
    vocab = h * m['vocab_size'] / tp
    prompt = 16384 if row['case'] == 'P1' else 131072
    logits = last and (decode or history + q == prompt)
    head_calls = int(logits) + (passes if decode else 0)
    head_rows = (n + b * passes if decode else b) if logits else 0
    head_bytes = 2 * head_calls * vocab
    head_flops = 2 * head_rows * vocab

    def combined(key):
        return main[key] + sum(d[key] for d in drafts)

    parts = {key: combined(key) for key in (
        'expert_flops', 'qsa_flops', 'index_flops', 'expert_bytes',
        'dense_bytes', 'kv_bytes', 'index_bytes')}
    f8, f16 = combined('flops8'), combined('flops16') + head_flops
    payload = head_bytes + state_bytes + sum(v for k, v in parts.items() if k.endswith('_bytes'))
    cube = (f8 / t8 + f16 / t16) / 1e9
    gp = vector / tv / 1e9
    compute = max(cube, gp)
    memory = payload * 1000 / (bw * 1024**4)
    return dict(
        compute_ms=compute, memory_ms=memory, roof_ms=max(compute, memory),
        flops=f8 + f16 + vector, hbm_bytes=payload, cube_ms=cube, vector_ms=gp,
        flops8=f8, flops16=f16, vector_flops=vector, gdn_flops=gdn_flops,
        state_bytes=state_bytes, head_bytes=head_bytes, head_flops=head_flops,
        main_expert_rows=main['expert_rows'], main_experts_touched=main['experts_touched'],
        draft_experts_touched=drafts[0]['experts_touched'] if passes else 0,
        draft_passes=passes, full_layers=full, linear_layers=linear,
        peak8_tflops=t8, peak16_tflops=t16, vector_tflops=tv, hbm_tib_s=bw,
        kv_width=kv_width, draft_kv_width=draft_width if passes else 0,
        state_width=state_width, **parts)
