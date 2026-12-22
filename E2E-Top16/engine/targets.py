"""Conditional transfers keyed by profiling evidence, never by model rank."""
from unittest.mock import patch

RULES = {
    "Router": ("Router", "BF16 2048×256, row-local projection"),
    "QSA": ("QSA", "P TP1 BF16 8192 query, sampled end positions only; D history unresolved"),
    "HC": ("HC", "gated backbone only; same-shape PR ratio with absolute target guard"),
    "GMM2": ("GMM2", "MXFP8/MXFP4 grouped 512×2048; expected routing distribution"),
    "routing": ("aux_local_dispatch", "Dispatch only, same local rows and top8"),
    "IndexScore": ("Indexer", "frozen: source shape and dtype incomplete"),
    "GDN_out": ("GDN_out", "BF16 4096×2048 projection"),
    "GDN_in": ("GDN_in", "frozen: fused input projection partition not established"),
    "Shared_up": ("Shared_up", "frozen: graph includes SwiGLU and requantization"),
    "Shared_down": ("Shared_down", "FP8 512×2048 projection"),
}


def rules(rows):
    result = []
    for r in rows:
        if not r["actual_us"] or not r["target_us"] or float(r["target_us"]) >= float(r["actual_us"]):
            continue
        pos = "routing" if r["op_type"] == "MoeInitRoutingV3" else r["position"]
        node, basis = RULES[pos]
        result.append(dict(r, node=node, transfer_basis=basis))
    assert len(result) == 21
    return result


def eligible(e, p, row, stage, archived):
    op = e["node"]
    if e["transfer_basis"].startswith("frozen") or row["tp"] != 1:
        return False
    tokens = row["b"] * row["query"]
    expected = 81 if e["case"] == "D2" else 7680 if e["hw"] == "A3" else 8192
    if tokens != expected:
        return False
    if op == "QSA":
        return e["case"] == "P2" and row["history"] + row["query"] in (16384,24576,32768,40960)
    if op == "GMM2":
        return (p["k"], p["n"], round(p["rows"])) == (512,2048,expected*8)
    if op == "aux_local_dispatch":
        first, end = row["stage_layers"][stage]
        return p["kernels"] == "Dispatch" and (e["hw"] != "A3" or (first,end) == (0,20))
    dims = {"Router":(2048,256), "GDN_out":(4096,2048), "Shared_down":(512,2048)}
    return (p["k"], p["n"], p["rows"]) == (*dims[op], expected)


