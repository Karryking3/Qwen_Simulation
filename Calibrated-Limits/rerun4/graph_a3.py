"""Run one native A3 TensorCast analytical forward on CPU/Meta.

Use a dedicated A3 process. The compact MoE helper changes process-wide
TensorCast classes. Put MindStudio-Modeling on PYTHONPATH and set
SIMULATION_ROOT if this file is copied away from Qwen_Simulation.

    python graph_a3.py Q4 P1 1 2 1 1 7680 7680
    python graph_a3.py Q38 D1 2 1 4 42 4 16892

Times are milliseconds. step_ms is serial latency for a single batch.
stage_ms includes each sender's outgoing transfer once. max(stage_ms)
is an ideal steady-state interval only with enough independent batches.
The PP model does not schedule overlapping microbatches or model the
actual HC payload on a vLLM inter-stage link. Native HBM estimates are
for this step only, before allocator, slab, and queue-level corrections.
"""
from __future__ import annotations

import copy
import json
import math
import os
import sys
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path


DEVICE = "ATLAS_800_A3_752T_128G_DIE"
MODELS = {"Q4": ("Qwen4-35B-A3B", 2, 40), "Q38": ("Qwen3.8-Flash-Next", 8, 48)}
RESERVE_GIB = 6.4
NAMES = {
    "grouped_matmul_quant_int4_swiglu": "GMM1",
    "grouped_matmul_quant_int4": "GMM2",
    "qsa_sparse_attention": "QSA",
    "qsa_indexer": "Indexer",
    "linear_attn_chunk_gated_delta_rule": "GDN",
    "linear_attn_recurrent_gated_delta_rule": "GDN",
}


def _calibration_dir():
    root = Path(os.environ.get("SIMULATION_ROOT", Path(__file__).resolve().parents[2]))
    return root.resolve() / "A5-C8-C4-Calibration"


@lru_cache(maxsize=1)
def _install():
    scripts = _calibration_dir() / "scripts"
    if not (scripts / "short_calib.py").is_file():
        raise FileNotFoundError(f"Set SIMULATION_ROOT to Qwen_Simulation, missing {scripts}/short_calib.py")
    sys.path.insert(0, str(scripts))
    import short_calib
    import tensor_cast.core.model_builder as builder
    import tensor_cast.quantize_utils as qu
    import tensor_cast.transformers.transformations as tr
    from tensor_cast.core.quantization.config import create_linear_quant_config
    from tensor_cast.core.quantization.datatypes import QuantizeLinearAction as Q

    if getattr(tr, "_calib_quant_installed", False):
        raise RuntimeError("Run A3 and A5 calibration in separate Python processes")
    original = qu.quantize_linear_modules

    # Match the per-module W4A8/W8A8 recipe in A3-Qwen4-Calibration/replay.py.
    def mapped(root, cls, cfg, *args, **kwargs):
        if cfg and cls:
            cfg = copy.deepcopy(cfg)
            cfg.linear_configs = {"*.experts.*": create_linear_quant_config(Q.W4A8_DYNAMIC)}
            for pattern in (
                "*index_qk*", "*.self_attn.q_proj", "*.self_attn.k_proj",
                "*.self_attn.v_proj", "*.self_attn.o_proj", "*shared_expert.*_proj",
                "*linear_attn.in_proj_qkv", "*linear_attn.in_proj_z",
            ):
                cfg.linear_configs[pattern] = create_linear_quant_config(Q.W8A8_DYNAMIC)
            cfg.modules_to_not_convert = []
            if hasattr(cfg, "_cached_wildcard_configs"):
                del cfg._cached_wildcard_configs
        return original(root, cls, cfg, *args, **kwargs)

    # TensorCast slices layer_types per stage but ple_layer_ids are positions
    # in the global stack. Keeping [2] on every stage would duplicate PLE.
    make_stage = builder.build_stage_model_config

    def make_stage_with_local_ple(config, spec):
        local = make_stage(config, spec)
        ids = config.hf_config.get_text_config().ple_layer_ids
        local.hf_config.get_text_config().ple_layer_ids = [
            i - spec.layer_start for i in ids if spec.layer_start <= i < spec.layer_end
        ]
        return local

    builder.build_stage_model_config = make_stage_with_local_ple
    qu.quantize_linear_modules = tr.quantize_linear_modules = mapped
    short_calib.install("A3")


