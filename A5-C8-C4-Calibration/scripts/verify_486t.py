"""Check the five exported captures before fitting any operator efficiency."""

from collections import Counter
from pathlib import Path
import csv
import hashlib
import io
import json
import re
from zipfile import ZipFile

CASES = ("p16", "p128", "p90", "d16", "d128")


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def read(z, suffix):
    (name,) = (n for n in z.namelist() if n.endswith(suffix))
    return z.read(name)


def kernel_rows(z):
    raw = read(z, "/ASCEND_PROFILER_OUTPUT/kernel_details.csv").decode("utf-8-sig")
    return sorted(csv.DictReader(io.StringIO(raw)), key=lambda x: float(x["Start Time(us)"]))


def check_export(z, rows):
    import ijson

    manifest = read(z, "SHA256SUMS").decode().splitlines()
    expected = {line.split("  ", 1)[1]: line[:64] for line in manifest}
    require(set(expected) == set(z.namelist()) - {"SHA256SUMS"}, "incomplete SHA256SUMS")
    for path, digest in expected.items():
        with z.open(path) as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == digest, path)
    read(z, "/analyse.done")
    require(read(z, "/op_statistic.csv").count(b"\n") > 1, "empty stats")
    (path,) = (n for n in expected if n.endswith("/trace_view.json"))
    names, cats = Counter(), Counter()
    starts = {x["Name"]: [] for x in rows}
    with z.open(path) as f:
        for event in ijson.items(f, "item"):
            cats[event.get("cat")] += 1
            if event.get("ph") == "X" and event.get("cat") is None:
                names[event.get("name")] += 1
                if event.get("name") in starts:
                    starts[event["name"]].append((float(event["ts"]), float(event["dur"])))
    require(cats["cpu_op"] and cats["HostToDevice"], "missing host/device")
    chosen = Counter(
        x["Name"]
        for x in rows
        if x["Type"]
        in (
            "GroupedMatmul",
            "GenericBlockSparseAttention",
            "QuantLightningIndexerV2",
            "TextGatedResidual",
            "SwigluGroupQuant",
            "ChunkGatedDeltaRuleFwd",
            "gdn_recoverssm_verify_chunked_kernel",
            "gdn_recoverssm_state_commit_kernel",
            "MatMulV3",
            "QuantBatchMatmulV3",
            "UnionSparseGen",
            "_restore_pages",
        )
    )
    require(
        chosen and all(names[n] == cnt for n, cnt in chosen.items()),
        [(n, count, names[n]) for n, count in chosen.items() if names[n] != count],
    )
    max_error = 0.0
    for name in chosen:
        csv_pairs = sorted(
            (float(x["Start Time(us)"]), float(x["Duration(us)"])) for x in rows if x["Name"] == name
        )
        for (start, length), (ts, dur) in zip(csv_pairs, sorted(starts[name]), strict=True):
            max_error = max(max_error, abs(start - ts), abs(length - dur))
    require(max_error < 0.002, ("CSV/trace timing mismatch", max_error))
    dropped = 0
    for n in expected:
        if n.startswith("trace/") and n.endswith(".log"):
            for line in z.read(n).splitlines():
                if re.search(
                    rb"\bERROR\b|data may have been lost|assembly fail|timeline run failed|traceback",
                    line,
                    re.I,
                ):
                    require(b"Drop event" in line and b"event time range: [0, 0]" in line, n)
                    dropped += 1
    return dict(
        verified_members=len(expected),
        events=sum(cats.values()),
        cpu_ops=cats["cpu_op"],
        host_device=cats["HostToDevice"],
        matched_events=sum(chosen.values()),
        max_csv_trace_delta_us=max_error,
        zero_range_drops=dropped,
    )


