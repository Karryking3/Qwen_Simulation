"""Run a new calibrated CPU scenario. Values are estimated TPS per physical card."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "review4_11"))
from bridge import CASES, SUMMARY, d_eval, ds, gpu, p_eval
from path49 import schedule, wire

FAMILIES = ("GMM1 GMM2 QSA GDN Indexer HC AuxHC Projection Draft Shared Router "
            "Route Activation Norm Cache Quant PLE AuxPLE Head Sampling").split()


def options():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", choices=ds.MODELS, help="default: both models")
    p.add_argument("--platform", choices=ds.MTPS, help="default: both platforms")
    p.add_argument("--case", choices=ds.TAGS, help="default: all five cases")
    p.add_argument("--mtp", default="observed", help="D only, observed or fraction from 0 to 1")
    p.add_argument("--gate-ms", type=float, help="one case only: strict mean TTFT or stable TPOT limit")
    p.add_argument("--time-scale", action="append", metavar="FAMILY=MULTIPLIER", default=[],
                   help="repeatable operator time multiplier, families: "+", ".join(FAMILIES))
    p.add_argument("--no-ep-overlap", action="store_true", help="charge all backbone EP transfer time")
    p.add_argument("--graphs-dir", type=Path, help="new raw1..raw4, same four sampling plans")
    p.add_argument("--out", required=True, type=Path, help="new output directory")
    args = p.parse_args()
    if args.out.exists():
        p.error("choose a new output directory")
    if args.gate_ms is not None and (not args.case or not math.isfinite(args.gate_ms) or args.gate_ms <= 0):
        p.error("--gate-ms needs a single --case and a finite, positive value")
    try:
        if args.mtp != "observed":
            args.mtp = float(args.mtp)
            if not 0 <= args.mtp <= 1 or (args.case or "").startswith("P"):
                p.error("--mtp needs a D case or a full matrix, and a fraction in [0,1]")
        factors = {}
        for spec in args.time_scale:
            name, value = spec.split("=")
            value = float(value)
            if name not in FAMILIES or name in factors or not math.isfinite(value) or value <= 0:
                p.error("specify each known operator once, with a finite positive multiplier")
            factors[name] = value
        args.factors = factors
    except ValueError:
        p.error("expected --mtp observed or 0..1 and --time-scale FAMILY=positive_number")
    return args


def use_graphs(folder):
    """Switch only the device input grid. The measurements remain the calibration source."""
    root = folder.resolve() if folder else ds.V4
    fingerprint = hashlib.sha256()
    for i in range(1,5):
        part = root / f"raw{i}"
        plan = json.loads((part/"plan.json").read_bytes())
        expected = json.loads((ds.V4/part.name/"plan.json").read_bytes())
        if plan != expected:
            raise ValueError(f"{part.name} has a different plan; recalibrate before changing geometry")
        for filename in ["plan.json", "version.json"]+[f"{n:03}.jsonl" for n in range(len(plan))]:
            fingerprint.update(hashlib.sha256((part/filename).read_bytes()).digest())
    if ds.graphs.cache_info().currsize:
        raise RuntimeError("select graphs before loading any layouts")
    ds.V4 = root
    return fingerprint.hexdigest()


def stage_cost(k, row, i, rate, args, seen):
    parts = gpu.operators(dict(row, acceptance=rate) if rate is not None else row, i)
    for part in parts:
        name = part["family"]
        if name in args.factors:
            seen.add(name)
            part["target_ms"] = max(part["floor_ms"], part["target_ms"] * args.factors[name])
    cost = schedule(wire(row,i), parts, "target")
    return cost["elapsed_ms"] + (cost["hidden_ms"] if args.no_ep_overlap else 0.)


def candidate(k, args, seen):
    c = k[:3]
    d = c[2].startswith("D")
    base = SUMMARY[c]
    gate = args.gate_ms or ds.GATES[c[2]]
    result = dict(**ds.fields(k), layout=gpu.layout(k),
                  metric="stable_output" if d else "equivalent_input" if c[2]=="P3" else "input",
                  gate_ms=gate, historical_tps=float(base["observed"]), historical_ms=float(base["observed_ms"]),
                  historical_pass=float(base["observed_ms"]) < gate)
    if d:
        rate = float(base["actual_rate"]) if args.mtp=="observed" else args.mtp
        pool = ds.memory(k)
        times = [sum(w*stage_cost(k,r,0,rate,args,seen) for r,w in gpu.shapes(k,b))
                 for b in range(1, pool["memory_dp"]+1)]
        point = d_eval(k,times,rate,gate=gate)
        result.update(mtp=rate, drafts=ds.MTPS[c[1]], capacity=pool["group_cap"])
    else:
        blocks,hit = ds.p_groups(k)
        margin = min(r["left_gib"] for r in blocks)
        result.update(prefix_tokens=hit, margin_gib=margin)
        if margin < 0:
            return dict(result,status="memory")
        times = [stage_cost(k,r,i,None,args,seen) for r in blocks for i in range(k[4])]
        point = p_eval(k,times,gate=gate)
    if not point or point["tps"] is None or point["ms"]>=gate:
        return dict(result,status="latency")
    result.update(status="pass", tps=point["tps"], mean_ms=point["ms"],
                  vs_history_pct=100*(point["tps"]/result["historical_tps"]-1))
    if d:
        result.update(clients=point["pressure"], mean_decode=point["active"],
                      full_output_tps=point.get("full"))
    else:
        result.update(clients=int(base["old_clients"]), rr=point["pressure"],
                      done_qps=point["tps"]*ds.CARDS[c[0]]/ds.p_sources()[c]["tokens_per_req"],
                      recompute_tps=point["tps"]*(ds.model.LENGTH[c[2]]-hit)/ds.p_sources()[c]["tokens_per_req"])
    return result


def main():
    if not __debug__:
        raise SystemExit("Python assertions must be enabled")
    args = options()
    digest = use_graphs(args.graphs_dir)
    seen, rows, winners = set(), [], []
    filters = (args.model, args.platform, args.case)
    for c in CASES:
        if any(tag and tag != value for tag,value in zip(filters,c)):
            continue
        choices = [candidate(k,args,seen) for k in sorted(ds.graphs()) if k[:3]==c]
        rows.extend(choices)
        top = max((r for r in choices if r["status"]=="pass"), key=lambda r:r["tps"], default=None)
        if top is None:
            top = dict(model=c[0], hw=c[1], case=c[2], status="no_feasible_layout",
                       gate_ms=args.gate_ms or ds.GATES[c[2]])
        winners.append(top)
        print(*c,top["status"],top.get("layout",""),"TPS/card",round(top["tps"],3) if "tps" in top else "N/A")
    unused = set(args.factors)-seen
    if unused:
        raise SystemExit("No matching calls for "+", ".join(sorted(unused)))
    args.out.mkdir(parents=True)
    ds.write(args.out,"summary",winners)
    ds.write(args.out,"candidates",rows)
    config = dict(model=args.model,platform=args.platform,case=args.case,mtp=args.mtp,gate_ms=args.gate_ms,
                  time_scale=args.factors,no_ep_overlap=args.no_ep_overlap,graphs_sha256=digest,
                  graph_source="external" if args.graphs_dir else "archive")
    (args.out/"scenario.json").write_text(json.dumps(config,indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
