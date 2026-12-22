"""Evidence-constrained pricing and full re-selection on the archived 4.9 grid."""
import argparse
import hashlib
import json
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import median
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "review4_11"
sys.path.insert(0, str(PREV))
import bridge
import stress
import paired
from bridge import CASES, SUMMARY, ds, gpu, engine
import attention49 as att
from common49 import roof, comm
from path49 import wire, schedule
from auxiliary49 import agrs_extra_ms

OPS = ("HC", "GMM1", "GMM2")
PATH = ("old", "hc", "matrix", "attention", "fused", "unfused")


@lru_cache(None)
def anchors():
    return [r for r in stress.sample_summary() if r["op"] in OPS]


@lru_cache(None)
def grid(model, hw, case, op, alternative=False):
    # At equal local rows keep the matching context where available.
    # Other lengths of the same phase supply short/long batch support.
    if (model, hw) == ("Q38", "A3"):
        model, hw = ("Q38", "A5") if alternative else ("Q4", "A3")
    prefer = "P2" if case == "P3" else case
    by_row = defaultdict(list)
    for x in anchors():
        if (x["model"], x["hw"], x["case"][0], x["op"]) == (model, hw, case[0], op):
            by_row[x["local_rows"]].append(x)
    xs = sorted(by_row)
    ys = []
    for n in xs:
        subset = [x for x in by_row[n] if x["case"] == prefer] or by_row[n]
        ys.append(median(x["reference_us"]/x["target_us"] for x in subset))
    assert xs and min(ys) > 0
    return xs, ys


def scale(c, op, rows, alternative=False):
    xs, ys = grid(*c, op, alternative)
    return max(1., ds.linear(xs, ys, min(rows, xs[-1])))


def matrix_delta(k, row, i, parts, alternate=False):
    # Adjust 2 mixers per backbone layer, 2 per draft. Leave the distinct
    # gate-free final mixer alone. GMM1 reference includes routed SwiGLU.
    out = dict.fromkeys(OPS, 0.)
    for p in parts:
        op = p["name"].split("_")[-1]
        if p["section"] != "matrix" or op not in OPS:
            continue
        count = p["calls"]
        if op == "HC":
            if p["family"] == "Draft":
                assert count % 3 == 0
                count = count//3 * 2
            else:
                count -= int(i == row["pp"]-1)
                a,b = row["stage_layers"][i]
                assert count == 2*(b-a)
        factor = scale(k[:3], op, p["rows"], alternate)
        out[op] += p["target_us"] * count * (factor-1) / 1000
    return out


@lru_cache(None)
def gdn_pair(m,h,t,tp,q,end):
    """Q38 A5 TP2 source for the measured and proposed H/O paths."""
    other = "P2" if t == "P3" else t
    ev, = [x for x in att.SNAP["counters"]
           if (x["model"],x["case"],x["op"]) == (m,other,"GDN")]
    ref = dict(att.source(m,h,t,"GDN"), ref_model=m,ref_tp=2,ref_q=8192,ref_b=1,
               ref_ms=ev["observed_us"]/1000,mac=ev["mac"],vec=ev["vec"],
               mte=max(ev["cube_mte"],ev["vec_mte"]))
    sample = dict(model=m,hw=h,case=t,tp=tp,query=q,b=1,history=end-q)
    src = att.work(m,h,2,8192,ref["ref_end"],1,False,"GDN")
    with patch.object(att,"source",lambda *x: ref), patch.object(att,"basis",lambda *x: src):
        v = att.estimate(sample,"GDN",1)
    return v["target_ms"], v["slow_ms"]