def saving(k, row, stage, archived, entries, weight, step, rate, audit):
    if not entries:
        return 0.
    parts = archived.gpu.operators(row, stage)
    net = archived.wire(row, stage)
    delta = archived.matrix_delta(k, row, stage, parts)
    proposals = {}
    gmm_backbone = [p for p in parts if p["name"] == "GMM2" and p["section"] == "matrix"]
    gmm_draft = [p for p in parts if p["section"] == "matrix" and p["family"] == "Draft"
                 and p["name"].endswith("_GMM2")]
    backbone_delta = archived.matrix_delta(k, row, stage, gmm_backbone)["GMM2"]
    draft_delta = archived.matrix_delta(k, row, stage, gmm_draft)["GMM2"]
    assert abs(backbone_delta + draft_delta - delta["GMM2"]) < 1e-9
    scaled_delta = sum(p["target_ms"] *
                       (archived.scale(k[:3], "GMM2", p["rows"]) - 1)
                       for p in gmm_backbone)
    assert abs(scaled_delta - backbone_delta) < 1e-9
    families = ("GMM1", "GMM2", "Shared")
    altered = [dict(p, target_ms=p["target_ms"] + delta[p["family"]])
               if p["family"] in ("GMM1", "GMM2") else p for p in parts]
    sched = archived.schedule(net, altered, "target")
    budget = sum(sched["part_"+name] for name in families)
    assert abs(budget - sum(p["target_ms"] for p in altered if p["family"] in families)) < 1e-9
    backbone_budget = sum(p["target_ms"] for p in parts if p["family"] in families)
    backbone_budget += sum(archived.matrix_delta(k, row, stage,
                          [p for p in parts if p["family"] in families]).values())
    budget_gap = budget - backbone_budget
    ceiling = net["ep_ms"] * net["observed_ep_overlap"]
    for e in entries:
        op = e["node"]
        if op == "HC":
            continue
        for index, p in enumerate(parts):
            if p["name"] != op or not eligible(e, p, row, stage, archived):
                continue
            price = p
            if op == "QSA":
                with patch.object(archived.att, "sparse_tiles", archived.stress.no_reuse):
                    price = archived.att.estimate(row, op, p["calls"], False, p["core_query"])
            calls = p["calls"]
            base_us = p["target_ms"] * 1000 / calls
            effective_us = price["target_ms"] * 1000 / calls
            before = min(base_us, effective_us) if op == "QSA" else base_us
            if op == "GMM2":
                assert p["family"] == "GMM2" and p["section"] == "matrix"
                before *= archived.scale(k[:3], op, p["rows"])
            if op == "QSA":
                assert before <= base_us and before <= effective_us
            physical_floor = price["floor_ms"] * 1000 / calls
            dispatch = price.get("dispatch_ms", 0) * 1000 / calls
            launch = max(price.get("launch_floor_us", 0), price.get("launch_ms", 0) * 1000 / calls)
            fixed = launch if op == "aux_local_dispatch" else 0.
            floor = max(physical_floor + dispatch + fixed, launch)
            target = float(e["target_us"])
            observed = float(e["actual_us"])
            ratio_price = fixed + (before-fixed)*target/observed
            after = min(before, max(target, floor, ratio_price))
            if op == "aux_local_dispatch" and e["case"] == "D2":
                assert fixed > 0 and before >= floor and after-fixed >= physical_floor - 1e-9
            assert after >= min(before, floor) and after <= before
            if after < before:
                assert after >= physical_floor and after >= launch
            record = dict(**archived.ds.fields(k), layout=archived.gpu.layout(k), rate=rate,
                step=step, stage=stage, weight=weight, rank=e["rank"], node=op, calls=calls,
                part_index=index, query=row["query"], history=row["history"], sampled_us=observed,
                target_us=target, before_us=before, after_us=after, floor_us=floor,
                archived_part_us=base_us, effective_part_us=effective_us,
                physical_floor_us=physical_floor, launch_floor_us=launch, dispatch_us=dispatch, serial_fixed_us=fixed, ratio_price_us=ratio_price,
                scheduled_overlap_budget_ms=budget, backbone_only_budget_ms=backbone_budget,
                overlap_budget_gap_ms=budget_gap, overlap_ceiling_ms=ceiling,
                gmm2_backbone_delta_ms=backbone_delta if op == "GMM2" else None,
                gmm2_draft_delta_ms=draft_delta if op == "GMM2" else None,
                disposition="repriced" if after < before else "baseline already meets target or floor",
                basis=e["transfer_basis"], source=e["source"])
            proposals.setdefault(index, []).append(record)
    saved = gmm = matched_cost = 0.
    for index, records in proposals.items():
        selected = max(records, key=lambda r: r["after_us"])
        for r in records:
            r["applied"] = r is selected
            if not r["applied"]:
                r["disposition"] = "duplicate evidence for same graph part"
            audit.append(r)
        assert sum(r["applied"] for r in records) == 1
        old_cost = selected["before_us"] * parts[index]["calls"] / 1000
        separate = old_cost - selected["after_us"] * parts[index]["calls"] / 1000
        assert 0 <= separate <= old_cost
        matched_cost += old_cost
        saved += separate
        if selected["node"] == "GMM2":
            gmm += separate
    assert 0 <= gmm <= saved <= matched_cost
    overlap_loss = 0.
    if gmm and net["agrs_ms"] is None:
        overlap_loss = min(ceiling,budget)-min(ceiling,budget-gmm)
    for records in proposals.values():
        for record in records:
            record["stage_overlap_loss_ms"] = overlap_loss
    assert 0 <= overlap_loss <= gmm + 1e-9
    # 4.12 applies the kernel tail before adding exposed EP time.
    return saved*(1+net["tail_ratio"])-overlap_loss
