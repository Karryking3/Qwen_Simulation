"""Generate layer and Top 15 tables from archived analytic traces."""
import collections
import csv
import gzip
import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = {f"{h}-P1-4card-replay": f"auditP/210/{h}/ops.gz" for h in ("H20", "H200", "A3", "A5")}
CASES["H20-D1-4card-MTP3-c172"] = "audit188/c172/ops.gz"


def report(trace, title, member):
    groups = trace["groups"]
    events = trace["events"]
    ops = [groups[event[0]] for event in events]
    hc = [i for i, op in enumerate(ops) if "hc_gated_stream_mean" in op["name"]]
    # The first HC call in each layer has a fixed gate prefix in these traces.
    starts = [i - hc[0] + 11 for i in hc[:96:2]]
    assert len(starts) == 48
    assert all("grouped_rmsnorm" in ops[i]["name"] for i in starts)
    # Locate the end of the final decoder layer from the final HC mixer.
    end = hc[96] - 9
    bounds = starts + [end]
    kinds = []
    for lo, hi in zip(bounds, bounds[1:]):
        qsa = sum("qsa_sparse_attention" in o["name"] for o in ops[lo:hi])
        gdn = sum("linear_attn_chunk_gated_delta_rule" in o["name"] for o in ops[lo:hi])
        assert (qsa, gdn) in ((1, 0), (0, 1)), (title, lo, hi, qsa, gdn)
        kinds.append("QSA" if qsa else "GDN")
    bandwidth = trace["hw"]["bandwidth"]

    def totals(lo, hi):
        values = collections.defaultdict(lambda: [0, 0., 0., 0.])
        for event, op in zip(events[lo:hi], ops[lo:hi]):
            n = values[op["name"]]
            n[0] += 1
            n[1] += event[3]
            n[2] += sum(mma / peak for mma, _, peak, _ in op["ops"].values() if peak)
            n[3] += (op["read"] + op["write"] + op["rw"]) / bandwidth
        return values

    def fmt(cost, seconds):
        return f"{100 * cost / seconds:.2f}" if cost and seconds else "—"

    parts = [f"# {title}", "", f"归档成员 `{member}`。单步模型时长 {trace['total'] * 1000:.4f} ms。", "",
             "|段|类型|事件范围 [起,止)|累计 ms|MFU %|MBU %|", "|---|---|---|---:|---:|---:|"]
    intervals = [("输入准备", "—", 0, starts[0])]
    intervals.extend((str(i), k, lo, hi) for i, (k, lo, hi) in enumerate(zip(kinds, bounds, bounds[1:]), 1))
    intervals.append(("输出及 MTP 尾段", "—", end, len(events)))
    for label, kind, lo, hi in intervals:
        _, seconds, compute, memory = map(sum, zip(*totals(lo, hi).values()))
        parts.append(f"|{label}|{kind}|{lo},{hi}|{seconds*1000:.4f}|{fmt(compute,seconds)}|{fmt(memory,seconds)}|")
    for label, _, lo, hi in [("全模型", "", 0, len(events))] + intervals:
        parts.extend(["", f"## {label} Top 15", "", "|算子|次数|累计 µs|MFU %|MBU %|", "|---|---:|---:|---:|---:|"])
        for name, (count, sec, comp, mem) in sorted(totals(lo, hi).items(), key=lambda x: -x[1][1])[:15]:
            parts.append(f"|`{name}`|{count}|{sec*1e6:.3f}|{fmt(comp,sec)}|{fmt(mem,sec)}|")
    with gzip.open(ROOT / f"{title}.calls.csv.gz", "wt", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["event", "layer", "operator", "signature", "stream", "start_us", "duration_us",
                         "mfu_pct", "mbu_pct", "input_shapes_dtypes", "output_shapes_dtypes"])
        for label, _, lo, hi in intervals:
            for i in range(lo, hi):
                signature, stream, start, sec = events[i]
                op = ops[i]
                compute = sum(mma / peak for mma, _, peak, _ in op["ops"].values() if peak)
                memory = (op["read"] + op["write"] + op["rw"]) / bandwidth
                writer.writerow([i, label, op["name"], signature, stream, start*1e6, sec*1e6,
                                 fmt(compute, sec), fmt(memory, sec), json.dumps(op["args"]), json.dumps(op["out"])])
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    with tarfile.open(ROOT.parent / "raw/pytorch210-and-audit.tar.gz") as archive:
        for title, member in CASES.items():
            trace = json.loads(gzip.decompress(archive.extractfile(member).read()))
            (ROOT / f"{title}.md").write_text(report(trace, title, member))