def stage(k, row, i):
    m,h,t = k[:3]
    net = wire(row,i)
    parts = gpu.operators(row,i)
    old = schedule(net,parts,"target")
    base = old["elapsed_ms"]
    tail = 1 + net["tail_ratio"]
    delta = matrix_delta(k,row,i,parts)
    hc = base + delta["HC"]*tail
    matrix = base + sum(delta.values())*tail
    # 4.9 uses the maximum of measured and assumed tiled EP overlap. Recompute
    # that overlap if grouped work has changed, without changing the raw costs.
    altered = [dict(p,target_ms=p["target_ms"]+delta[p["family"]])
               if p["family"] in ("GMM1","GMM2") else p for p in parts]
    sched = schedule(net,altered,"target")
    matrix += old["hidden_ms"] - sched["hidden_ms"]
    extra = unfuse = 0.
    with patch.object(att,"sparse_tiles",stress.no_reuse):
        for p in parts:
            if p["section"]=="attention" and p["name"].endswith("QSA"):
                v = att.estimate(row,"QSA",p["calls"],p["family"]=="Draft",p["core_query"])
                extra += v["target_ms"] - p["target_ms"]
    for p in parts:
        if p["family"]=="GDN" and t.startswith("P"):
            tgt,slow = p["target_ms"],p["slow_ms"]
            if (m,h) == ("Q38","A5"):
                q = row["query"]
                tgt,slow = [z*p["calls"] for z in gdn_pair(m,h,t,row["tp"],q,row["history"]+q)]
            extra += tgt-p["target_ms"]
            unfuse += slow-tgt
        if p["section"]=="aux":
            unfuse += p["standalone_ms"]-p["target_ms"]
    attention = matrix + extra*tail
    # Only replace exposed backbone EP. Do not charge AG/RS and A2A twice.
    if net["agrs_ms"] is not None:
        network = (net["agrs_ms"] + agrs_extra_ms(row,i)*tail
                   - (net["ep_ms"] - sched["hidden_ms"]))
    else:
        overlap = min(net["ep_ms"]*net["observed_ep_overlap"],
                      sched["part_GMM1"]+sched["part_GMM2"]+sched["part_Shared"])
        network = sched["hidden_ms"] - overlap
    if net["pp_bytes"]:
        bw = comm._link(h, k[4]*k[6])[1]
        network += (roof.config(m)["hc_count"]-1)*net["pp_bytes"]/bw
    fused = attention + network
    unfused = fused + unfuse*tail
    values = dict(old=base,hc=hc,matrix=matrix,attention=attention,fused=fused,unfused=unfused)
    if (m,h)==("Q38","A3"):
        alt = matrix_delta(k,row,i,parts,True)
        # With EP bounded by observed coverage, the measured bound must
        # remain below both independent compute budgets.
        assert overlap <= old["part_GMM1"]+old["part_GMM2"]+old["part_Shared"]+1.e-7
        values["alternate"] = unfused + (sum(alt.values())-sum(delta.values()))*tail
    if "alternate" in values:
        values["alternate_fused"] = values["alternate"] - unfuse*tail
    assert min(values.values())>0 and unfused>=fused-1.e-6
    return values


def table(k,rate):
    bins=defaultdict(list)
    if rate is None:
        for row in ds.p_groups(k)[0]:
            for i in range(k[4]):
                for tag,value in stage(k,row,i).items():
                    bins[tag].append(value)
    else:
        for b in range(1,ds.memory(k)["memory_dp"]+1):
            step=defaultdict(float)
            for row,w in gpu.shapes(k,b):
                for tag,value in stage(k,dict(row,acceptance=rate),0).items():
                    step[tag] += w*value
            for tag,value in step.items():
                bins[tag].append(value)
    return bins


def point(k, tag, mode, rate, p):
    c=k[:3]
    obs=SUMMARY[c]
    d=rate is not None
    ok=p and p["tps"] is not None and p["ms"]<ds.GATES[c[2]]
    out=dict(**ds.fields(k),layout=gpu.layout(k),original=k==engine.anchor(c),
             scenario=tag,mode=mode,rate=rate,gate_ms=ds.GATES[c[2]],passed=bool(ok))
    if d:
        pool=ds.memory(k)
        out.update(capacity=pool["group_cap"],default_cap=pool["default_dp"]*k[5],
                   memory_margin_at_cap_gib=pool["margin_at_cap_gib"])
    else:
        group,hit=ds.p_groups(k)
        out.update(margin_gib=min(r["left_gib"] for r in group),prefix_tokens=hit)
    if not ok:
        return out
    out.update(tps=p["tps"],mean_ms=p["ms"],vs_obs_pct=100*(p["tps"]/float(obs["observed"])-1))
    if d:
        out.update(clients=p["pressure"],avg_decode=p["active"],full_tps=p.get("full"),
                   peak=p.get("peak"),window_ms=p.get("window_ms"),ttft_ms=p.get("ttft_ms"))
    else:
        o=ds.p_sources()[c]
        out.update(clients=int(obs["old_clients"]),rr=p["pressure"],
                   done_qps=p["tps"]*ds.CARDS[c[0]]/o["tokens_per_req"],
                   computed_tps=p["tps"]*(ds.model.LENGTH[c[2]]-hit)/o["tokens_per_req"])
    return out


