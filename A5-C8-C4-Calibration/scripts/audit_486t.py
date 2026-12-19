"""Calibrate Qwen4 W4A8C8 against the five 32-core A5 exports, offline."""

from collections import defaultdict
import argparse
import csv
import json
from pathlib import Path
from statistics import mean, median
import sys

from zipfile import ZipFile

from replay_486t import NOSTACK_POINTS, POINTS
from stack_486t import attribution, client_gap, timing
from verify_486t import CASES, archive_path, load, require

HERE = Path(__file__).resolve().parent
if (HERE.parent / "patches" / "a5_qwen_calibration.py").is_file():
    sys.path.insert(0, str(HERE.parent / "patches"))
from a5_qwen_calibration import (  # noqa: E402
    PROFILE_486T,
    bounds_486t,
    calibration_key_486t,
    predict_486t_us,
    qwen4_486t_work,
)

NAMED = {
    "TextGatedResidual": "HC",
    "GenericBlockSparseAttention": "QSA",
    "QuantLightningIndexerV2": "IndexScore",
    "ChunkGatedDeltaRuleFwd": "GDN",
    "gdn_recoverssm_verify_chunked_kernel": "GDN",
    "gdn_recoverssm_state_commit_kernel": "GDN_commit",
}
MX8 = {
    (2048, 12288): "GDN_in",
    (2048, 9216): "QKV",
    (2048, 640): "Index_proj",
    (4096, 2048): "QSA_out",
    (2048, 1024): "Shared_up",
    (512, 2048): "Shared_down",
}
BF16 = {(4096, 2048): "GDN_out", (2048, 256): "Router"}
COUNTS = {
    "QSA": 10,
    "IndexScore": 10,
    "QKV": 10,
    "QSA_out": 10,
    "Index_proj": 10,
    "HC": 80,
    "GDN": 30,
    "GDN_in": 30,
    "GDN_out": 30,
    "GDN_commit": 3,
}
AUX = {
    "_restore_pages",
    "_scatter_current",
    "UnionSparseGen",
    "_hc_combine_final_rowpair_kernel",
    "_gather_ssm_states_kernel",
    "_scatter_ssm_states_kernel",
    "_store_qsa_mxfp8_kv_kernel",
}
EVENTS = {
    "grouped_matmul_w4a8_mxfp_swiglu_quant": "GMM1+SwiGLU",
    "grouped_matmul_w4a8_mxfp": "GMM2",
    "linear_attn_chunk_gated_delta_rule": "GDN",
    "linear_attn_recurrent_gated_delta_rule": "GDN+commit/10",
    "qsa_sparse_attention": "QSA",
    "qsa_indexer": "IndexScore",
}
# Reserve intermediate P128 lengths, another capture at 16K and later steps.
TRAIN = {"p16": {0, 1}, "p128": {3}, "p90": {0, 1}, "d16": {0, 1}, "d128": {0, 1}}


def shape(x, field="Input Shapes"):
    return x[field].strip('"').split(";")


def dims(x, field="Input Shapes"):
    return tuple(map(int, shape(x, field)[0].split(",")))


def duration(x):
    return float(x["Duration(us)"])


