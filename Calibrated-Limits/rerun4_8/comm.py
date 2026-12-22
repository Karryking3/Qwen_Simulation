"""Communication model for one rank of a rerun4 TensorCast stage, in ms.

The archived A5 COMM buckets validate the reconstruction. A3 only records
outgoing PP time, so its EP/TP components are analytical estimates. We keep
the graph's BF16 payload, TP sharding and contiguous placement. Actual HCCL
can use different algorithms (notably Q38 A5 P uses AG/RS) and PP may send
additional states. No service-side KV transfers or fabric contention here.

floor_ms counts useful bytes on ideal links at balanced routing, in graph
dependency order. It is conditional on that payload and placement, not a
universal bound for compressed or locality-aware collectives. It may overlap
compute. Combine the two resource bounds with max, not addition.

comm_ms is the communication portion assumed exposed in a calibrated step.
Only saved_ms = comm_ms - exposed_ms is incremental. Never add comm_ms to
stage_ms or separately subtract profile intersections / timeline overlap.
"""
import csv
from functools import lru_cache
from math import ceil, log2, sqrt
from pathlib import Path
from statistics import NormalDist


BASE = Path(__file__).resolve().parents[1]
# A5-C8-C4-Calibration/configs/*/config.json, text_config. Both vocabularies
# have 248320 entries. Quantized experts consume the dispatch buffer locally.
SHAPE = {"Q4": (2048, 8, 256), "Q38": (2560, 10, 512)}
VOCAB = 248320


def _link(hw, size):
    """TensorCast device.py A3_INTERCONNECT / POD_1K, bytes/ms and ms."""
    if hw == "A5":
        # FULL_MESH on a group inside one 8-rank island.
        bw = 840e6 * (size - 1) / 7
        return bw, bw * .85, .0023, .005
    if hw == "A3":
        bw, latency = (224e6, .0002) if size == 2 else (196e6, .0005)
        return bw, bw * .70, latency, .010
    raise ValueError(hw)