@contextmanager
def _native_environment():
    # No A5 MXFP KV width overrides. Use the actual cache dtype supplied
    # to the analytic kernel and BF16 PLE lookup with an explicit DDR link.
    settings = {"TENSOR_CAST_QSA_KV_BYTES": "", "TENSOR_CAST_PLE_ELEM_BYTES": "2",
                "TENSOR_CAST_PLE_DDR_GBPS": "80"}
    previous = {k: os.environ.get(k) for k in settings}
    os.environ.update(settings)
    try:
        yield
    finally:
        for k, v in previous.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


@lru_cache(maxsize=2)
def _runner(model, decode, tp, pp, dp):
    _install()
    from tensor_cast.core.model_runner import ModelRunner
    from tensor_cast.core.quantization.datatypes import QuantizeLinearAction as Q, QuantizeAttentionAction as A
    from tensor_cast.core.user_config import UserInputConfig

    folder, dies, layers = MODELS[model]
    path = _calibration_dir() / "configs" / folder
    text = json.loads((path / "config.json").read_text())["text_config"]
    if text["num_hidden_layers"] != layers or text["layer_types"] != (
        ["linear_attention"] * 3 + ["full_attention"]
    ) * (layers // 4):
        raise ValueError(f"Unexpected layer layout in {path}")
    return ModelRunner(UserInputConfig(
        device=DEVICE, model_id=str(path), language_model_only=True, do_compile=False,
        num_queries=1, query_len=1, context_length=0, reserved_memory_gb=RESERVE_GIB,
        world_size=dies, tp_size=tp, pp_size=pp, dp_size=dp, ep_size=tp * dp,
        moe_tp_size=1, moe_dp_size=1, enable_redundant_experts=False,
        quantize_linear_action=Q.W4A8_DYNAMIC,
        quantize_attention_action=A.INT8 if decode else A.DISABLED,
        num_mtp_tokens=3 if decode else 0,
    ))


def _summary(values):
    return dict(calls=len(values), ms=math.fsum(values))


def _read_stage(rt):
    found = {k: [] for k in set(NAMES.values())}
    ple, kv, gdn = [], set(), set()
    for ev in rt.event_list:
        info = ev.op_invoke_info
        name = str(info.func).removeprefix("tensor_cast.").removesuffix(".default")
        if name == "qwen4_ple_ddr_lookup":
            ple.append(float(rt._event_duration_s(ev)) * 1000)
        if name not in NAMES:
            continue
        key = NAMES[name]
        found[key].append(float(rt._event_duration_s(ev)) * 1000)
        if key == "QSA":
            kv.add(str(info.args[1].dtype))
        elif key == "GDN":
            gdn.add(name)
    if not any(found.values()):  # The PP communicator has its own runtime.
        return None
    return found, _summary(ple), sorted(kv), sorted(gdn)


def _report(metrics, captured, layers, pp, decode):
    serial = float(metrics.execution_time_s["analytic"]) * 1000
    if pp > 1:
        stages = metrics.stage_latency_breakdown
        if [r["stage_id"] for r in stages] != list(range(pp)):
            raise ValueError("Missing or unordered PP stages")
        times = [float(r["total_time_s"]["analytic"]) * 1000 for r in stages]
        links = [float(r["outgoing_comm_time_s"]["analytic"]) * 1000 for r in stages]
        ranges = [[r["layer_start"], r["layer_end"]] for r in stages]
    else:
        times, links, ranges = [serial], [0.0], [[0, layers]]
    if len(captured) != pp or not math.isclose(sum(times), serial, rel_tol=1e-8):
        raise ValueError(f"Invalid PP timing: {times}, total={serial}, compute stages={len(captured)}")

    # ModelRunner runs verification first, then one full-attention block per
    # proposal. Token shapes can coincide, so partition by layer call order.
    stage_ops, draft_ops = [], {}
    for i, (events, _, _, _) in enumerate(captured):
        a, z = ranges[i]
        full = z // 4 - a // 4
        expected = {"GMM1": z - a, "GMM2": z - a, "QSA": full, "Indexer": full, "GDN": z - a - full}
        main = {}
        for key, count in expected.items():
            values = events[key]
            extra = 3 if decode and i == pp - 1 and key != "GDN" else 0
            if len(values) != count + extra:
                raise ValueError(f"stage {i} {key} expected {count}+{extra} calls, got {len(values)}")
            main[key] = _summary(values[:count])
            if extra:
                draft_ops[key] = _summary(values[count:])
        stage_ops.append(main)
    ops = {key: {field: sum(s[key][field] for s in stage_ops) for field in ("calls", "ms")}
           for key in stage_ops[0]}
    if ops["GMM1"]["calls"] != layers:
        raise ValueError("Layer count mismatch")
    left = float(metrics.device_memory_available_gb)
    return dict(
        step_ms=serial, stage_ms=times, stage_link_ms=links, stage_layers=ranges,
        ops=ops, stage_ops=stage_ops, draft_ops=draft_ops,
        stage_ple=[s[1] for s in captured], stage_kv_dtype=[s[2] for s in captured],
        stage_gdn_kernel=[s[3] for s in captured],
        total_gib=float(metrics.total_device_memory_gb), reserve_gib=float(metrics.reserved_memory_gb),
        peak_gib=float(metrics.peak_memory_usage_gb), left_gib=left, feasible=left >= 0,
        weight_gib=float(metrics.model_weight_size_gb), kv_gib=float(metrics.kv_cache_size_gb),
        fixed_cache_gib=float(metrics.fixed_cache_size_gb), activation_gib=float(metrics.model_activation_size_gb),
        indexer_gib=float(metrics.indexer_cache_size_gb),
        ple_host_gib=float(metrics.ple_ngram_host_resident_size_gb),
        stage_memory_bytes=metrics.stage_memory_breakdown,
    )


def step(model, case, tp, pp, dp, b, query, history):
    """One uniform request group, b active requests per DP, before SLO or acceptance folding."""
    if model not in MODELS or case not in ("P1", "P2", "P3", "D1", "D2"):
        raise ValueError((model, case))
    if any(type(x) is not int for x in (tp, pp, dp, b, query, history)) or min(tp, pp, dp, b, query) < 1 or history < 0:
        raise ValueError("Expected positive integer sizes and a nonnegative history")
    _, dies, layers = MODELS[model]
    decode = case.startswith("D")
    if tp * pp * dp != dies or pp not in (1, 2, 4):
        raise ValueError(f"{model} requires TP*PP*DP={dies} and PP in 1,2,4")
    if decode and (pp != 1 or query != 4 or not history):
        raise ValueError("MTP3 decode requires PP1, query=4 and a nonempty history")
    with _native_environment():
        runner = _runner(model, decode, tp, pp, dp)
        import compact_calib
        from tensor_cast.core.input_generator import RequestInfo, generate_inputs

        compact_calib.clear()
        captured = []

        def observe(rt):
            record = _read_stage(rt)
            if record is not None:
                captured.append(record)

        request = RequestInfo(query_len=query, seq_len=history + query,
                              concurrency=b * dp, is_decode=decode)
        metrics = runner.run_inference(requests=[request], generate_inputs_func=generate_inputs,
                                       with_sampler=False, runtime_observer=observe)
        result = _report(metrics, captured, layers, pp, decode)
    return dict(model=model, case=case, tp=tp, pp=pp, dp=dp, ep=tp * dp, b=b, query=query,
                history=history, dies=dies, cards=dies // 2, mtp=3 if decode else 0, **result)


if __name__ == "__main__":
    if len(sys.argv) != 9:
        raise SystemExit("Usage: python graph_a3.py MODEL CASE TP PP DP B QUERY HISTORY")
    print(json.dumps(step(*sys.argv[1:3], *map(int, sys.argv[3:])), allow_nan=False))
