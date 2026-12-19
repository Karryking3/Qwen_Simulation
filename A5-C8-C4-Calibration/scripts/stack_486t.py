"""Use host stacks for attribution and outside-window counters for a timing check."""

from collections import defaultdict
import csv
import io
import json
import sqlite3
import struct

from verify_486t import read, require

OPS = {
    "aclnnGenericBlockSparseAttention": "GenericBlockSparseAttention",
    "aclnnGroupedMatmulWeightNz": "GroupedMatmul",
    "aclnnSwigluGroupQuant": "SwigluGroupQuant",
    "aclnnQuantLightningIndexerV2": "QuantLightningIndexerV2",
}


def prefill_labels(archive):
    result = defaultdict(list)
    (name,) = (path for path in archive.namelist() if path.endswith("/operator_details.csv"))
    with archive.open(name) as f:
        for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
            kind = OPS.get(r["Name"])
            if not kind:
                continue
            stack = r["Call Stack"]
            draft = "mtp.py(" in stack and ": propose" in stack
            require(draft or ": execute_model" in stack, ("missing prefill stack", kind))
            result[kind].append(("draft1" if draft else "main", float(r["Device Self Duration(us)"])))
    return result


def decode_labels(archive):
    import ijson

    parents, models, launches = {}, {}, []
    kernels = defaultdict(list)
    names = {name + "_" + op + "_" + op: op for name, op in OPS.items()}
    with archive.open(next(x for x in archive.namelist() if x.endswith("/trace_view.json"))) as f:
        for ev in ijson.items(f, "item"):
            if ev.get("ph") != "X":
                continue
            args = ev.get("args", {})
            name = ev.get("name")
            if ev.get("cat") == "python_function":
                parents[args["Python id"]] = (
                    name,
                    args["Python parent id"],
                    ev["tid"],
                    float(ev["ts"]),
                    float(ev["dur"]),
                )
            elif name == "AscendCL@aclmdlRIExecuteAsync":
                launches.append((ev["tid"], float(ev["ts"]), args["connection_id"]))
            elif name == "MODEL_EXECUTE":
                models[args["connection_id"]] = args["Model Id"]
            elif name in names and ev.get("cat") is None:
                kernels[names[name]].append((float(ev["ts"]), args["Model Id"], float(ev["dur"])))
    by_model = {}
    for name, parent, tid, start, duration in parents.values():
        if not ("graphs.py(" in name and name.endswith(": replay")):
            continue
        stack = []
        while parent in parents and len(stack) < 80:
            frame, parent, *_ = parents[parent]
            stack.append(frame)
        ids = [conn for thread, t, conn in launches if thread == tid and start <= t <= start + duration]
        require(len(ids) == 1, ("ambiguous graph replay", ids))
        graph = models[ids[0]]
        chain = " ".join(stack)
        require(": propose" in chain or ": execute_model" in chain, "unknown graph")
        label = "draft2" if "_multi_step_decode" in chain else "draft1" if ": propose" in chain else "main"
        require(by_model.setdefault(graph, label) == label, "ambiguous graph role")
    require(set(by_model.values()) == {"main", "draft1", "draft2"}, "replay stack mismatch")
    return {kind: [(by_model[mid], dur) for ts, mid, dur in sorted(items)] for kind, items in kernels.items()}


def attribution(archive, rows, case):
    decode = case.startswith("d")
    labels = decode_labels(archive) if decode else prefill_labels(archive)
    for kind in ("GroupedMatmul", "GenericBlockSparseAttention"):
        devices = [x for x in rows if x["Type"] == kind]
        count = 80 if kind == "GroupedMatmul" else 10
        draft = 2 if kind == "GroupedMatmul" else 1
        order = ["main"] * count + ["draft1"] * draft + (["draft2"] * draft if decode else [])
        times = defaultdict(list)
        for i, (x, (role, dur)) in enumerate(zip(devices, labels[kind], strict=True)):
            require(
                abs(float(x["Duration(us)"]) - dur) < 0.002 and role == order[i % len(order)],
                (case, kind, i, role),
            )
            times[role].append(dur)
        total = sum(times["main"])
        extra = sum(times["draft1"]) + sum(times["draft2"])
        yield dict(
            case=case,
            op=kind,
            source="graph_replay" if decode else "aclnn_stack",
            main=len(times["main"]),
            draft1=len(times["draft1"]),
            draft2=len(times["draft2"]),
            main_us=total,
            draft_us=extra,
            extra_vs_main_pct=100 * extra / total,
        )


def client_gap(archive, case, with_stack):
    """Maximum silence across all AISBench response streams, outside the fit."""
    summary = json.loads(read(archive, f"/{case}/summary.json"))
    (path,) = (p for p in archive.namelist() if "/db_data/" in p and p.endswith(".db"))
    db = sqlite3.connect(":memory:")
    times = []
    try:
        db.deserialize(archive.read(path))
        db.execute("PRAGMA query_only=ON")
        for (raw,) in db.execute("SELECT arr_blob FROM numpy_store"):
            # AISBench stores one one-dimensional NPY v1 float64 time vector
            # per request. The first point is submission, not a response.
            offset = 10 + int.from_bytes(raw[8:10], "little")
            require(raw[:8] == b"\x93NUMPY\x01\x00" and b"'<f8'" in raw[10:offset], "time_points format")
            times.extend(x for (x,) in struct.iter_unpack("<d", raw[offset + 8 :]))
    finally:
        db.close()
    times.sort()
    first, last = max(zip(times, times[1:]), key=lambda pair: pair[1] - pair[0])
    return dict(
        case=case,
        with_stack=with_stack,
        response_points=len(times),
        max_silence_s=last - first,
        start_relative_to_forward_end_s=first - summary["forward_end"],
    )


def timing(archive, case):
    """Compare active, full-batch intervals. Never apply these ratios to device durations."""
    summary = json.loads(read(archive, f"/{case}/summary.json"))
    t0, t1 = summary["forward_start"], summary["forward_end"]
    port = str(json.loads(read(archive, f"/{case}/trigger.json"))["port"])
    b = summary["peak"]
    samples = [json.loads(s) for s in read(archive, f"/{case}/monitor.jsonl").splitlines()]
    measurements = [(r["mono"], r[port]) for r in samples if port in r]
    for phase, lo, hi in (("before", t0 - 20, t0 - 2), ("after", t1 + 2, t1 + 30)):
        span = steps = intervals = 0
        for (u, x), (v, y) in zip(measurements, measurements[1:]):
            if not (lo <= u < v <= hi and 0.15 < v - u < 0.4):
                continue
            if x["num_requests_running"] != b or y["num_requests_running"] != b:
                continue
            if x["request_success_total"] != y["request_success_total"]:
                continue
            delta = y["spec_decode_num_drafts_total"] - x["spec_decode_num_drafts_total"]
            if delta <= 0 or delta % b:
                continue
            span += v - u
            steps += delta / b
            intervals += 1
        require(steps > 0, "no nearby stable decode")
        yield dict(
            case=case,
            phase=phase,
            batch=b,
            eligible_intervals=intervals,
            estimated_steps=steps,
            total_seconds=span,
            estimated_step_ms=1000 * span / steps,
        )
