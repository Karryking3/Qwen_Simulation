"""One local A5 486T C8 TensorCast forward, in milliseconds per DP replica.

Run A5 in its own worker process. The original C8 recipe installs its own
quantization and compact MoE lowering on first use. No profiling coefficients
are installed. With the repository's CPU TensorCast environment, for example:

    python -B graph_a5.py Q4 P1 1 1 1 1 8192 0
    python -B graph_a5.py Q38 D2 2 1 2 39 3 131581

Use MSMODELING_DIR for a non-default TensorCast checkout. Configs are local.
Set SIMULATION_ROOT to Qwen_Simulation if copying this file elsewhere.
The output of memory() alone requires only the Python standard library.
"""
from __future__ import annotations

import json
import math
import os
import sys
from collections import Counter
from contextlib import contextmanager
from functools import cache
from pathlib import Path


ROOT = Path(os.environ.get("SIMULATION_ROOT", Path(__file__).resolve().parents[2]))
ARCHIVE = ROOT.resolve() / "A5-C8-C4-Calibration"
SCRIPTS = ARCHIVE / "scripts"
DEVICE = "ATLAS_950_486T_96G"
CONFIG = {"Q4": "Qwen4-35B-A3B", "Q38": "Qwen3.8-Flash-Next"}
CARDS = {"Q4": 1, "Q38": 4}
KV_BYTES = 1 + 1 / 32
EVENTS = {
    "grouped_matmul_w4a8_mxfp_swiglu_quant": "GMM1+SwiGLU",
    "grouped_matmul_w4a8_mxfp": "GMM2",
    "qsa_sparse_attention": "QSA",
    "qsa_indexer": "IndexScore",
    "linear_attn_chunk_gated_delta_rule": "GDN",
    "linear_attn_recurrent_gated_delta_rule": "GDN+commit/10",
}


def _validate(model, case, tp, pp, dp, b):
    if model not in CONFIG or case not in ("P1", "P2", "P3", "D1", "D2"):
        raise ValueError(f"Unknown A5 model or case: {model}, {case}")
    if any(type(x) is not int or x < 1 for x in (tp, pp, dp, b)):
        raise ValueError("TP, PP, DP and per-DP batch must be positive integers")
    if pp != 1 or tp * dp != CARDS[model]:
        raise ValueError(f"{model} A5 C8 requires PP1 and TP × DP = {CARDS[model]}")


@cache
def _pool(model, tp, util):
    import runpy
    slab = runpy.run_path(str(SCRIPTS / "cache_slab.py"))["compute_qwen4_slab_pool"]
    return slab(model="qwen4" if model == "Q4" else "qwen3.8",
                kv_format="c8", tp=tp, num_mtp_tokens=2, gpu_mem_util=util)


def memory(model, case, tp, pp, dp, b):
    """Per-rank slab budget, conservatively reserving the full input + 1K.

    These are the deployment pool assumptions of cache_slab.py, separate from
    the current forward's TensorCast peak. They include a draft cache even on P.
    The historical block granularity used for a prefix hit is a separate input.
    """
    _validate(model, case, tp, pp, dp, b)
    key = "max_conc_16k" if case in ("P1", "D1") else "max_conc_128k"
    slab, high = _pool(model, tp, 0.90), _pool(model, tp, 0.95)
    return dict(max_b=slab[key], max_b95=high[key], feasible=b <= slab[key],
                feasible95=b <= high[key], block_size=slab["block_size"],
                block_bytes=slab["pool_block_bytes"], blocks=slab["num_blocks"],
                blocks95=high["num_blocks"], pool_gb=slab["kv_pool_gb"],
                pool_gb95=high["kv_pool_gb"])


@cache
def _layers(model):
    path = ARCHIVE / "configs" / CONFIG[model] / "config.json"
    cfg = json.loads(path.read_text(encoding="utf-8"))["text_config"]
    layers = cfg["num_hidden_layers"]
    qsa = cfg["layer_types"].count("full_attention")
    if qsa + cfg["layer_types"].count("linear_attention") != layers:
        raise ValueError(f"Unknown layer type in {path}")
    return layers, qsa