def identify(block, meta, step):
    case = meta["case"]
    decode = case.startswith("d")
    nostack = not meta["with_stack"]
    points = NOSTACK_POINTS if nostack else POINTS
    (marker,) = [x for x in block if x["Type"] == "_prepare_pos_seq_lens_kernel"]
    active, offsets, _ = map(int, shape(marker))
    graph = offsets - 1
    gbsa = next(x for x in block if x["Type"] == "GenericBlockSparseAttention")
    tokens = dims(gbsa)[0]
    pages = None
    if decode:
        point = case
        require(meta["seq_est"] == points[point][0][1] and active == meta["concurrency"], "D window")
    else:
        pages = int(shape(gbsa)[1].split(",")[0])
        prefix = "prefix" if nostack else "mixed"
        point = f"{prefix}{step}" if case == "p90" else f"p{pages * 128}"
        layout = points[point]
        shared = int(meta["nt"] * meta["prefix_hit"])
        history = sum((end - q) * n for q, end, n in layout) - (graph - 1) * shared
        require(pages * 128 == history + tokens, ("page mismatch", point))
        restored = [shape(x)[:2] for x in block if x["Type"] == "_restore_pages"]
        expected = [[str(pages), str(history // 128)]] * 11 if history else []
        require(restored == expected, ("prior page mismatch", point))
    layout = tuple(points[point])
    require(tokens == sum(q * n for q, end, n in layout) and graph == sum(n for q, end, n in layout), point)
    ctx = dict(decode=decode, active_batch=active, commit_tokens=meta["commit_tokens"] or 1.0)
    split = "train" if step in TRAIN[case] else "length" if case == "p128" and step else "repeat"
    if nostack and case == "p90":
        # A distinct single-request chunk and one sample per packed row count.
        split = "train" if step < 3 else "packed"
    if nostack and decode:
        split = ("startup", "train", "repeat", "repeat")[step]
    base = dict(case=case, step=step, point=point, split=split)
    info = dict(
        **base,
        active=active,
        graph=graph,
        graph_tokens=tokens,
        kv_pages=pages,
        layout_q_end_count=json.dumps(layout),
        commit_tokens=meta["commit_tokens"],
    )
    return layout, ctx, info, base


def calls(block, nt, decode):
    groups = defaultdict(list)
    for x in block:
        kind = x["Type"]
        op = NAMED.get(kind)
        if kind in ("GroupedMatmul", "MatMulV3", "QuantBatchMatmulV3", "SwigluGroupQuant"):
            if shape(x)[0] == "N/A":
                continue
            a, b = dims(x), dims(x, "Output Shapes")
            if len(a) != 2 or len(b) != 2:
                continue
            m, k = a
            n = b[-1]
            if kind == "GroupedMatmul":
                op = {(2048, 1024): "GMM1", (512, 2048): "GMM2"}.get((k, n))
            elif kind == "SwigluGroupQuant" and (m, k, n) == (8 * nt, 1024, 512):
                op = "RoutedSwiGLU"
            elif m == nt:
                op = (MX8 if kind == "QuantBatchMatmulV3" else BF16).get((k, n))
        if op is not None:
            groups[op].append(x)
    if decode:
        (main_id,) = {x["Model ID"] for x in groups["IndexScore"]}
        draft_ids = [x["Model ID"] for x in groups["QSA"][10:]]
        require(len(set([main_id, *draft_ids])) == 3, "decode graph roles")
        for name, n in (("QSA", 10), ("GMM1", 40), ("GMM2", 40)):
            require([x["Model ID"] for x in groups[name]] == [main_id] * n + draft_ids, name)
    expected = 42 if decode else 41
    require(
        len(groups["GMM1"]) == len(groups["GMM2"]) == expected and len(groups["QSA"]) == expected - 30,
        "draft count",
    )
    require(len(groups["IndexScore"]) == 10 and len(groups["GDN"]) == 30, "hybrid layout")
    for op, all_calls in groups.items():
        n = COUNTS.get(op, 40)
        main = all_calls[:n]
        require(len(main) == n, (op, len(main)))
        for row in main:
            types = row["Input Data Types"].split(";")
            out = row["Output Data Types"].split(";")[0]
            if op == "QSA":
                require(
                    dims(row) == (nt, 16, 256)
                    and types[:3] == ["DT_FLOAT8_E4M3FN" if decode else "DT_BF16"] * 3
                    and out == "DT_BF16",
                    op,
                )
            if op == "IndexScore":
                require(
                    dims(row) == (nt, 4, 128)
                    and dims(row, "Output Shapes") == (nt, 1, 512)
                    and types[:5] == ["DT_FLOAT8_E4M3FN"] * 2 + ["FLOAT"] * 3
                    and out == "INT32",
                    op,
                )
            if op.startswith("GMM"):
                require(
                    dims(row)[0] == 8 * nt
                    and types[:2] == ["DT_FLOAT8_E4M3FN", "DT_FLOAT4_E2M1"]
                    and out == "DT_BF16",
                    op,
                )
            if op == "HC":
                require(dims(row)[-2:] == (nt, 8192) and types[0] == "DT_BF16", op)
            if op in MX8.values():
                require(types[:2] == ["DT_FLOAT8_E4M3FN"] * 2 and out == "DT_BF16", op)
            if op in BF16.values():
                require(types[0] == "DT_BF16", op)
            if op == "RoutedSwiGLU":
                require(out == "DT_FLOAT8_E4M3FN", op)
        yield op, main


def summarize(rows):
    vals = sorted(map(duration, rows))
    require(vals[0] > 0, "nonpositive call")
    metrics = {}
    for k in ("aic_mac_time(us)", "aiv_vec_time(us)", "aic_mte2_time(us)"):
        valid = [float(x[k]) for x in rows if x[k] not in ("", "N/A")]
        metrics[k] = median(valid) if len(valid) == len(rows) else None
    return dict(
        calls=len(vals),
        actual_us=median(vals),
        mean_us=mean(vals),
        p90_us=vals[(len(vals) * 9 - 1) // 10],
        max_us=max(vals),
        **metrics,
    )


def device_blocks(meta, rows):
    """Include preparation through final Index. Do not charge gaps between steps."""
    marks = [i for i, x in enumerate(rows) if x["Type"] == "_prepare_pos_seq_lens_kernel"]
    require(len(marks) == (3 if meta["case"] == "p16" else 4), "capture changed")
    starts = [0]
    for prev, marker in zip(marks, marks[1:]):
        tail = next(i for i in range(marker - 1, prev, -1) if rows[i]["Type"] == "Index")
        starts.append(tail + 1)
    for i, j in zip(starts, [*starts[1:], len(rows)]):
        first = rows[i]["Type"]
        decode = meta["case"].startswith("d")
        require(
            first == "_expand_idx_mapping_kernel"
            if decode
            else first in ("ZerosLike", "_zero_kv_blocks_kernel"),
            first,
        )
        require(rows[j - 1]["Type"] == "Index", "incomplete step")
        yield rows[i:j]


def interval_ms(block):
    # Use a union, since simultaneous streams can double count elapsed time.
    origin = end = float(block[0]["Start Time(us)"])
    gap = 0
    for row in block:
        start = float(row["Start Time(us)"])
        gap += max(0, start - end)
        end = max(end, start + duration(row))
    return dict(span_ms=(end - origin) / 1000, busy_ms=(end - origin - gap) / 1000, gap_ms=gap / 1000)


def extract(captures):
    steps = []
    tables = defaultdict(list)
    for meta, rows in captures:
        tables["captures"].append(meta)
        for step, block in enumerate(device_blocks(meta, rows)):
            layout, ctx, info, base = identify(block, meta, step)
            key, position = calibration_key_486t(layout, ctx["decode"], ctx["active_batch"])
            work = qwen4_486t_work(layout, **ctx)
            measured = {}
            for op, rows_op in calls(block, info["graph_tokens"], ctx["decode"]):
                w = work[op]
                data = summarize(rows_op)
                actual = data["actual_us"]
                limits = bounds_486t(w)
                measured[op] = dict(
                    **base,
                    op=op,
                    **data,
                    precision=w.precision,
                    flops=w.flops,
                    payload_bytes=w.payload,
                    **limits,
                    roof_pct=100 * limits["roof_us"] / actual,
                    compute_pct=100 * limits["compute_us"] / actual,
                    payload_pct=100 * limits["payload_us"] / actual,
                    alternate_io_pct=100 * limits["alternate_io_us"] / actual,
                    decimal_4TB_io_us=w.payload / 4e6,
                )
            require(work.keys() == measured.keys(), work.keys() ^ measured.keys())
            for name in sorted(AUX):
                group = [x for x in block if x["Type"] == name]
                if group:
                    tables["auxiliary"].append(dict(**base, op=name, **summarize(group)))
            info.update(kernel_sum_ms=sum(map(duration, block)) / 1000, **interval_ms(block))
            tables["workloads"].append(info)
            steps.append((base, layout, ctx, key, position, measured))
    return steps, tables


def compare_captures(directory, captures, tables):
    """Require identical main kernel shapes. Sequence estimates can still differ."""
    fields = ("Type", "Input Shapes", "Output Shapes", "Input Data Types", "Output Data Types")
    for meta, rows in captures:
        case = meta["case"]
        if case == "p90":
            # Both the chunk count and the logical lengths have changed.
            continue
        old, old_rows = load(directory, case)
        for k in ("torch_npu", "cann", "nt", "concurrency", "prefix_hit", "metrics", "mhz"):
            require(meta[k] == old[k], (case, k))
        with ZipFile(archive_path(directory, case, False)) as archive:
            tables["stack_attribution"].extend(attribution(archive, old_rows, case))
            if case.startswith("d"):
                tables["client_gaps"].append(client_gap(archive, case, True))
        blocks = zip(device_blocks(old, old_rows), device_blocks(meta, rows), strict=True)
        for step, (prev, curr) in enumerate(blocks):
            layouts = []
            groups = []
            for data, block in ((old, prev), (meta, curr)):
                layout, ctx, info, _ = identify(block, data, step)
                layouts.append(layout)
                groups.append(dict(calls(block, info["graph_tokens"], ctx["decode"])))
            before, after = groups
            require(before.keys() == after.keys(), case)
            if not case.startswith("d"):
                require(layouts[0] == layouts[1], "prefill mismatch")
            base = dict(case=case, step=step)
            pair = dict(
                **base,
                stack_sha256=old["sha256"],
                stack_layout=json.dumps(layouts[0]),
                nostack_layout=json.dumps(layouts[1]),
            )
            for mode, block in (("stack", prev), ("nostack", curr)):
                pair.update({f"{mode}_{k}": v for k, v in interval_ms(block).items()})
            tables["paired_steps"].append(pair)
            for op in sorted(before):
                for a, b in zip(before[op], after[op], strict=True):
                    require(all(a[k] == b[k] for k in fields), (case, step, op, "different IO"))
                t0, t1 = [median(map(duration, g[op])) for g in groups]
                tables["paired_operators"].append(
                    dict(
                        **base,
                        op=op,
                        calls=len(before[op]),
                        stack_us=t0,
                        nostack_us=t1,
                        delta_pct=100 * (t1 / t0 - 1),
                    )
                )


def calibrate(steps):
    ratios = defaultdict(list)
    for base, layout, ctx, key, position, ops in steps:
        if base["split"] != "train":
            continue
        for op, row in ops.items():
            ratios[key, position, op].append(row["roof_us"] / row["actual_us"])
    profile = dict(id=PROFILE_486T, anchors={})
    for (key, pos, op), values in ratios.items():
        if all(0 < v <= 1 for v in values):
            profile["anchors"].setdefault(key, {}).setdefault(str(pos), {})[op] = median(values)
    return profile


def reference(folder, points):
    result = {}
    for phase in "PD":
        for point, entry in json.loads((folder / f"native_{phase}.json").read_text(encoding="utf8")).items():
            require([tuple(t) for t in entry["layout"]] == points[point], "incompatible baseline")
            baseline = {}
            tokens = sum(q * b for q, s, b in points[point])
            for name, (count, us) in entry["events"].items():
                func, dim = name.split(":")
                if func not in EVENTS:
                    continue
                op = EVENTS[func]
                if op.startswith("GMM"):
                    require(int(dim) == tokens * 8 and count == 40, name)
                elif op.startswith("GDN"):
                    require(count == 30, name)
                else:
                    require(int(dim) == tokens and count == 10, name)
                require(op not in baseline, op)
                baseline[op] = us
            require(len(baseline) == 5, point)
            result[point] = baseline
    return result


def compare(steps, profile, baseline, tables):
    for base, layout, ctx, key, pos, rows in steps:
        predicted = predict_486t_us(profile, layout, **ctx)
        for op, r in rows.items():
            forecast = predicted.get(op)
            tables["operators"].append(
                dict(
                    **r,
                    calibrated_us=forecast,
                    error_pct=100 * (forecast / r["actual_us"] - 1) if forecast else None,
                    exceeds_peak=r["roof_pct"] > 100,
                )
            )
        actual = {op: r["actual_us"] for op, r in rows.items()}
        # The native graph fuses GMM1 with SwiGLU and includes recurrent
        # state writes in GDN. Compare matching scopes, never add host gaps.
        for vals in (actual, predicted):
            if "GMM1" in vals and "RoutedSwiGLU" in vals:
                vals["GMM1+SwiGLU"] = vals["GMM1"] + vals["RoutedSwiGLU"]
            if "GDN_commit" in vals and "GDN" in vals:
                vals["GDN+commit/10"] = vals["GDN"] + vals["GDN_commit"] / 10
        for op, sim in baseline[base["point"]].items():
            measured = actual[op]
            forecast = predicted.get(op)
            tables["comparison"].append(
                dict(
                    **base,
                    op=op,
                    actual_us=measured,
                    native_us=sim,
                    calibrated_us=forecast,
                    native_error_pct=100 * (sim / measured - 1),
                    error_pct=100 * (forecast / measured - 1) if forecast else None,
                )
            )
    checks = [
        r
        for r in tables["comparison"]
        if r["split"] not in ("train", "startup") and r["error_pct"] is not None
    ]
    for phase in ("P", "D", "all"):
        part = [r for r in checks if phase == "all" or r["case"][0].upper() == phase]
        for op in ["all", *sorted({x["op"] for x in part})]:
            g = [r for r in part if op == "all" or r["op"] == op]
            tables["validation"].append(
                dict(
                    phase=phase,
                    op=op,
                    samples=len(g),
                    native_mape_pct=mean(abs(r["native_error_pct"]) for r in g),
                    calibrated_mape_pct=mean(abs(r["error_pct"]) for r in g),
                    max_ape_pct=max(abs(r["error_pct"]) for r in g),
                )
            )


def write(folder, tables, profile):
    folder.mkdir(exist_ok=True, parents=True)
    for name, rows in tables.items():
        with (folder / (name + ".csv")).open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()})
    (folder / "profile.json").write_text(
        json.dumps(profile, indent=2, sort_keys=True) + "\n", encoding="utf8"
    )
    print({k: len(v) for k, v in tables.items()})
    for row in tables["validation"]:
        if row["op"] == "all":
            print(row)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--native", type=Path)
    parser.add_argument("--nostack", action="store_true", help="Use the five Qwen4-nostack captures")
    parser.add_argument(
        "--paired", action="store_true", help="Also check same-shape calls against Qwen4-5case"
    )
    args = parser.parse_args(argv)
    if args.paired and not args.nostack:
        parser.error("--paired requires --nostack")
    default = HERE.parent / "data" / ("486t_nostack" if args.nostack else "486t")
    captures = [load(args.archives, c, nostack=args.nostack) for c in CASES]
    steps, tables = extract(captures)
    for meta, rows in captures:
        case = meta["case"]
        with ZipFile(archive_path(args.archives, case, args.nostack)) as archive:
            if not args.nostack:
                tables["stack_attribution"].extend(attribution(archive, rows, case))
            if case.startswith("d"):
                tables["timing_check"].extend(timing(archive, case))
                if args.paired:
                    tables["client_gaps"].append(client_gap(archive, case, False))
    profile = calibrate(steps)
    profile.update(
        scope="Device-kernel diagnostics only. Not qualified for service latency or capacity.",
        with_stack=not args.nostack,
        profiler_level="Level1",
        unprofiled_kernel_validation=False,
    )
    profile["commit_tokens"] = {}
    for base, layout, ctx, key, pos, _ in steps:
        if base["split"] != "train":
            continue
        if ctx["decode"]:
            profile["commit_tokens"].setdefault(key, {})[str(pos)] = ctx["commit_tokens"]
        if key == "P90/packed" and args.nostack:
            queries = sorted(q for q, _, _ in layout)
            profile.setdefault("packed_queries", {}).setdefault(str(pos), []).append(queries)
    if args.nostack:
        profile.update(with_modules=False, metrics="ACL_AICORE_PIPE_UTILIZATION", capture="Qwen4-nostack")
    points = NOSTACK_POINTS if args.nostack else POINTS
    compare(steps, profile, reference(args.native or default, points), tables)
    if args.paired:
        compare_captures(args.archives, captures, tables)
    write(args.output or default, tables, profile)


if __name__ == "__main__":
    main()