def search(c, data):
    tables={}
    d=c[2].startswith("D")
    ref=SUMMARY[c]
    rows=[]
    for mode in (("actual","fixed75") if d else ("both",)):
        rate=(float(ref["actual_rate"]) if mode=="actual" else .75) if d else None
        for k in sorted(k for k in ds.graphs() if k[:3]==c):
            memo={}
            tables[mode,k]=table(k,rate)
            for tag,times in tables[mode,k].items():
                if tuple(times) not in memo:
                    if not d and min(x["left_gib"] for x in ds.p_groups(k)[0])<0:
                        p=None
                    else:
                        p=bridge.d_eval(k,times,rate) if d else bridge.p_eval(k,times)
                    memo[tuple(times)]=p
                rows.append(point(k,tag,mode,rate,memo[tuple(times)]))
    rows.extend(paired.paired(c,tables,point,data))
    return rows


def winners(rows):
    sets=defaultdict(list)
    for r in rows:
        sets[r["mode"],r["scenario"]].append(r)
    best={}
    for key,group in sets.items():
        pts=[x for x in group if x["passed"]]
        if pts:
            best[key]=max(pts,key=lambda x:x["tps"])
    return best


def summarize(c,rows):
    best=winners(rows)
    ref=SUMMARY[c]
    for mode in (("actual","fixed75") if c[2].startswith("D") else ("both",)):
        old=best[mode,"old"]
        bridge.close(old["tps"],ref["at_measured_rate" if mode=="actual" else "target"])
        assert old["layout"]==ref["actual_rate_layout" if mode=="actual" else "layout"]
        hist=float(ref["observed"])
        out=dict(model=c[0],hw=c[1],case=c[2],mode=mode,rate=old["rate"],
                 measured=hist,measured_ms=float(ref["observed_ms"]),measured_pass=ref["observed_pass"]=="True")
        for tag in (*PATH,"alternate","tune","limit","alt_limit","ttft_stress","offset"):
            if (mode,tag) not in best:
                continue
            p=best[mode,tag]
            out[tag]=p["tps"]
            out[tag+"_pct"]=p["vs_obs_pct"]
            if tag in ("fused","unfused","limit","tune"):
                out.update({tag+"_"+j:p.get(j) for j in
                            ("layout","clients","mean_ms","rr","done_qps","computed_tps","full_tps",
                             "avg_decode","capacity","peak","window_ms","ttft_ms","margin_gib","memory_margin_at_cap_gib")})
                out[tag+"_orig"]=next((x["tps"] for x in rows if x["mode"]==mode and
                                      x["original"] and x["scenario"]==tag and x["passed"]),None)
        yield out


def run(out):
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    upstream=bridge.check_io()
    bridge.targets()
    out.mkdir(parents=True, exist_ok=False)
    data=dict(summary=[],candidates=[],matrix_samples=anchors(),calibration=[],
              fixed_load=[],other_loads=[],decode_curve=[],cross_run=[])
    for c in CASES:
        rows=search(c,data)
        data["candidates"].extend(rows)
        for r in summarize(c,rows):
            data["summary"].append(r)
            print(*c,r["mode"],*(round(r.get(key) or 0) for key in
                   ("measured","old","unfused","tune","limit_orig","limit","alt_limit","ttft_stress")),flush=True)
    assert upstream==bridge.check_io()
    for name,rows in data.items():
        ds.write(out,name,rows)
    code={str(p.relative_to(HERE.parent)):hashlib.sha256(p.read_bytes()).hexdigest()
          for p in [PREV/"bridge.py",PREV/"stress.py",HERE/"run412.py",HERE/"paired.py"]}
    meta=dict(inputs=upstream,code=code,counts={k:len(v) for k,v in data.items()},
              files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob("*.csv"))})
    (out/"manifest.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,required=True,help="new output directory")
    run(cli.parse_args().out)