@contextmanager
def _recipe(decode):
    # Mirrors eval_step's restored BF16 P pages, direct MXFP8 D pages and PLE.
    values = {"TENSOR_CAST_QSA_KV_BYTES": str(KV_BYTES if decode else 2.0),
              "TENSOR_CAST_PLE_ELEM_BYTES": str(KV_BYTES),
              "TENSOR_CAST_PLE_DDR_GBPS": "80.0"}
    old = {key: os.environ.get(key) for key in values}
    os.environ.update(values)
    try:
        yield
    finally:
        for key, value in old.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def _observe(rt, bucket_op, model, decode):
    """Match only main-layer events, retaining draft and other work in total."""
    layers, qsa = _layers(model)
    expected = {"GMM1+SwiGLU": layers, "GMM2": layers, "QSA": qsa,
                "IndexScore": qsa, ("GDN+commit/10" if decode else "GDN"): layers - qsa}
    calls, groups, extras, extra_ms, buckets = (Counter() for _ in range(5))
    # Runtime accounts for any simultaneous streams when forming the elapsed
    # time. Do not rebuild that duration from a sum of all kernel durations.
    if hasattr(rt, "event_timing"):
        total_s, timings = rt.event_timing("analytic")
    else:
        # Older checkouts expose the scalar timeline and per-event costs.
        total_s = rt.total_execution_time_s()["analytic"]
        timings = [(None, ev.perf_results["analytic"].execution_time_s) for ev in rt.event_list]
    if len(timings) != len(rt.event_list):
        raise ValueError("Missing TensorCast event timings")
    for event, (_, duration_s) in zip(rt.event_list, timings):
        ms = float(duration_s) * 1000
        if not math.isfinite(ms) or ms < 0:
            raise ValueError(f"Invalid duration {ms}")
        func = event.op_invoke_info.func
        buckets[bucket_op(func)] += ms
        name = str(func).removeprefix("tensor_cast.").removesuffix(".default")
        group = EVENTS.get(name)
        if group is None:
            continue
        # As in replay_486t.py, the target model precedes draft forwards.
        # In particular, do not include indexer preparation or draft QSA in
        # the main IndexScore/QSA totals. A recurrent GDN already covers state.
        if calls[group] < expected.get(group, 0):
            calls[group] += 1
            groups[group] += ms
        else:
            extras[group] += 1
            extra_ms[group] += ms
    if calls != expected or any(groups[name] <= 0 for name in expected):
        raise ValueError(f"Unexpected {model} backbone: {dict(calls)} vs {expected}")
    draft = {k: 2 for k in expected if not k.startswith("GDN")} if decode else {}
    if extras != draft:
        raise ValueError(f"Unexpected {model} draft operators: {dict(extras)} vs {draft}")
    graph_ms = float(total_s) * 1000
    return dict(graph_ms=graph_ms, groups_ms=dict(groups), calls=dict(calls),
                ops={k: dict(calls=n, ms=groups[k]) for k, n in expected.items()},
                draft_ops={k: dict(calls=n, ms=extra_ms[k]) for k, n in extras.items()},
                extra_calls=dict(extras), buckets_ms=dict(buckets),
                timeline_delta_ms=graph_ms - sum(buckets.values()))


