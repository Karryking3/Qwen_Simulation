"""Generate uncalibrated TensorCast references for the matched A3 graph ops."""

import copy
import json
import sys
from collections import defaultdict
from pathlib import Path


def run(mindstudio, simulation, decode):
    """Replay in a standalone process with the repository's compact MoE helper."""
    here = Path(__file__).resolve().parent
    calib = Path(simulation).resolve() / "A5-C8-C4-Calibration"
    sys.path[:0] = [str(Path(mindstudio).resolve()), str(calib / "scripts")]
    import compact_calib
    import short_calib
    import tensor_cast.quantize_utils as qu
    import tensor_cast.transformers.transformations as tr
    from tensor_cast.core.quantization.config import create_linear_quant_config
    from tensor_cast.core.user_config import UserInputConfig
    from tensor_cast.core.model_runner import ModelRunner
    from tensor_cast.core.input_generator import RequestInfo, generate_inputs
    from tensor_cast.core.quantization.datatypes import QuantizeLinearAction as Q, QuantizeAttentionAction as A

    original = qu.quantize_linear_modules

    def mapped(root, cls, cfg, *args, **kw):
        if cfg and cls:
            cfg = copy.deepcopy(cfg)
            cfg.linear_configs = {"*.experts.*": create_linear_quant_config(Q.W4A8_DYNAMIC)}
            for pattern in (
                "*index_qk*",
                "*.self_attn.q_proj",
                "*.self_attn.k_proj",
                "*.self_attn.v_proj",
                "*.self_attn.o_proj",
                "*shared_expert.*_proj",
                "*linear_attn.in_proj_qkv",
                "*linear_attn.in_proj_z",
            ):
                cfg.linear_configs[pattern] = create_linear_quant_config(Q.W8A8_DYNAMIC)
            cfg.modules_to_not_convert = []
            if hasattr(cfg, "_cached_wildcard_configs"):
                del cfg._cached_wildcard_configs
        return original(root, cls, cfg, *args, **kw)

    qu.quantize_linear_modules = tr.quantize_linear_modules = mapped
    short_calib.install("A3")

    dp = 2 if decode else 1
    cfg = UserInputConfig(
        device="ATLAS_800_A3_752T_128G_DIE",
        model_id=str(calib / "configs" / "Qwen4-35B-A3B"),
        num_queries=1,
        query_len=1,
        context_length=0,
        world_size=2,
        tp_size=1,
        dp_size=dp,
        ep_size=dp,
        pp_size=1 if decode else 2,
        moe_tp_size=1,
        moe_dp_size=1,
        enable_redundant_experts=False,
        quantize_linear_action=Q.W4A8_DYNAMIC,
        quantize_attention_action=A.INT8 if decode else A.DISABLED,
        num_mtp_tokens=3 if decode else 0,
        do_compile=False,
        language_model_only=True,
    )
    runner = ModelRunner(cfg)
    points = (
        [(4, 16896, 32), (4, 131584, 24)]
        if decode
        else [(7680, 15360, 1), (896, 16256, 1), (127, 16383, 1)] + [(7680, z, 1) for z in (46080, 53760, 61440)]
    )
    output = []
    for q, seq, b in points:
        compact_calib.clear()
        data = defaultdict(list)

        def obs(rt):
            for ev in rt.event_list:
                info = ev.op_invoke_info
                name = str(info.func).replace("tensor_cast.", "").replace(".default", "")
                if name.startswith(("qsa_", "linear_attn_", "grouped_matmul", "linear_quant")):
                    x = info.args[0]
                    tokens = sum(z.shape[0] for z in x) if isinstance(x, list) else x.shape[0]
                    data[f"{name}:{tokens}"].append(rt._event_duration_s(ev) * 1e6)

        req = RequestInfo(query_len=q, seq_len=seq, concurrency=b * dp, is_decode=decode)
        runner.run_inference(
            requests=[req], generate_inputs_func=generate_inputs, with_sampler=False, runtime_observer=obs
        )
        row = {}
        for k, v in data.items():
            count = 40 if k.startswith("grouped_matmul") else 30 if k.startswith("linear_attn") else 10
            if len(v) < count:
                raise ValueError(f"Incomplete graph for {k}")
            row[k] = [count, sum(v[:count]) / count]
        print(seq, b, row, flush=True)
        output.append(dict(q=q, seq=seq, batch=b, events=row))
    (here / ("baseline_D.json" if decode else "baseline_P.json")).write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[3] not in ("P", "D"):
        raise SystemExit("Usage: python replay.py MINDSTUDIO SIMULATION P|D")
    run(sys.argv[1], sys.argv[2], sys.argv[3] == "D")
