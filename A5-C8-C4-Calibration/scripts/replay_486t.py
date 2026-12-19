"""Reproduce native A5 C8 analytic events using the repository's existing runner."""

from collections import defaultdict
import json
import os
from pathlib import Path
import sys

# (query tokens, estimated end position, number of graph requests).
# P90 splits are inferred using the shared prefix, page counts and 1536 alignment.
POINTS = {
    **{f"p{s}": [(8192, s, 1)] for s in (8192, 16384, 24576, 32768, 40960)},
    "mixed0": [(512, 131072, 1), (7680, 127488, 1)],
    "mixed1": [(3072, 130560, 1), (4608, 121344, 1)],
    "mixed2": [(512, 131072, 1), (7680, 129024, 1)],
    "mixed3": [(1536, 130560, 1), (6144, 122880, 1)],
    "d16": [(3, 17047, 112)],
    "d128": [(3, 131676, 27)],
}


NOSTACK_POINTS = {
    **{key: value for key, value in POINTS.items() if key.startswith("p")},
    "prefix0": [(6144, 130560, 1)],
    "prefix1": [(512, 131072, 1), (7680, 124416, 1)],
    "prefix2": [(6144, 130560, 1), (1536, 118272, 1)],
    "prefix3": [(512, 131072, 1), (7680, 125952, 1)],
    "d16": [(3, 16974, 112)],
    "d128": [(3, 131679, 27)],
}


def run(phase, folder, nostack=False):
    import run_limit_sweeps as sim
    import compact_calib
    from tensor_cast.core.input_generator import RequestInfo, generate_inputs, generate_inputs_varlen

    os.environ["TENSOR_CAST_PLE_ELEM_BYTES"] = "1.03125"
    os.environ["TENSOR_CAST_PLE_DDR_GBPS"] = "80.0"
    # Keep the original limit-sweep recipe for the reference. The actual P
    # GBSA consumes restored BF16 pages; audit this in the physical model.
    os.environ["TENSOR_CAST_QSA_KV_BYTES"] = "1.03125"
    decode = phase == "D"
    config = Path(sim.__file__).resolve().parents[1] / "configs" / "Qwen4-35B-A3B"
    runner = sim.get_runner(str(config), "c8", 1, 1, 1, 1, 2 if decode else 0)
    result = {}
    points = NOSTACK_POINTS if nostack else POINTS
    for point, layout in points.items():
        if point.startswith("d") != decode:
            continue
        compact_calib.clear()
        calls = defaultdict(list)

        def observe(rt):
            for ev in rt.event_list:
                info = ev.op_invoke_info
                name = str(info.func).removeprefix("tensor_cast.").removesuffix(".default")
                if name.startswith(("qsa_", "linear_attn_", "grouped_matmul")):
                    x = info.args[0]
                    tokens = sum(y.shape[0] for y in x) if isinstance(x, list) else x.shape[0]
                    calls[f"{name}:{tokens}"].append(rt._event_duration_s(ev) * 1e6)

        requests = [
            RequestInfo(query_len=q, seq_len=s, concurrency=b, is_decode=decode) for q, s, b in layout
        ]
        runner.run_inference(
            requests=requests,
            generate_inputs_func=generate_inputs_varlen if len(layout) > 1 else generate_inputs,
            with_sampler=False,
            runtime_observer=observe,
        )
        record = {}
        for name, events in calls.items():
            n = 40 if name.startswith("grouped_matmul") else 30 if name.startswith("linear_attn_") else 10
            if len(events) >= n:
                record[name] = [n, sum(events[:n]) / n]
        total = sum(q * b for q, _, b in layout)
        for name, count in (
            ("qsa_sparse_attention", total),
            ("qsa_indexer", total),
            ("grouped_matmul_w4a8_mxfp", total * 8),
            ("grouped_matmul_w4a8_mxfp_swiglu_quant", total * 8),
        ):
            if f"{name}:{count}" not in record:
                raise ValueError((point, name, count, list(record)))
        print(point, record, flush=True)
        result[point] = dict(layout=layout, events=record)
    Path(folder).mkdir(parents=True, exist_ok=True)
    (Path(folder) / f"native_{phase}.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    if sys.argv[3:] not in ([], ["--nostack"]) or len(sys.argv) < 3 or sys.argv[1] not in ("P", "D"):
        raise SystemExit("Usage: python replay_486t.py P|D OUTPUT_DIR [--nostack]")
    run(sys.argv[1], sys.argv[2], "--nostack" in sys.argv[3:])