def _critical_load(total, ep, experts):
    """Same finite-sample hotspot as tensor_cast.layers.moe_layer.

    All the archived configurations divide the experts exactly among ranks.
    Rank zero receives this many pairs from each participant, including self.
    """
    mean = total / ep
    z = NormalDist().inv_cdf((ep - .375) / (ep + .25))
    high = ceil(mean + z * sqrt(mean * (1 - 1 / ep)))
    capacity = min(total, ceil(total / experts) * (experts // ep))
    return min(total, max(high, ceil((high + 2 * capacity) / 3)))


@lru_cache(None)
def _overlaps(model, hw, role):
    """Duration-weighted fractions. Keep different models and phases apart.

    Q4 measures intersection with non-EP activity incl. draft. Q38 measures
    main-backbone compute only. A3 Q38 covers a subset of ranks, A5 covers
    all four. Never sum rank durations to form a step. No observed overlap
    on TP or PP is extrapolated into a saving.
    """
    if (model, hw, role) == ("Q4", "A3", "D"):
        path = BASE / "a3_752t/a3_ep_timing.csv"
        field = "ep_overlap_other_ms"
    elif model == "Q38":
        path = BASE / "q38_ranks" / ("q38_a3_main_partial_rank.csv" if hw == "A3"
                                    else "q38_a5_main_rank.csv")
        field = "ep_intersect_compute_ms"
    else:
        return {}
    with path.open(encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f)
                if r["case"].startswith(role) and r.get("split") != "boundary"
                and r.get("role") != "pad"]
    result = {}
    for case in sorted({r["case"] for r in rows}):
        samples = [r for r in rows if r["case"] == case]
        result[case] = (sum(float(r[field]) for r in samples)
                        / sum(float(r["ep_busy_ms"]) for r in samples))
    return result


def stage(row, i, active=None):
    """Per rank, per batch. active is useful requests on this DP, before padding.

    The archived D graph runs every draft block at verification width. The
    useful-byte bound allows one token per draft and excludes graph padding.
    TP has an AR plus a sharded AG per block and a final vocabulary AG per
    forward on the last stage. PP is charged to the sender exactly once.
    """
    hw, model, case = row["hw"], row["model"], row["case"]
    tp, ep, pp = row["tp"], row["ep"], row["pp"]
    q, b = row["query"], row["b"]
    active = b if active is None else active
    if not 0 < active <= b or not 0 <= i < pp or ep != tp * row["dp"]:
        raise ValueError((i, pp, active, b, ep, tp, row["dp"]))
    hidden, topk, experts = SHAPE[model]
    width = 2 * hidden
    start, end = row["stage_layers"][i]
    last = i == pp - 1
    draft = row["mtp"] if last else 0
    layers = end - start + draft
    n = q * b
    useful = active * (q * (end - start) + draft)
    ep_ms = ep_floor = ep_bytes = ep_graph = 0.
    if ep > 1:
        peak, bw, lat, launch = _link(hw, ep)
        # Dispatch and combine exclude local pairs. The graph uses the
        # bottleneck of send and receive, with TP-local shard padding.
        high = _critical_load(ceil(n / tp) * topk, ep, experts)
        ep_graph = 2 * layers * (ep - 1) * high * width
        ep_ms = 2 * layers * (launch + log2(ep) * lat) + ep_graph / bw
        ep_bytes = 2 * (ep - 1) / ep * (useful / tp) * topk * width
        ep_floor = ep_bytes / peak
    tp_ms = tp_floor = tp_bytes = tp_graph = 0.
    if tp > 1:
        peak, bw, lat, launch = _link(hw, tp)
        frac = (tp - 1) / tp
        ring = 2 * frac * n * width
        tree = 2 * n * width
        ar_ms, ar_bytes = min((2 * (tp - 1) * lat + ring / bw, ring),
                              (2 * log2(tp) * lat + tree / bw, tree))
        shard = (tp - 1) * ceil(n / tp) * width
        ag = launch + log2(tp) * lat
        # P samples the last token only. D gathers all verified logits
        # followed by a single sample per proposal.
        logits = 2 * VOCAB * frac * (q + draft if draft else 1) if last else 0
        tp_ms = layers * (launch + ar_ms + ag + shard / bw)
        tp_ms += ((draft + 1) * ag if last else 0) + b * logits / bw
        tp_graph = layers * (ar_bytes + shard) + b * logits
        tp_bytes = 3 * frac * useful * width + active * logits
        tp_floor = tp_bytes / peak
    pp_ms = row["stage_link_ms"][i]
    pp_bytes = 0 if last else active * q * width
    pp_graph = 0 if last else n * width
    pp_floor = 0 if last else pp_bytes / _link(hw, pp * ep)[0]
    native = ep_ms + tp_ms + pp_ms
    # Negative timeline correction is treated as already hidden, even if it
    # came from non-communication ops. Also cap by the non-backbone residual.
    residual = row["stage_ms"][i] - sum(x["ms"] for x in row["stage_ops"][i].values())
    timeline = max(0., -row.get("timeline_delta_ms", 0.), native - residual)
    rates = _overlaps(model, hw, case[0]) if ep > 1 else {}
    # P3 has a 128K history. Use P128 as proxy. The engineering scenario
    # transfers the best *case average* seen on that model/platform/role,
    # not a single-rank maximum. Transfer to other layouts is conditional.
    current = rates.get(case[0] + ("16" if case.endswith("1") else "128"), 0.)
    target = max(rates.values(), default=0.)
    eligible = ep_ms * ((end - start) / layers if model == "Q38" else 1.)
    # The graph timeline and the fitted residual can describe the same
    # overlap. Reserve the larger amount once, then credit only the change.
    overlap = min(native, max(timeline, eligible * current))
    comm = native - overlap
    exposed = max(0., native - max(overlap, eligible * target))
    return dict(comm_ms=comm, floor_ms=ep_floor + tp_floor + pp_floor,
                exposed_ms=exposed, saved_ms=comm - exposed,
                graph_comm_ms=native, prior_overlap_ms=overlap,
                ep_overlap=current, ep_target=target, ep_ms=ep_ms, tp_ms=tp_ms, pp_ms=pp_ms,
                ep_floor_ms=ep_floor, tp_floor_ms=tp_floor, pp_floor_ms=pp_floor,
                wire_bytes=ep_bytes + tp_bytes + pp_bytes, ep_bytes=ep_bytes,
                tp_bytes=tp_bytes, pp_bytes=pp_bytes,
                graph_wire_bytes=ep_graph + tp_graph + pp_graph)