def _prefill_extras(model, tp, b, history, buckets):
    """Explicit additions from run_limit_sweeps.eval_step, outside the graph.

    The sweep takes one request per DP on P. For a homogeneous batch each
    request owns its history. Restore launches are shared across the batch.
    """
    layers, qsa = _layers(model)
    x = Counter(buckets)
    mtp = (x["QSA_GBSA"] + x["QSA_IDX"]) / qsa + (
        x["MOE_GMM"] + x["MOE_ROUTE_Q"] + x["HC"] + 0.35 * x["LINEAR"]
    ) / layers
    restore = 0.0
    if history:
        rank_kv_width = 2 * max(1, 2 // tp) * 256
        size = (qsa + 1) * b * history * rank_kv_width * (KV_BYTES + 2.0)
        restore = 1000 * (size / (4 * 1024**4 * 0.8) + (qsa + 1) * 2e-6)
    return mtp, restore


def step(model, case, tp, pp, dp, b, query, history):
    """Execute one uniform local batch. history excludes the current query.

    D uses the passed batch with no implicit graph padding. On P the modeled
    step includes the sweep's draft and restore estimates. buckets_ms covers
    native graph events only. For calibration use
    step_ms = sum(groups_ms.values()) + other_ms. The remainder already
    includes draft work, restoration and any signed timeline correction.
    All memory sizes labelled gb use the runner's GiB convention.
    """
    mem = memory(model, case, tp, pp, dp, b)
    decode = case.startswith("D")
    if type(history) is not int or history < 0 or type(query) is not int or query <= 0:
        raise ValueError("Expected nonnegative history and a positive query")
    if decode and query != 3:
        raise ValueError("MTP2 decode expects query=3")
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    import run_limit_sweeps as sim
    if Path(sim.__file__).resolve().parent != SCRIPTS:
        raise RuntimeError("A different run_limit_sweeps is loaded. Use a separate A5 process.")

    config = str(ARCHIVE / "configs" / CONFIG[model])
    cards = CARDS[model]
    result = {}

    def observe(rt):
        result.update(_observe(rt, sim.bucket_op, model, decode))

    with _recipe(decode):
        runner = sim.get_runner(config, "c8", tp, dp, cards, cards, 2 if decode else 0)
        if runner.device_profile.name != DEVICE:
            raise ValueError(f"Unexpected simulation device: {runner.device_profile.name}")
        import compact_calib
        from tensor_cast.core.input_generator import RequestInfo, generate_inputs
        compact_calib.clear()
        req = RequestInfo(query_len=query, seq_len=history + query, concurrency=b * dp,
                          is_decode=decode)
        perf = runner.run_inference(requests=[req], generate_inputs_func=generate_inputs,
                                    with_sampler=False, runtime_observer=observe)
    graph_ms = float(perf.execution_time_s["analytic"]) * 1000
    if not math.isfinite(graph_ms) or graph_ms <= 0 or not math.isclose(graph_ms, result["graph_ms"]):
        raise ValueError("TensorCast analytic graph duration disagrees with its timeline")
    mtp, restore = (0.0, 0.0) if decode else _prefill_extras(
        model, tp, b, history, result["buckets_ms"])
    ms = graph_ms + mtp + restore
    headroom = float(perf.device_memory_available_gb)
    result.update(model=model, case=case, device=DEVICE, tp=tp, pp=pp, dp=dp, ep=cards,
                  b=b, query=query, history=history, cards=cards, step_ms=ms, stage_ms=[ms],
                  mtp=2 if decode else 0, stage_link_ms=[0.0], stage_layers=[[0, _layers(model)[0]]],
                  mtp_prefill_ms=mtp, restore_ms=restore,
                  other_ms=ms - sum(result["groups_ms"].values()),
                  weight_gb=float(perf.model_weight_size_gb),
                  activation_gb=float(perf.model_activation_size_gb),
                  kv_gb=float(perf.kv_cache_size_gb), peak_gb=float(perf.peak_memory_usage_gb),
                  available_gb=headroom, memory=mem, max_b=mem["max_b"], max_b95=mem["max_b95"],
                  feasible=mem["feasible"] and headroom >= 0,
                  feasible95=mem["feasible95"] and headroom >= 0)
    # Common units and names for consumers of graph_a3.py and graph_a5.py.
    result.update(peak_gib=result["peak_gb"], kv_gib=result["kv_gb"],
                  left_gib=headroom, weight_gib=result["weight_gb"],
                  activation_gib=result["activation_gb"], stage_ops=[result["ops"]],
                  total_gib=float(perf.total_device_memory_gb),
                  reserve_gib=float(perf.reserved_memory_gb))
    return result


if __name__ == "__main__":
    if len(sys.argv) != 9:
        raise SystemExit("Usage: graph_a5.py MODEL CASE TP PP DP B QUERY HISTORY")
    row = step(*sys.argv[1:3], *map(int, sys.argv[3:]))
    print(json.dumps(row, allow_nan=False, sort_keys=True))
