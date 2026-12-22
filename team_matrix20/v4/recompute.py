#!/usr/bin/env python3
"""Rebuild the local matrix, with distinct profiling and service scopes."""
import ast
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
TEAM = "team_matrix20"
UTIL = "Calibrated-Limits/review4_11/utilization"
DATA = f"{UTIL}/data"
A5 = "A5-C8-C4-Calibration"
NEW = f"{A5}/efficiency_128k"
REV = f"{NEW}/team_top16/rev5"
ISSUE = f"{NEW}/issue13/input"
KEYS = ("model", "hw", "case")
NAME_CLASSES = ("来源表直接列名", "同源唯一映射或分核组合", "缺原名")
CASES = {"P 16K": "P1", "P 128K": "P2", "P 128K PC90": "P3",
         "D 16K": "D1", "D 128K": "D2"}
MODELS = {"Qwen4-35B-A3B": "Q4", "Qwen3.8-Flash-Next": "Q38"}


def read(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write(name, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with (OUT / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fields)
        writer.writeheader()
        writer.writerows(rows)


def key(row):
    return tuple(row[k] for k in KEYS)


def historical_key(row):
    return MODELS[row["模型"]], row["平台"], CASES[row["场景"]]


def source_types():
    # Invert only unambiguous entries from the archive extractor.
    path = ROOT / "Calibrated-Limits/rerun4_9/extract_aux49.py"
    tree = ast.parse(path.read_text())
    mapping = next(ast.literal_eval(node.value) for node in tree.body
                   if isinstance(node, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "TYPES" for t in node.targets))
    by_alias = defaultdict(list)
    for original, alias in mapping.items():
        by_alias[alias].append(original)
    return {alias: names[0] for alias, names in by_alias.items() if len(names) == 1}


A3_STEPS = "A3-Qwen4-Calibration/results/steps.csv"
A3_EXTRACT = "A3-Qwen4-Calibration/extract.py"


def a3_types(decode):
    tree = ast.parse((ROOT / A3_EXTRACT).read_text())
    names = {"BASE", "QUANT", "GDN"}
    maps = {t.id: ast.literal_eval(node.value) for node in tree.body
            if isinstance(node, ast.Assign) for t in node.targets
            if isinstance(t, ast.Name) and t.id in names}
    return {**maps["BASE"], **dict.fromkeys(maps["QUANT"].values(), "QuantBatchMatmulV3"),
            "GDN": " + ".join(maps["GDN"][decode]),
            "GDN_commit": "_commit_gdn_state_kernel"}


MAT_SOURCE = "Calibrated-Limits/rerun4_9/extract_mat49.py:34"
AUDIT_SOURCE = f"{A5}/scripts/audit_486t.py:28"
MATRIX_TYPES = {
    **dict.fromkeys(("GMM1", "GMM2"), "GroupedMatmul"),
    **dict.fromkeys(("GDN_in", "QKV", "Index_proj", "QSA_out", "Shared_up", "Shared_down"),
                    "QuantBatchMatmulV3"),
    **dict.fromkeys(("GDN_out", "Router", "GDN_gate", "shared_gate", "PLE"), "MatMulV3"),
    "HC": "TextGatedResidual",
}
PACKED_TYPES = {
    "QSA": "GenericBlockSparseAttention", "GDN": "ChunkGatedDeltaRuleFwd",
    "IndexScore": "QuantLightningIndexerV2", "RoutedSwiGLU": "SwigluGroupQuant",
}


def map_original(row, name, mapping, provenance):
    if name in mapping:
        row.update(op_type=mapping[name], op_type_source=provenance)


def module(position):
    if position.startswith("GDN"):
        return "GDN"
    if position.startswith(("QSA", "QKV", "Index")):
        return "QSA"
    if position.startswith(("GMM", "Shared", "Router", "shared_")):
        return "MoE"
    return ""


def rates(row, flops, size, peak, bw):
    row.update(model_flops_per_call=flops or "", model_hbm_bytes_per_call=size or "",
               peak_tops=peak or "", hbm_tib_s=bw)
    for prefix, time in (("actual", row["actual_us"]), ("target", row["target_us"])):
        row[f"{prefix}_mfu_pct"] = 100 * flops / (peak * 1e6 * time) if peak and flops else ""
        row[f"{prefix}_mbu_pct"] = 100 * size * 1e6 / (bw * 2**40 * time) if size else ""


def frozen(position, us, path, basis, **fields):
    return dict(module=module(position), position=position, op_type="", actual_us=us,
                target_us=us, source=path, timing_kind="历史实测计时",
                ranking_basis=basis, target_basis="冻结：缺可匹配的核型、工作量或完整流水依据",
                **fields)


def raw_a3(case):
    phase = case[0]
    name = "a3_calls_p.csv" if phase == "P" else "a3_calls_d0.csv"
    path = f"{ISSUE}/{name}"
    spec = {r["spec"]: r for r in read(f"{ISSUE}/a3_spec.csv")}
    groups = defaultdict(list)
    seen = set()
    step = "2" if phase == "P" else "1"
    for r in read(path):
        if (r["rank"], r["step"], r["role"]) != ("0", step, "main"):
            continue
        ident = r["run_id"], r["rank"], r["step"], r["call_id"]
        assert ident not in seen
        seen.add(ident)
        groups[r["module"], r["spec"]].append(r)
    for (mod, index), calls in groups.items():
        s = spec[index]
        elapsed = [(int(c["end_ns"]) - int(c["start_ns"])) / 1000 for c in calls]
        floor = mean(max(int(c[k]) for k in
                         ("mac_ns", "vec_ns", "c_mte1_ns", "c_mte2_ns", "v_mte2_ns", "v_mte3_ns"))
                     / 1000 for c in calls)
        position = f"{mod} / spec {index} / layers " + ",".join(dict.fromkeys(c["layer"] for c in calls))
        row = frozen(position, mean(elapsed), f"{path} + a3_spec.csv + a3_windows.csv",
                     f"issue13 主干选定切片累计；rank0 step{step}；按模块及 spec 分桶",
                     calls=len(calls), actual_sum_us=sum(elapsed), rank_score_us=sum(elapsed),
                     shape=s["input_shapes"], output_shape=s["output_shapes"], dtype=s["input_dtype"],
                     output_dtype=s["output_dtype"], pipeline_floor_us=floor, kernel_type=s["task_type"])
        row.update(module=mod, op_type=s["op_type"], op_type_source=f"{ISSUE}/a3_spec.csv",
                   evidence_grade="A3 独立原始调用累计")
        if s["task_type"] in {"AIV", "MIX_AIV"} and all(int(c["mac_ns"]) == 0 for c in calls):
            target = mean(min(t, max(t / 1.5, *(int(c[k]) / 1000 for k in
                          ("c_mte1_ns", "c_mte2_ns", "v_mte2_ns", "v_mte3_ns"))))
                          for t, c in zip(elapsed, calls))
            row.update(target_us=target, target_basis="纯 Vector：1.5 倍上限，保留可见搬运下限")
        row["target_sum_us"] = row["target_us"] * len(calls)
        yield row


def archive_pairs(group, pairs, types):
    candidates = {}
    for line, r in pairs:
        op = r["op"]
        if key(r) != group or "draft_" in op or op == "Head" or not r["measured_us"]:
            continue
        us = float(r["measured_us"])
        row = frozen(op, us, f"{r['path']}:{line} ({r['source']})",
                     "同场景每位置取测得单次中位数最大的形状桶，按单次 μs 排序",
                     shape=r["shape"], dtype=r["dtype"], records=r["records"], rank_score_us=us,
                     evidence_detail=f"{r['comparison']}；{r['notes']}")
        if r["path"].endswith("/auxiliary.csv") and r["source"] != "A3_aux" and group[1] == "A5":
            map_original(row, op, types, "Calibrated-Limits/rerun4_9/extract_aux49.py:23")
            if row["op_type"]:
                row["evidence_detail"] += "；原名由 extract_aux49.py 的唯一反向映射核对"
        if group[1] == "A5" and r["source"] == "A5_aux" and " " in r["shape"]:
            # build.py encodes the same-source component aliases in shape.
            _, aliases = r["shape"].split(maxsplit=1)
            parts = aliases.split("+")
            if all(part in types for part in parts):
                row.update(op_type=" + ".join(types[part] for part in parts),
                           op_type_source=f"{UTIL}/build.py:331 + "
                                          "Calibrated-Limits/rerun4_9/extract_aux49.py:23")
        if group[1] == "A5" and r["source"] == "matrix_a5":
            map_original(row, op, MATRIX_TYPES, MAT_SOURCE)
        if group[1] == "A5" and r["source"] == "A5_cycles":
            attention_types = {"QSA": "GenericBlockSparseAttention", "Indexer": "QuantLightningIndexerV2",
                               "GDN": "RecurrentGatedDeltaRule" if group[2][0] == "D"
                               else "ChunkGatedDeltaRuleFwd"}
            map_original(row, op, attention_types, "Calibrated-Limits/rerun4_8/kernels.py:261")
        row["evidence_grade"] = ("分核合计" if "分核" in r["comparison"] else
                                 "跨层分摊／上下文估计" if r["source"] == "A5_cycles" else
                                 "归档形状桶单次代表计时")
        number = lambda field: float(r[field] or 0)
        rates(row, number("measured_cube_flops"), number("measured_hbm_bytes"),
              number("peak_tops"), number("hbm_tib_s"))
        # An identified matrix-only projection can use same-shape work and HBM
        # on P. Gates, routed GMM, HC and other mixed positions stay frozen.
        if (group[2].startswith("P") and op in {"GDN_in", "GDN_out", "QKV", "QSA_out", "Index_proj"}
                and r["comparison"] == "矩阵" and r["measured_vec_pct"] == ""
                and all(number(k) for k in ("measured_cube_flops", "measured_hbm_bytes",
                                             "peak_tops", "hbm_tib_s"))):
            compute = number("measured_cube_flops") / (number("peak_tops") * 1e6 * .75)
            memory = number("measured_hbm_bytes") * 1e6 / (number("hbm_tib_s") * 2**40 * .8)
            row.update(target_us=min(us, max(compute, memory)),
                       target_basis="独立矩阵投影屋顶估算；P Cube 75%、HBM 80%；目标上限为原计时")
            rates(row, number("measured_cube_flops"), number("measured_hbm_bytes"),
                  number("peak_tops"), number("hbm_tib_s"))
        alias_key = (r["path"], op)
        if alias_key not in candidates or us > candidates[alias_key]["actual_us"]:
            candidates[alias_key] = row
    # Auxiliary detail and aggregate pair rows can overlap. Use auxiliary
    # rows only for scenarios with no standalone aggregate auxiliary rows.
    has_aggregate = any(op.startswith("aux_") for _, op in candidates)
    return [row for (path, _), row in candidates.items()
            if not has_aggregate or path.endswith("/pairs.csv")]


def rev5(phase):
    path = f"{REV}/{phase}_top16.csv"
    precisions = defaultdict(set)
    for entry in read(f"{ISSUE}/operators.csv"):
        if entry["case"] == f"{phase.lower()}128":
            precisions[entry["op"]].add(entry["precision"])
    for r in read(path):
        us, target = float(r["mean_us"]), float(r["target_us"])
        flops = float(r["flops_per_call"] or 0)
        size = float(r["hbm_model_bytes_per_call"] or 0)
        precision = precisions.get(r["position"], set())
        peak = 0
        if r["mfu_pct"] and flops and len(precision) == 1:
            peak = {"FP8": 865, "BF16": 432}.get(next(iter(precision)), 0)
        row = dict(module=r["module"], position=r["position"], op_type=r["op_type"],
                   actual_us=us, target_us=target, source=f'{path}:{int(r["rank"]) + 1}; {r["source"]}',
                   shape=r["input_shapes"], output_shape=r["output_shapes"], dtype=r["input_dtype"],
                   output_dtype=r["output_dtype"], calls=r["calls"], actual_sum_us=r["sum_us"],
                   target_sum_us=r["target_sum_us"], rank_score_us=r["sum_us"],
                   timing_kind="rev5 验收汇总，保留逐项来源", ranking_basis="rev5 主干累计排序",
                   target_basis=r["target_policy"], evidence_detail=r["limitation"],
                   pipeline_floor_us=r["pipeline_max_us"], logical_bytes_per_call=r["logical_bytes_per_call"])
        rates(row, flops, size, peak, 4)
        row.update(rev5_reference_actual_mfu_pct=r["mfu_pct"],
                   rev5_reference_actual_mbu_pct=r["mbu_model_pct"],
                   evidence_grade="rev5 主干实采及同源归档汇总",
                   peak_source=f"{ISSUE}/operators.csv precision + rev5/simulate_top16.py" if peak else "")
        yield row


def raw_archive(group):
    _, hw, case = group
    a3 = hw == "A3"
    if a3:
        path = "Calibrated-Limits/a3_752t/operators.csv"
        name = {"P1": "P16", "D1": "D16"}[case]
        select = lambda r: r["rank"] == "0" and r["split"] == "train" and (
            case != "P1" or (r["q"], r["seq_est"]) == ("7680", "15360"))
    else:
        path = f"{A5}/data/486t/operators.csv"
        name = {"P1": "p16", "P3": "p90"}[case]
        select = lambda r: r["step"] == "0"
    if a3:
        samples = defaultdict(list)
        for step_line, step_row in enumerate(read(A3_STEPS), 2):
            if step_row["case"] == name and select(step_row):
                samples[step_row["op"]].append((step_line, step_row))
        assert {r["step"] for _, r in samples["GDN"]} == (
            {"1"} if case == "P1" else {str(i) for i in range(1, 12)})
        original = a3_types(case == "D1")
    else:
        layout_path = f"{A5}/data/486t/workloads.csv"
        layout, = [x for x in read(layout_path) if (x["case"], x["step"]) == (name, "0")]
        shape_parts = ast.literal_eval(layout["layout_q_end_count"])
        assert sum(q * n for q, _, n in shape_parts) == int(layout["graph_tokens"])
        assert sum(n for _, _, n in shape_parts) == int(layout["graph"])
    for line, r in enumerate(read(path), 2):
        if r["case"] != name or not select(r):
            continue
        op = r["op"]
        if a3:
            selected = samples[op]
            shapes = ("q", "seq_est", "local_batch", "graph_batch")
            assert all(all(x[k] == r[k] for k in shapes) for _, x in selected)
            calls = sum(int(x["calls"]) for _, x in selected)
            total = sum(float(x["mean_us"]) * int(x["calls"]) for _, x in selected)
            us = total / calls
        else:
            us = float(r["mean_us"])
            calls = int(r["calls"])
            total = us * calls
        shape = (f'B{r["local_batch"]} Q{r["q"]} L{r["seq_est"]} graphB{r["graph_batch"]}'
                 if a3 else f'{r["point"]} packed Q/end/count={shape_parts}; rows={layout["graph_tokens"]}')
        row = frozen(op, us, f"{path}:{line}",
                     "同一归档切片，次数 × 每次代表计时（累计估算）",
                     shape=shape, dtype=r["precision"], calls=calls, rank_score_us=total,
                     actual_sum_us=total, evidence_detail="采样聚合；乘积是累计估计")
        if a3:
            step_lines = ",".join(str(n) for n, _ in selected)
            row.update(source=f"{A3_STEPS}:{step_lines}; 工作量 {path}:{line}",
                       evidence_detail="同 rank/同形状逐步 mean_us × 实计调用次数求和",
                       ranking_basis="同 rank、同形状 train 逐步累计",
                       evidence_grade="A3 分核合计（逐步均值×次数）" if op == "GDN"
                       else "A3 逐步均值×实计次数")
            map_original(row, op, original, f"{A3_EXTRACT}:14,32,124")
        else:
            row.update(ranking_basis="同一实际派发切片累计，均值×实计次数",
                       evidence_grade="A5 原始调用均值×计数（同一 packed 派发）",
                       evidence_detail=f"均值来自实际派发调用样本；布局见 {layout_path}",
                       archive_reference_median_us=r["actual_us"])
            map_original(row, op, {**MATRIX_TYPES, **PACKED_TYPES}, AUDIT_SOURCE)
        flops = float(r.get("useful_flops", r.get("flops")) or 0)
        size = float(r["payload_bytes"] or 0)
        peak = {"INT8": 752, "BF16": 353.9}.get(r["precision"], 0) if a3 else {
            "FP8": 865, "BF16": 432}.get(r["precision"], 0)
        bw = 1.6 if a3 else 4
        mac, vec = (float(r[k] or 0) for k in ("aic_mac_time(us)", "aiv_vec_time(us)"))
        if case.startswith("P") and mac and vec == 0 and peak and flops and size and op in {
            "GDN_in", "GDN_out", "QKV", "QSA_out", "Index_proj", "Router", "Shared_down"
        }:
            target = min(us, max(flops / (peak * 1e6 * .75), size * 1e6 / (bw * 2**40 * .8)))
            row.update(target_us=target, target_basis="实测形状估算；P Cube 75%、HBM 80%")
        row["target_sum_us"] = row["target_us"] * calls
        rates(row, flops, size, peak, bw)
        yield row


def throughput():
    prefix = f"{TEAM}/history"
    same_path, fixed_path = (f"{prefix}/{name}_4_12.csv" for name in ("actual", "fixed75"))
    same, fixed = read(same_path), read(fixed_path)
    overview = {key(r): r for r in read(f"{DATA}/overview.csv")}
    rendered = (ROOT / TEAM / "reference.md").read_text()
    display = re.findall(r"^\| (Qwen4|Qwen3\.8) (A[35]) ([^|]+?)†? \| ([\d,]+) \| [\d,]+ \| [\d,]+ \| ([\d,]+) \| [^|]+ \| ([\d,]+) \|", rendered, re.M)
    assert len(same) == len(fixed) == len(display) == 20
    device = read(f"{REV}/throughput.csv")
    for line, (r, f, shown) in enumerate(zip(same, fixed, display), 2):
        group = historical_key(r)
        model, hw, case = group
        assert group == historical_key(f) == ("Q4" if shown[0] == "Qwen4" else "Q38",
                                              shown[1], CASES[shown[2]])
        vals = r["实测TPS每卡"], r["4.12工程目标"], f["4.12工程目标"]
        assert [round(float(n)) for n in vals] == [int(n.replace(",", "")) for n in shown[3:]]
        assert r["实测TPS每卡"] == f["实测TPS每卡"]
        assert abs(float(vals[0]) - float(overview[group]["measured_tps"])) < 0.01
        row = dict(zip(KEYS, group))
        row.update(measured_tps=vals[0], same_tps=vals[1], tps75=vals[2],
                   source=f"历史 4.12；{same_path}:{line} + {fixed_path}:{line}",
                   cards=r["单侧物理卡"], context=r["场景"], original_layout=r["原布局"],
                   same_layout=r["新布局"], fixed75_layout=f["新布局"],
                   original_clients=r["原并发"], same_clients=r["新并发"], fixed75_clients=f["新并发"],
                   same_rr=r["发压RR"], fixed75_rr=f["发压RR"], same_completed_qps=r["完成QPS"],
                   prefix_reused_tokens=r["已复用前缀token"], same_capacity=r["整组容量"],
                   same_mean_decoding=r["平均解码数"], same_peak_decoding=r["峰值解码数"],
                   same_min_free_gib=r["P最小余量GiB"],
                   observed_acceptance=r["实测采信率"], same_acceptance=r["仿真采信率"],
                   fixed75_acceptance=f["仿真采信率"], slo_metric=r["时延口径"],
                   strict_slo_ms=r["时延上限ms"], measured_slo_ms=r["实测时延ms"],
                   measured_pass=r["实测达标"], same_slo_ms=r["平均时延ms"],
                   fixed75_slo_ms=f["平均时延ms"], new_service_tps="",
                   new_service_status="缺独立服务模型验证；历史 4.12 对照")
        if (model, hw, case) in {("Q4", "A5", "P2"), ("Q4", "A5", "D2")}:
            for d in device:
                if d["phase"] != case[0]:
                    continue
                for label in ("baseline", "lower", "upper"):
                    if d[f"{label}_tps"]:
                        row[f'rev5_{d["scope"]}_{label}_tps'] = d[f"{label}_tps"]
            row["rev5_source"] = f"{REV}/throughput.csv"
        yield row


def main():
    traffic = list(throughput())
    pairs = [(line, dict(r, path=path)) for path in (f"{DATA}/pairs.csv", f"{DATA}/auxiliary.csv")
             for line, r in enumerate(read(path), 2)]
    types = source_types()
    # Independently ranked model columns. Use empirical service acceptance
    # where the archive provides two distinct shape matrices.
    geometry = defaultdict(list)
    for line, shape in enumerate(read(f"{DATA}/shapes.csv"), 2):
        if shape["mode"] in {"both", "actual"} and "draft" not in shape["op"].lower():
            geometry[key(shape)].append((line, shape))
    rows, coverage = [], []
    for case_row in traffic:
        group = key(case_row)
        model, hw, case = group
        if model == "Q4" and hw == "A5" and case in {"P2", "D2"}:
            selected = list(rev5(case[0]))
        else:
            if model == "Q4" and hw == "A3" and case in {"P2", "D2"}:
                candidates = raw_a3(case)
            elif model == "Q4" and ((hw == "A3" and case in {"P1", "D1"}) or
                                     (hw == "A5" and case in {"P1", "P3"})):
                candidates = raw_archive(group)
            else:
                candidates = archive_pairs(group, pairs, types)
            selected = sorted(candidates, key=lambda r: (-r["rank_score_us"], r["position"]))[:16]
        gaps = 16 - len(selected)
        coverage.append((*group, len(selected), gaps,
                         selected[0]["ranking_basis"] if selected else "缺同场景算子计时"))
        model_positions = defaultdict(list)
        for line, shape in geometry[group]:
            model_positions[shape["section"], shape["op"]].append((line, shape))
        model_rank = sorted(model_positions.values(),
                            key=lambda bins: -sum(float(shape["weighted_ms"]) for _, shape in bins))
        for rank in range(1, 17):
            detail = selected[rank - 1] if rank <= len(selected) else dict(
                module="", position="", op_type="", actual_us="", target_us="",
                source="缺项；选定同场景口径不足以填写此名次", timing_kind="缺项")
            if rank <= len(model_rank):
                bins = model_rank[rank - 1]
                line, shape = max(bins, key=lambda item: float(item[1]["weighted_ms"]))
                detail.update(archive_model_rank=rank, archive_model_position=shape["op"],
                              archive_model_section=shape["section"], archive_model_layout=shape["layout"],
                              archive_model_dominant_shape=shape["shape"], archive_model_dtype=shape["dtype"],
                              archive_model_dominant_us=shape["us"],
                              archive_model_weighted_ms=sum(float(x["weighted_ms"]) for _, x in bins),
                              archive_model_dominant_mfu_pct=shape["mfu_pct"],
                              archive_model_dominant_mbu_pct=shape["mbu_pct"],
                              archive_model_source=f"{DATA}/shapes.csv:{line} + group/section/op bins")
            if detail["actual_us"] != "":
                if detail["op_type"]:
                    detail["op_name_evidence"] = (
                        "来源表直接列名" if group in {("Q4", "A5", "P2"), ("Q4", "A5", "D2")}
                        or detail.get("op_type_source", "").endswith("/a3_spec.csv")
                        else "同源唯一映射或分核组合")
                    detail.setdefault("op_type_source", detail["source"])
                else:
                    detail.update(op_type="缺原名", op_type_source="缺同源唯一映射", op_name_evidence="缺原名")
            else:
                detail["evidence_grade"] = "缺同口径算子计时"
            for field, work, peak in (("mfu", "model_flops_per_call", "peak_tops"),
                                      ("mbu", "model_hbm_bytes_per_call", "hbm_tib_s")):
                missing = (["计时"] if detail["actual_us"] == "" else []) + [
                    name for name in (work, peak) if not detail.get(name)]
                detail[f"{field}_missing_reason"] = "缺 " + "、".join(missing) if missing else ""
                for prefix in ("actual", "target"):
                    assert bool(detail.get(f"{prefix}_{field}_pct")) == (not missing)
            rows.append(dict(zip(KEYS, group), rank=rank, **detail))
    assert len(rows) == 320 and len({(*key(r), r["rank"]) for r in rows}) == 320
    assert all(0 < r["target_us"] <= r["actual_us"] for r in rows if r["actual_us"] != "")
    write("throughput.csv", traffic)
    write("top16.csv", rows)
    print(sys.version.split()[0])
    for entry in coverage:
        group_rows = [r for r in rows if key(r) == entry[:3] and r["actual_us"] != ""]
        names = Counter(r["op_name_evidence"] for r in group_rows)
        print(*entry, *(f"{label}={names[label]}" for label in NAME_CLASSES), sep=" | ")
    totals = Counter(r["op_name_evidence"] for r in rows if r["actual_us"] != "")
    print("原名证据合计", *(f"{label}={totals[label]}" for label in NAME_CLASSES), sep=" | ")
    assert sum(totals.values()) == sum(r["actual_us"] != "" for r in rows)
    for metric in ("actual_mfu_pct", "target_mfu_pct", "actual_mbu_pct", "target_mbu_pct"):
        count = sum(bool(r.get(metric)) for r in rows)
        print(f"{metric}: populated={count}, missing={len(rows)-count}")
    print(f"20 groups, 320 ranks, {sum(item[4] for item in coverage)} unfilled ranks")


if __name__ == "__main__":
    main()
