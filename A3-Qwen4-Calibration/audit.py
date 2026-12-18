"""Audit observed durations and validate held-out A3 operator predictions."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

from extract import check, scan
from a3_qwen_calibration import PROFILE_ID, a3_qwen_work, predict_us, regime_key

HERE = Path(__file__).resolve().parent
BASE_OPS = {
    "grouped_matmul_quant_int4_swiglu": "GMM1",
    "grouped_matmul_quant_int4": "GMM2",
    "linear_attn_chunk_gated_delta_rule": "GDN",
    "linear_attn_recurrent_gated_delta_rule": "GDN",
    "qsa_indexer": "Indexer",
    "qsa_sparse_attention": "QSA",
}
SHAPE = ("case", "q", "seq_est", "local_batch", "graph_batch", "op")


def references():
    out = {}
    for phase in "PD":
        for row in json.loads((HERE / f"baseline_{phase}.json").read_text(encoding="utf8")):
            for signature, (n, us) in row["events"].items():
                k, tokens = signature.split(":")
                if k not in BASE_OPS:
                    continue
                op = BASE_OPS[k]
                key = phase, row["q"], row["seq"], row["batch"], op
                check(key not in out and n == {"GDN": 30, "QSA": 10, "Indexer": 10}.get(op, 40), signature)
                out[key] = (us, int(tokens))
    return out


def grouped(rows, fields):
    buckets = defaultdict(list)
    for r in rows:
        buckets[tuple(r[k] for k in fields)].append(r)
    return buckets


def operator_table(rows, parts):
    out = []
    for keys, items in grouped(rows, SHAPE + parts).items():
        r = dict(zip(SHAPE + parts, keys))
        case, q, seq, b, graph, op = keys[:6]
        decode = case[0] == "D"
        work = a3_qwen_work(q, seq, b, decode=decode, graph_batch=graph)[op]
        times = work.limits()
        observed = median(x["median_us"] for x in items)
        check(observed > 0, keys)
        pmu = {}
        for k in ("aic_mac_time(us)", "aiv_vec_time(us)"):
            values = [x[k] for x in items if x[k] is not None]
            pmu[k] = median(values) if values else None
        out.append(
            dict(
                **r,
                rank_steps=len(items),
                calls=sum(x["calls"] for x in items),
                actual_us=observed,
                **times,
                roof_pct=100 * times["roof_us"] / observed,
                compute_pct=100 * times["compute_us"] / observed,
                payload_pct=100 * times["payload_us"] / observed,
                alternate_io_pct=100 * times["alternate_io_us"] / observed,
                **pmu,
                precision=work.precision,
                useful_flops=work.flops,
                payload_bytes=work.payload,
                alternate_bytes=work.alternate,
            )
        )
    return out


def fit(rows):
    anchors = {}
    for r in rows:
        if r["split"] != "train":
            continue
        check(r["rank"] == 0, "rank leak")
        regime = regime_key(r["q"], r["local_batch"], r["graph_batch"], r["case"][0] == "D")
        eta = r["roof_us"] / r["actual_us"]
        check(0 < eta <= 1, ("investigate workload, possible peak violation", r))
        anchors.setdefault(regime, {}).setdefault(r["op"], {})[str(r["seq_est"])] = eta
    return {"id": PROFILE_ID, "anchors": anchors}


def score(rows, profile, baseline):
    for r in rows:
        phase, q, seq, b, g, op = (r[k] for k in SHAPE)
        t = r["actual_us"]
        raw, tokens = baseline.get((phase[0], q, seq, g, op), (None, None))
        check((raw is not None) == (op in BASE_OPS.values()), r)
        cal = predict_us(profile, op, q, seq, b, decode=phase[0] == "D", graph_batch=g)
        r.update(
            baseline_us=raw,
            baseline_first_dim=tokens,
            baseline_error_pct=100 * (raw / t - 1) if raw is not None else None,
            calibrated_us=cal,
            calibrated_error_pct=100 * (cal / t - 1),
        )


def validate(rows):
    holdout = [r for r in rows if r["split"] != "train"]
    summary = []
    for phase in ("P", "D", "all"):
        sub = [r for r in holdout if phase == "all" or r["case"][0] == phase]
        for split in ("rank", "time", "length", "all"):
            part = [r for r in sub if split == "all" or r["split"] == split]
            if not part:
                continue
            for op in ("matched5", "without_gdn", "all_ops", *sorted({r["op"] for r in part})):
                group = [
                    r
                    for r in part
                    if op == "all_ops"
                    or op == r["op"]
                    or (op == "matched5" and r["baseline_us"] is not None)
                    or (op == "without_gdn" and r["baseline_us"] is not None and r["op"] != "GDN")
                ]
                if not group:
                    continue
                before = [abs(r["baseline_error_pct"]) for r in group if r["baseline_us"] is not None]
                after = [abs(r["calibrated_error_pct"]) for r in group]
                summary.append(
                    dict(
                        phase=phase,
                        split=split,
                        op=op,
                        groups=len(group),
                        baseline_mape_pct=mean(before) if len(before) == len(group) else None,
                        calibrated_mape_pct=mean(after),
                        max_ape_pct=max(after),
                    )
                )
    return summary


def gdn_comparison(rows):
    """Amortize three ten-layer commit calls over 30 verification layers."""
    out = []
    for (case, rank, split), items in grouped(rows, ("case", "rank", "split")).items():
        if case[0] != "D":
            continue
        core, commit = (next(r for r in items if r["op"] == key) for key in ("GDN", "GDN_commit"))
        total = core["actual_us"] + commit["actual_us"] / 10
        predicted = core["calibrated_us"] + commit["calibrated_us"] / 10
        raw = core["baseline_us"]
        out.append(
            dict(
                case=case,
                rank=rank,
                split=split,
                core_us=core["actual_us"],
                commit_per_layer_us=commit["actual_us"] / 10,
                equivalent_us=total,
                baseline_us=raw,
                calibrated_us=predicted,
                baseline_error_pct=100 * (raw / total - 1),
                calibrated_error_pct=100 * (predicted / total - 1),
            )
        )
    return out


def sensitivity(rows):
    out = []
    for r in rows:
        case, q, s, b, g, op = (r[k] for k in SHAPE)
        if case[0] != "D" or op not in ("Indexer", "QSA", "GMM1", "GMM2", "GDN_commit"):
            continue
        for seq in (s - 512, s, s + 512) if op in ("Indexer", "QSA") else (s,):
            for batch in sorted({b, g}):
                work = a3_qwen_work(q, seq, batch, decode=True, graph_batch=g)[op]
                out.append(
                    dict(
                        case=case,
                        op=op,
                        assumed_seq=seq,
                        assumed_active=batch,
                        graph=g,
                        **work.limits(),
                        observed_us=r["actual_us"],
                    )
                )
    return out


def write_table(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: round(v, 6) if type(v) is float else v for k, v in r.items()})


def run(tables, folder):
    useful = [r for r in tables["steps"] if r["split"] not in ("boundary", "mixed")]
    ops = operator_table(useful, ("rank", "split"))
    summary = operator_table(useful, ())
    profile = fit(ops)
    baseline = references()
    score(ops, profile, baseline)
    score(summary, profile, baseline)
    tables["gdn_scope"] = gdn_comparison(ops)
    checks = validate(ops)
    # Separate per-step check so median windows cannot hide transient changes.
    stepwise = [dict(r, actual_us=r["median_us"]) for r in useful if r["split"] != "train"]
    score(stepwise, profile, baseline)
    tables["step_validation"] = validate(stepwise)
    tables.update(operators=ops, summary=summary, validation=checks, sensitivity=sensitivity(summary))
    folder.mkdir(exist_ok=True, parents=True)
    (folder / "profile.json").write_text(json.dumps(profile, indent=2, sort_keys=True) + "\n", encoding="utf8")
    for k, v in tables.items():
        write_table(folder / f"{k}.csv", v)
    print({k: len(v) for k, v in tables.items()})
    for x in checks:
        if x["op"] == "matched5" and x["split"] == "all":
            print(x)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    args = parser.parse_args()
    run(scan(args.archives), args.output)
