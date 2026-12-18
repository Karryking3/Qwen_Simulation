"""Read pre-exported CANN data in place. No archive member is extracted to disk."""

import csv
import hashlib
import io
import json
import re
import tarfile
from collections import Counter, defaultdict
from math import ceil
from pathlib import Path
from statistics import mean, median

QUANT = {
    (2048, 12288): "GDN_in",
    (2048, 9216): "QKV",
    (4096, 2048): "QSA_out",
    (2048, 640): "Index_proj",
    (2048, 1024): "Shared_up",
    (512, 2048): "Shared_down",
}
DENSE = {(4096, 2048): "GDN_out", (2048, 256): "Router"}
AUX = {
    "UnionSparseGen",
    "_hc_combine_final_rowpair_kernel",
    "MoeDistributeDispatchV2",
    "MoeDistributeCombineV2",
    "hcom_send_",
    "hcom_receive_",
    "_prepare_commit_plan_kernel",
}
BASE = {
    "GMM1": "GroupedMatmulSwigluQuantV2",
    "GMM2": "GroupedMatmul",
    "QSA": "GenericBlockSparseAttention",
    "Indexer": "QuantLightningIndexerV2",
    "HC": "TextGatedResidual",
}
GDN = {
    True: ("_project_and_gram", "_verify_value_group"),
    False: ("ChunkGatedDeltaRuleFwdPrepare", "ChunkFwdH", "ChunkFwdO"),
}


def check(v, msg):
    if not v:
        raise ValueError(msg)


def shapes(row, key="Input Shapes"):
    return row[key].strip('"').split(";")


def dims(row, key="Input Shapes"):
    return tuple(map(int, shapes(row, key)[0].split(",")))


def duration(x):
    return float(x["Duration(us)"])


def read_archive(path):
    ranks = defaultdict(dict)
    with tarfile.open(path, "r|gz") as archive:
        for member in archive:
            if not member.isfile():
                continue
            rank = member.name.split("/")[0]
            name = Path(member.name).name
            if (
                (
                    "/ASCEND_PROFILER_OUTPUT/" in member.name
                    and name in {"kernel_details.csv", "op_statistic.csv", "trace_view.json", "analyse.done"}
                )
                or name.startswith("profiler_info_")
                or ("/logs/" in member.name and name.endswith(".log"))
            ):
                ranks[rank][name] = archive.extractfile(member).read()
    check(len(ranks) == 2, path.name)
    return ranks


def verify(blobs):
    info = json.loads(next(v for k, v in blobs.items() if k.startswith("profiler_info_")))
    check("analyse.done" in blobs and blobs["op_statistic.csv"].count(b"\n") > 1, "incomplete export")
    rows = sorted(
        csv.DictReader(io.StringIO(blobs["kernel_details.csv"].decode("utf-8-sig"))),
        key=lambda x: float(x["Start Time(us)"]),
    )
    logs = [b for name, b in blobs.items() if name.endswith(".log")]
    check(
        logs
        and not any(re.search(rb"Traceback|\bERROR\b|data may have been lost|assembly failure", b, re.I) for b in logs),
        "check export logs",
    )
    trace = json.loads(blobs["trace_view.json"])
    cats = Counter(x.get("cat") for x in trace)
    names = Counter(x.get("name") for x in trace if x.get("ph") == "X")
    check(cats["cpu_op"] and cats["HostToDevice"] and names, "check host/device trace")
    for kind in ("GroupedMatmul", "GenericBlockSparseAttention"):
        used = Counter(x["Name"] for x in rows if x["Type"] == kind)
        check(used and all(names[n] == c for n, c in used.items()), kind)
    devices = {x["Device_id"] for x in rows}
    check(len(devices) == 1, "unexpected devices")
    return rows, dict(
        device=devices.pop(),
        rank_id=info["rank_id"],
        cann=info["cann_version"],
        torch_npu=info["torch_npu_version"],
        logs=len(logs),
        kernels=len(rows),
        host_ops=cats["cpu_op"],
        host_device=cats["HostToDevice"],
        trace_events=len(trace),
    )


def distribution(times):
    t = sorted(times)
    check(t[0] >= 0, "invalid duration")
    return dict(calls=len(t), median_us=median(t), mean_us=mean(t), p90_us=t[ceil(0.9 * len(t)) - 1], max_us=t[-1])


