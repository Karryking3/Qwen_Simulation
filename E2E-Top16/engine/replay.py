"""Reprice exact-shape gated HC calls and replay paired 4.12 services."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path
import sys
import targets

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


PR = {(r["phase"], int(r["rows"])): (float(r["before_us"]), float(r["after_us"]))
      for r in read(HERE / "hc19731.csv")}


def run(source, out):
    root = source / "Calibrated-Limits/rerun4_12"
    dependencies = set()
    def track_reads(event, args):
        if event == "open" and isinstance(args[0], str):
            path = Path(args[0]).absolute()
            if source in path.parents and path.suffix != ".pyc":
                dependencies.add(path)
    sys.addaudithook(track_reads)
    sys.path.insert(0, str(root))
    import run412 as archived
    import paired
    from run412 import CASES, SUMMARY, bridge, ds, engine, gpu, wire

    provenance = bridge.check_io()
    bridge.targets()
    baseline = {(r["model"], r["hw"], r["case"], r["mode"]): r
                for r in read(root / "results/summary.csv")}
    evidence = []
    target_audit = []
    top = read(REPO / "team_matrix20/v4/top16.csv")
    target_rules = targets.rules(top)
    by_case = {c: [r for r in target_rules if (r["model"],r["hw"],r["case"]) == c] for c in CASES}

    @lru_cache(None)
    def costs(k, rate):
        d = k[2][0] == "D"
        before, after, unfused, sensitivity, conditional = [], [], [], [], []
        if d:
            groups = ([(r, w, 0) for r, w in gpu.shapes(k, b)]
                      for b in range(1, ds.memory(k)["memory_dp"] + 1))
        else:
            groups = ([(r, 1, i)] for r in ds.p_groups(k)[0] for i in range(k[4]))
        for step, group in enumerate(groups, 1):
            old = new = slow = relative = full = 0.
            for shape, weight, stage_index in group:
                row = dict(shape, acceptance=rate) if d else shape
                values = archived.stage(k, row, stage_index)
                saved = relative_saved = guarded_saved = 0.
                if k[:2] == ("Q4", "A5"):
                    for part in gpu.operators(row, stage_index):
                        if part["section"] != "matrix" or part["name"] != "HC":
                            continue
                        # Last backbone mixer and all draft scopes retain their archived cost.
                        a, b = row["stage_layers"][stage_index]
                        calls = part["calls"] - int(stage_index == k[4] - 1)
                        assert calls == 2 * (b - a)
                        sample = PR.get((k[2][0], part["rows"]))
                        prior = part["target_us"] * archived.scale(k[:3], "HC", part["rows"])
                        floor = max(part["floor_us"], part["launch_floor_us"])
                        assert prior >= floor
                        target = transfer = prior
                        reason = "no exact local row sample"
                        if sample and row["tp"] == 1:
                            target = min(prior, max(floor, sample[1]))
                            transfer = min(prior, max(floor, prior * sample[1] / sample[0]))
                            reason = "exact local rows and TP1, absolute PR timing with model floor"
                        elif sample:
                            reason = "TP differs from measured route"
                        assert floor <= min(target, transfer) <= max(target, transfer) <= prior
                        saved += calls * (prior - target) / 1000
                        relative_saved += calls * (prior - transfer) / 1000
                        if sample:
                            guarded_saved += calls * (prior - min(prior,max(transfer,sample[1]))) / 1000
                        evidence.append(dict(**ds.fields(k),layout=gpu.layout(k), step=step,
                            stage=stage_index, rate=rate, weight=weight, query=row["query"], history=row["history"],
                            local_rows=part["rows"], profiling_name="TextGatedResidual",
                            calls=calls, model_before_us=prior, model_after_us=target,
                            ratio_sensitivity_us=transfer, model_floor_us=floor, physical_floor_us=part["floor_us"],
                            launch_floor_us=part["launch_floor_us"], pr_before_us=sample[0] if sample else None,
                            pr_after_us=sample[1] if sample else None, reason=reason,
                            source="4.12 matrix_delta + hc19731.csv", timing_kind="model"))
                # HC is serialized in 4.12. Reprice its two gated calls per
                # backbone layer, including 4.12's kernel-dependent tail.
                tail = 1 + wire(row, stage_index)["tail_ratio"] if saved or relative_saved else 1.
                change = saved * tail
                relative += weight * (values["fused"] - relative_saved * tail)
                extra = targets.saving(k, row, stage_index, archived, by_case[k[:3]], weight,
                                       step, rate, target_audit)
                full_stage = values["fused"] - guarded_saved * tail - extra
                assert 0 < full_stage <= values["fused"] + 1e-9
                assert 0 <= saved*tail < values["fused"]
                assert 0 <= relative_saved*tail < values["fused"]
                full += weight * full_stage
                old += weight * values["fused"]
                new += weight * (values["fused"] - change)
                slow += weight * values["unfused"]
            assert 0 < new <= old + 1e-9
            before.append(old)
            after.append(new)
            unfused.append(slow)
            sensitivity.append(relative)
            assert 0 < full <= old + 1e-9 and 0 < relative <= old + 1e-9
            conditional.append(full)
        return before, after, unfused, sensitivity, conditional

    candidates, curves, summaries, fixed = [], [], [], []
    for c in CASES:
        print("start", *c, flush=True)
        d = c[2][0] == "D"
        ref = engine.anchor(c)
        actual_rate = ds.d_sources()[c]["rate"] if d else None
        raw = costs(ref, actual_rate)[2]
        fit = paired.fit_decode(c, raw) if d else None
        for mode in ("actual", "fixed75"):
            rate = (actual_rate if mode == "actual" else .75) if d else None
            rows = []
            for k in sorted(k for k in ds.graphs() if k[:3] == c):
                before, after, _, relative, conditional = costs(k, rate)
                cached = {}
                memory = None
                for tag, times in (("baseline412", before), ("hc19731", after),
                                   ("hc_ratio_sensitivity", relative), ("full_conditional", conditional)):
                    key = tuple(times)
                    if key not in cached:
                        points = paired.curve(k, times, rate, fit) if d else None
                        best = paired.pick(points) if d else (
                            paired.prefill(k, times, raw) if min(r["left_gib"] for r in ds.p_groups(k)[0]) >= 0 else None)
                        cached[key] = best, points
                    best, points = cached[key]
                    if d:
                        curves.extend(dict(**ds.fields(k), mode=mode, scenario=tag, rate=rate, **p)
                                      for p in points)
                    if k == ref:
                        clients = int(SUMMARY[c]["old_clients"])
                        same = paired.pick(points, clients) if d else paired.prefill(k, times, raw, True)
                        fixed.append(dict(requested_clients=clients, **archived.point(k, tag, mode, rate, same)))
                    point = archived.point(k, tag, mode, rate, best)
                    memory_fields = ("capacity", "default_cap", "memory_margin_at_cap_gib") if d else ("margin_gib",)
                    state = tuple(point[n] for n in memory_fields)
                    if memory is None:
                        memory = state
                    assert state == memory, (k, mode, tag)
                    rows.append(point)
            winners = archived.winners(rows)
            base = winners[mode, "baseline412"]
            expected = baseline[(*c, mode if d else "both")]
            bridge.close(base["tps"], expected["limit"], 1e-4)
            assert base["layout"] == expected["limit_layout"]
            best = winners[mode, "hc19731"]
            sensitive = winners[mode, "hc_ratio_sensitivity"]
            full = winners[mode, "full_conditional"]
            for point in (base, best, sensitive, full):
                assert point["mean_ms"] < point["gate_ms"]
                if d:
                    assert point["avg_decode"] <= point["capacity"]
                    assert point["memory_margin_at_cap_gib"] >= -1e-7
                else:
                    assert point["margin_gib"] >= 0
            summaries.append(dict(**best, baseline_tps=base["tps"], baseline_layout=base["layout"],
                                  baseline_clients=base["clients"], baseline_mean_ms=base["mean_ms"],
                                  sensitivity_tps=sensitive["tps"], sensitivity_layout=sensitive["layout"],
                                  sensitivity_delta_pct=100*(sensitive["tps"]/base["tps"]-1),
                                  delta_pct=100*(best["tps"]/base["tps"]-1),
                                  full_tps_per_card=full["tps"], full_layout=full["layout"],
                                  full_clients=full["clients"], full_mean_ms=full["mean_ms"],
                                  full_delta_pct=100*(full["tps"]/base["tps"]-1),
                                  historical_tps=expected["measured"], tune412_tps=expected["tune"]))
            candidates.extend(rows)
            print("verified", *c, mode, summaries[-1]["delta_pct"], flush=True)

    verdicts = []
    for e in target_rules:
        hits = [x for x in target_audit if (x["hw"],x["case"],x["rank"]) == (e["hw"],e["case"],e["rank"])]
        hc = e["node"] == "HC"
        verdicts.append({**e, "mapped_rows": len(hits) if not hc else
                         sum(x["case"]=="P2" and x["local_rows"]==8192 for x in evidence),
                         "repriced_rows": sum(x["after_us"]<x["before_us"] for x in hits),
                         "disposition": ("distinct layer subsets validated; shared PR guard already met" if hc else
                            "conditional transfer audited" if hits else e["transfer_basis"] if
                            e["transfer_basis"].startswith("frozen") else "frozen: no verified candidate shape")})
    coverage = []
    for row in summaries:
        c = tuple(row[n] for n in ("model","hw","case"))
        rate = row["rate"]
        hits = [x for x in target_audit if tuple(x[n] for n in ("model","hw","case")) == c
                and x["rate"] == rate]
        hc = [x for x in evidence if tuple(x[n] for n in ("model","hw","case")) == c
              and x["rate"] == rate]
        def names(rows, changed):
            return ",".join(sorted({x["node"] for x in rows if not changed or x["after_us"]<x["before_us"]}))
        coverage.append(dict(model=c[0],hw=c[1],case=c[2],mode=row["mode"],rate=rate,
            targets=len(by_case[c]), mapped=names(hits,False), repriced=names(hits,True),
            winning_layout=row["full_layout"],
            winning_layout_repriced=names([x for x in hits if x["layout"]==row["full_layout"]],True),
            strict_hc_repriced_rows=sum(x["model_after_us"]<x["model_before_us"] for x in hc),
            conditional_hc_repriced_rows=sum(x["pr_after_us"] is not None and x["tp"]==1 and
                max(x["ratio_sensitivity_us"],x["pr_after_us"])<x["model_before_us"] for x in hc),
            frozen_targets=" | ".join(f'{v["rank"]} {v["node"]}: {v["disposition"]}' for v in verdicts
                if (v["model"],v["hw"],v["case"])==c and not v["mapped_rows"])))
    for r in top:
        key = r["model"], r["hw"], r["case"], r["position"]
        changed = key == ("Q4", "A5", "P2", "HC") and r["target_basis"].startswith("PR T8192")
        r["selected_profile_target_us"] = r["target_us"] if changed else r["actual_us"]
        r["selected_profile_target_mfu_pct"] = r["target_mfu_pct"] if changed else r["actual_mfu_pct"]
        r["selected_profile_target_mbu_pct"] = r["target_mbu_pct"] if changed else r["actual_mbu_pct"]
        r["selected_profile_target_kind"] = "model projection" if changed else r["timing_kind"]
        r["service_note"] = ("profile-side target; candidate-local costs and coverage in hc_mapping.csv"
                             if key[:2] == ("Q4", "A5") and key[3] == "HC"
                             else "see target_verdicts.csv and target_mapping.csv for conditional graph transfer")
    assert Counter((r["model"],r["hw"],r["case"]) for r in top) == dict.fromkeys(CASES, 16)
    assert len(summaries) == 40
    for records in (target_audit, evidence):
        assert len(records) == len({tuple(r.items()) for r in records}), "Duplicate audit rows"
    out.mkdir(parents=True, exist_ok=True)
    outputs = dict(service=summaries, candidates=candidates, decode_curve=curves,
                   fixed_load=fixed, hc_mapping=evidence, top16=top, target_verdicts=verdicts, target_mapping=target_audit, case_coverage=coverage)
    for name, rows in outputs.items():
        ds.write(out, name, rows)
    assert provenance == bridge.check_io()
    files = [root / n for n in ("run412.py", "paired.py", "results/summary.csv")]
    files += [HERE / "replay.py", HERE / "targets.py", HERE / "hc19731.csv", REPO / "team_matrix20/v4/top16.csv"]
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    dependency_digests = {str(p.relative_to(source)): digest(p)
                          for p in sorted(dependencies.copy()) if p.is_file()}
    (out / "archive-dependencies.json").write_text(json.dumps(dependency_digests, indent=2)+"\n")
    (out / "manifest.json").write_text(json.dumps(dict(python=sys.version, upstream=provenance,
        inputs={p.name: digest(p) for p in files}, counts={n: len(r) for n,r in outputs.items()},
        outputs={p.name:digest(p) for p in sorted(out.iterdir()) if p.suffix in (".csv",".json") and p.name != "manifest.json"}), indent=2)+"\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, default=REPO.parent / "Qwen_Simulation")
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    run(args.source.resolve(), args.out.resolve())