def progress(z, case, summary, config):
    port = str(json.loads(read(z, f"/{case}/trigger.json"))["port"])
    samples = [json.loads(x) for x in read(z, f"/{case}/monitor.jsonl").splitlines()]
    before = [m[port] for m in samples if m["mono"] <= summary["forward_start"]][-1]
    after = next(m[port] for m in samples if m["mono"] >= summary["forward_end"])
    zero = samples[0][port]
    batch = config["c"]

    def mean(m):
        completed = m["request_success_total"] - zero["request_success_total"]
        current = m["generation_tokens_total"] - zero["generation_tokens_total"] - completed * config["out"]
        require(m["num_requests_running"] == batch and 0 <= current <= batch * config["out"], "not steady")
        return current / batch

    draft = after["spec_decode_num_drafts_total"] - before["spec_decode_num_drafts_total"]
    accepted = (
        after["spec_decode_num_accepted_tokens_total"] - before["spec_decode_num_accepted_tokens_total"]
    )
    require(
        before["request_success_total"] == after["request_success_total"] and draft == 4 * batch,
        "decode window",
    )
    return dict(
        generated_start=mean(before),
        generated_end=mean(after),
        commit_tokens=1 + accepted / draft,
        seq_est=round(config["nt"] + (mean(before) + mean(after)) / 2),
    )


def inspect(z, case, rows, *, verify=True, nostack=False):
    cfg = json.loads(read(z, "/cases.json"))[case]
    side = case[0]
    args = json.loads(read(z, f"/{case}/checked.json"))[side]["argv"]

    def arg(k):
        return args[args.index("--" + k) + 1]

    require(
        any("Qwen4-35B-A3B-W4A8C8-MXFP" in x for x in args)
        and arg("kv-cache-dtype") == "mxfp8"
        and arg("mamba-ssm-cache-dtype") == "bfloat16"
        and arg("tensor-parallel-size") == "1"
        and json.loads(arg("speculative-config"))["num_speculative_tokens"] == 2,
        "workload mismatch",
    )
    summary = json.loads(read(z, f"/{case}/summary.json"))
    check = json.loads(read(z, f"/{case}/trace-check.json"))
    require(
        summary["trigger_in_window"] and summary["trace_in_window"] and summary["success"] == cfg["n"],
        "capture window",
    )
    require(check["kernels"] == len(rows) and check["rank"] == 0, "kernel count")
    (dev,) = {x["Device_id"] for x in rows}
    device = json.loads(read(z, f"/info.json.{dev}"))["DeviceInfo"][0]
    require((int(device["ai_core_num"]), int(device["aiv_num"])) == (32, 64), "expected 486T 32C")
    info = json.loads(read(z, "/profiler_info_0.json"))
    config = info["config"]
    common = config["common_config"]
    require(
        common["with_stack"] is not nostack
        and common["with_modules"] is not nostack
        and check["stack_enabled"] == common["with_stack"]
        and bool(check["nonempty_stacks"]) == common["with_stack"]
        and config["experimental_config"]["_profiler_level"] == "Level1"
        and config["experimental_config"]["_aic_metrics"] == "ACL_AICORE_PIPE_UTILIZATION"
        and int(device["aic_frequency"]) == 1650,
        "capture settings changed",
    )
    fields = dict(
        case=case,
        with_stack=config["common_config"]["with_stack"],
        metrics=config["experimental_config"]["_aic_metrics"],
        device=dev,
        aic=device["ai_core_num"],
        aiv=device["aiv_num"],
        mhz=device["aic_frequency"],
        torch_npu=info["torch_npu_version"],
        cann=info["cann_version"],
        kernels=len(rows),
        nt=cfg["nt"],
        requests=cfg["n"],
        concurrency=cfg["c"],
        prefix_hit=summary["actual_prefix_ratio"],
        stop_warning=b"Incorrect schedule: Stop profiler while current state is RECORD"
        in read(z, f"/logs/{side}.log"),
        generated_start=None,
        generated_end=None,
        commit_tokens=None,
        seq_est=None,
    )
    if nostack:
        require(
            check["modules_enabled"] is False and check["per_forward"] == [10] * (3 if case == "p16" else 4),
            "unexpected no-stack trace",
        )
        fields.update(with_modules=False, nonempty_stacks=check["nonempty_stacks"])
    if side == "d":
        fields.update(progress(z, case, summary, cfg))
    if verify:
        fields.update(check_export(z, rows))
    return fields


def archive_path(directory, case, nostack):
    tag = "nostack" if nostack else "5case"
    return Path(directory) / f"Qwen4-{tag}-{case}.zip"


def load(directory, case, *, nostack=False, **kwargs):
    path = archive_path(directory, case, nostack)
    with ZipFile(path) as z:
        rows = kernel_rows(z)
        meta = inspect(z, case, rows, nostack=nostack, **kwargs)
    with path.open("rb") as f:
        meta["sha256"] = hashlib.file_digest(f, "sha256").hexdigest()
    return meta, rows