def main_ops(block, decode, nt):
    n = 40 if decode else 20
    groups = defaultdict(list)
    for row in block:
        typ = row["Type"]
        groups[typ].append(row)
        if typ in ("QuantBatchMatmulV3", "MatMulV2", "MatMulV3"):
            a, b = dims(row), dims(row, "Output Shapes")
            if len(a) == len(b) == 2 and a[0] == b[0] == nt:
                key = (QUANT if typ == "QuantBatchMatmulV3" else DENSE).get((a[-1], b[-1]))
                if key:
                    groups[key].append(row)
    specs = {k: (v,) for k, v in BASE.items()}
    specs.update({k: (k,) for k in (*DENSE.values(), *QUANT.values())})
    specs["GDN"] = GDN[decode]
    if decode:
        specs["GDN_commit"] = ("_commit_gdn_state_kernel",)
    else:
        check(len(groups["UnionSparseGen"]) >= n // 4, "no union generation")
    counts = {"HC": 2 * n, "GDN_commit": 3}
    counts.update(dict.fromkeys(("GDN", "GDN_in", "GDN_out"), 3 * n // 4))
    counts.update(dict.fromkeys(("QSA", "Indexer", "QSA_out", "QKV", "Index_proj"), n // 4))
    for op, parts in specs.items():
        count = counts.get(op, n)
        calls = list(zip(*(groups[k][:count] for k in parts), strict=True))
        check(len(calls) == count, (op, len(calls), count))
        if op in ("GMM1", "GMM2", "QSA", "Indexer", "HC"):
            for (x,) in calls:
                types = x["Input Data Types"].split(";")
                if op in ("GMM1", "GMM2"):
                    check("DT_INT4" in types and types[0] == "INT8" and dims(x)[0] == (4096 if decode else 8 * nt), op)
                if op == "QSA":
                    check(types[:3] == ["INT8" if decode else "DT_BF16"] * 3 and dims(x) == (nt, 16, 256), op)
                if op == "Indexer":
                    check(
                        types[0] == "INT8" and dims(x) == (nt, 4, 128) and dims(x, "Output Shapes") == (nt, 1, 512), op
                    )
                if op == "HC":
                    check(dims(x)[-2:] == (nt, 8192), op)
        metrics = {}
        for p in ("aic_mac_time(us)", "aiv_vec_time(us)", "aic_mte2_time(us)", "aiv_time(us)", "aiv_scalar_time(us)"):
            vals = [
                sum(float(x[p]) for x in call) for call in calls if all(x.get(p) not in (None, "", "N/A") for x in call)
            ]
            metrics[p] = median(vals) if len(vals) == count else None
        yield dict(op=op, **distribution([sum(map(duration, c)) for c in calls]), **metrics)


def scan(folder):
    captures, steps, aux, workloads = [], [], [], []
    for case in ("P16", "P128", "D16", "D128"):
        path = folder / (case + ".tgz")
        with path.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        decode = case.startswith("D")
        for name, blobs in sorted(read_archive(path).items()):
            dp, pp, ep = map(int, re.match(r"dp(\d+)_pp(\d+)_tp0_dcp0_ep(\d+)_", name).groups())
            rank = dp if decode else pp
            check(ep == dp and (pp if decode else dp) == 0, name)
            rows, meta = verify(blobs)
            marks = [i for i, x in enumerate(rows) if x["Type"] == "_prepare_pos_seq_lens_kernel"]
            check(len(marks) == {"P16": 4, "P128": 3, "D16": 24, "D128": 26}[case], name)
            captures.append(dict(case=case, dp=dp, pp=pp, ep=ep, steps=len(marks), **meta, sha256=digest))
            for k in sorted(AUX):
                times = [duration(x) for x in rows if x["Type"] == k]
                if times:
                    aux.append(dict(case=case, rank=rank, kernel=k, **distribution(times)))
            for i, (start, end) in enumerate(zip(marks, marks[1:] + [len(rows)])):
                block = rows[start:end]
                b, offsets, _ = map(int, shapes(block[0]))
                graph = offsets - 1
                gbsa = next(x for x in block if x["Type"] == BASE["QSA"])
                nt = dims(gbsa)[0]
                pages = None
                if decode:
                    check(graph * 4 == nt and (b, graph) == ((32, 32) if case == "D16" else (21, 24)), nt)
                    q = 4
                    seq = int(case[1:]) * 1024 + 512
                    split = (
                        "boundary" if not i else "rank" if rank else "train" if i <= ((len(marks) - 1) // 2) else "time"
                    )
                else:
                    q = nt
                    pages = int(shapes(gbsa)[1].split(",")[0])
                    seq = pages * 128 - int(q == 127) if b == 1 else None
                    split = "mixed" if b != 1 else "length" if pages in (360, 420) else "rank" if rank else "train"
                desc = dict(
                    case=case,
                    rank=rank,
                    step=i,
                    split=split,
                    q=q,
                    seq_est=seq,
                    local_batch=b,
                    graph_batch=graph,
                    kv_pages=pages,
                    graph_tokens=nt,
                )
                total = sum(x["Type"] == BASE["GMM1"] for x in block)
                extras = total - (40 if decode else 20)
                check(extras == (3 if decode else pp), (case, extras))
                workloads.append(dict(**desc, extra_moe=extras, gbsa_input=gbsa["Input Shapes"].strip('"')))
                if split == "mixed":
                    continue
                for stat in main_ops(block, decode, nt):
                    steps.append(dict(**desc, **stat))
    return dict(captures=captures, workloads=workloads, steps=steps, auxiliary=aux)
