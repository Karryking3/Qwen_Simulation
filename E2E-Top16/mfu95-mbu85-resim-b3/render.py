import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "mfu95-mbu85-resim-full20"
AUX = dict(line.split("=", 1) for line in """hc_combine=_hc_combine_final_rowpair_kernel
merge_hc=_shared_expert_gate_add_kernel + _hc_combine_final_rowpair_kernel
attention_input=DynamicMxQuant
shared_input=DynamicMxQuant
gate_topk=MoeGatingTopK
local_dispatch=MoeInitRoutingV3
local_combine=MoeFinalizeRoutingV2
qkv_prepare=split_qkv_rmsnorm_mrope_kernel
index_query=_qsa_rmsnorm_mrope_kernel + _quantize_qsa_indexer_kernel
index_key=_store_qsa_key_position_rows_kernel + _compress_qsa_groups_kernel + _quantize_qsa_indexer_kernel + _store_qsa_rows_kernel
union=_pack_qsa_group_indices_kernel + UnionSparseGen
decode_rows=_pack_qsa_group_indices_kernel + _prepare_qsa_gbsa_rows_kernel
kv_source=_store_qsa_mxfp8_kv_kernel
kv_restore=_restore_pages
kv_scatter=_scatter_current
qsa_gate_quant=Sigmoid + DynamicMxQuant
gdn_prep=fused_gdn_projection_prepare_kernel
causal_conv=CausalConv1d
gdn_gate_norm=_layer_norm_fwd_1pass_kernel_npu
ple_lookup=_ple_ngram_ids_kernel + _lookup_quantized
ple_gate=_ple_gate_kernel
ple_conv=_ple_conv_kernel
ple_writeback=_ple_conv_spec_writeback_kernel
head_norm=RmsNorm
mtp_norm=RmsNorm
verify_logits=_compute_local_logits_stats_kernel + _resample_kernel
reject=_probabilistic_rejection_kernel
greedy=ArgMaxV2""".splitlines())


def mapping(case, node, dtype):
    model, hw, phase = case.split("-")
    branch = next((p for p in ("first_draft", "draft") if node.startswith(p + "_")), "backbone")
    op = node.removeprefix(branch + "_")
    p = phase.startswith("P")
    name = AUX.get(op.removeprefix("aux_"), "") if op.startswith("aux_") else ""
    if op in {"GDN_gate", "shared_gate", "Head", "fc_embedding", "fc_hidden", "GDN_out", "Router", "PLE"}:
        name = "MatMulV3"
    if op in {"QKV", "GDN_in", "Index_proj", "QSA_out", "Shared_up", "Shared_down"}:
        name = "MatMulV3" if "BF16" in dtype else "QuantBatchMatmulV3"
    if op == "GDN":
        if p:
            name = "ChunkGatedDeltaRuleFwdPrepare + ChunkFwdH + ChunkFwdO" if hw == "A3" else "ChunkGatedDeltaRuleFwd"
        else:
            name = "_project_and_gram + _verify_value_group" if hw == "A3" and model == "Q4" else "RecurrentGatedDeltaRule"
    if op in {"GMM1", "GMM2", "HC", "QSA", "Indexer"}:
        name = {"GMM1": "GroupedMatmulSwigluQuantV2" if case.startswith("Q4-A3") else "GroupedMatmul",
                "GMM2": "GroupedMatmul", "HC": "TextGatedResidual", "QSA": "GenericBlockSparseAttention",
                "Indexer": "LightningIndexerV2" if hw == "A5" and branch != "backbone" else "QuantLightningIndexerV2"}[op]
    if op == "aux_ple_conv" and not p:
        name = "_ple_conv_spec_kernel"
    if op == "aux_gdn_prep" and p:
        name += " + fused_gdn_gating_kernel"
    if branch != "backbone" and hw == "A5":
        name = re.sub(r" \+ _quantize_qsa_indexer_kernel", "", name)
        if model == "Q38" and op in {"aux_kv_source", "aux_kv_restore", "aux_kv_scatter"}:
            name = ""
    source = "派发方案 §2，实际命中待核"
    if hw == "A3":
        source += "，A3 未独立确认对应调用"
    if op in {"aux_local_dispatch", "aux_local_combine"} and not p and case.startswith(("Q38-A5", "Q4-A3")):
        suffix = "Dispatch" if op.endswith("dispatch") else "Combine"
        version = 3 if hw == "A5" else 2
        name = f"MoeDistribute{suffix}V{version}"
        source += "，融合 EP 归属待核"
    return branch, name, "同功能代理" if name else "未确认", source if name else "缺同路径独立核名或草稿 KV 搬运证据"


def cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def table(rows):
    return "\n".join("| " + " | ".join(row) + " |" for row in rows)


def render_calls():
    mappings = []
    (ROOT / "calls").mkdir(exist_ok=True)
    for path in sorted((BASE / "calls").glob("*.md")):
        lines = path.read_text().splitlines()
        out = []
        i = 0
        while i < len(lines):
            if not lines[i].startswith("| 图内序"):
                out.append(lines[i])
                i += 1
                continue
            rows = [cells(lines[i]), cells(lines[i + 1])]
            i += 2
            while i < len(lines) and re.match(r"\| \d+ \|", lines[i]):
                row = cells(lines[i])
                branch, name, grade, source = mapping(path.stem, row[1], row[3])
                mappings.append((path.stem, i + 1, *path.stem.split("-"), branch, row[1], row[3], row[4],
                                 name, grade, source, f"{path.stem}:{i + 1}", "未新增计费"))
                row[2] = f"`{name}`（代理）" if name else f"未确认（{source}）"
                rows.append(row)
                i += 1
            keep = [j for j in range(len(rows[0])) if any(row[j] != "—" for row in rows[2:])]
            out.append(table([[row[j] for j in keep] for row in rows]))
        (ROOT / "calls" / path.name).write_text("\n".join(out) + "\n")
    with (ROOT / "kernel_mapping.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("case baseline_line model hw phase branch node dtype shape profiling_name evidence_grade source charge_group charge_once".split())
        writer.writerows(mappings)


APPENDIX = '## 校准证据与晋升状态\n\n- GDN 派发摘要的七项累计为 2,457.05 µs/层，其中三主核为 1,967.37 µs/层。关键路径、旧冻结值计费范围与 8192 留出误差待核。\n- Attention 的 246 与 310 桶缺原始记录。PP2 的 Vector 样本保留在证据表中，PP4 沿用冻结定价。\n- 融合下发累计节省 33.65 µs/层。缺少 Host/Device 时间线，主结果沿用原启动项。S2 仅有单层算术敏感性。\n\n$$\nt_{\\text{kernel}} = \\max(t_{\\text{Cube95}},t_{\\text{Vector}},t_{\\text{HBM85}}) + t_{\\text{serial\\_launch}}\n$$\n\n$$\n\\Delta t_{\\text{visible}} = \\rho \\times 33.65\\ \\mu\\text{s/层}\n$$\n'


def render_review():
    original = (BASE / "REVIEW.md").read_text()
    head = """# Batch 3 增量重校准审阅

[逐档服务结果](summary_f0_f3.csv) · [算子映射](kernel_mapping.csv) · [证据清单](evidence_manifest.csv)

原布局原负载为 F0。F3 为同准入条件下重搜布局和负载。R5 沿用冻结定价，三项校准均未满足独立证据门槛。主表使用原实测 MTP 档。

"""
    rows = [["Case", "实测 TPS/卡", "B2 F0", "B3 F0", "F0 较实测", "B2 F3", "B3 F3", "F3 较实测", "逐调用"],
            ["---"] * 9]
    for line in original.splitlines():
        if line.startswith("| [Q"):
            c = cells(line)
            rows.append([c[0], c[1], c[2], c[2], c[3], c[5], c[5], c[6], c[-1]])
    details = original.split("## 二、", 1)[1].split("## 三、", 1)[0]
    details = re.sub(r"\\text\{([^{}]*)\}", lambda m: r"\text{" + re.sub(r"(?<!\\)_", r"\\_", m[1]) + "}", details)
    (ROOT / "REVIEW.md").write_text(head + table(rows) + "\n\n## 二、" + details + "\n" + APPENDIX)


if __name__ == "__main__":
    render_calls()
    render_review()
