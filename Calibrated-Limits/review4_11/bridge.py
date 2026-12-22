"""Attribution of the two published 4.10 endpoints. All runs use local inputs."""
import csv
import hashlib
import json
import math
import sys
from functools import lru_cache
from pathlib import Path
from collections import defaultdict

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "rerun4_9"
RES = BASE / "results"
COMP = HERE.parent / "comparison4_10"
sys.path.insert(0, str(BASE))
from common49 import dataset as ds, engine, service48, CASES
import service49 as svc
import device49 as gpu
import kernels

GROUPS = (*ds.GROUPS, "rest")


def check_io():
    manifest = json.loads((RES/"manifest.json").read_text())
    for part, path in [("outputs", RES), ("inputs", BASE.parents[1])]:
        for rel, digest in manifest[part].items():
            assert hashlib.sha256((path/rel).read_bytes()).hexdigest() == digest, rel
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [RES/"manifest.json", *sorted(COMP.glob("*4_10.csv"))]}


def key(r):
    return r["model"], r["hw"], r["case"]


SUMMARY = {key(r): r for r in ds.read(RES/"summary.csv")}
assert set(SUMMARY) == set(CASES)


def targets():
    for actual, name in [(True,"actual_mtp"), (False,"fixed_75")]:
        rows = ds.read(COMP/(name+"_4_10.csv"))
        assert len(rows) == 20
        seen = set()
        for v in rows:
            c, = [x for x in CASES if ds.MODELS[x[0]] == v["模型"] and
                  x[1] == v["平台"][:2] and ds.TAGS[x[2]].replace("单前缀","").replace(" ","").replace("PrefixCache90","PC90") == v["场景"].replace(" ","")]
            seen.add(c)
            r = SUMMARY[c]
            field = "at_measured_rate" if actual and c[2][0]=='D' else "target"
            close(v["实测TPS每卡"], r["observed"])
            close(v["仿真TPS每卡"], r[field])
            if c[2][0]=='D':
                close(float(v["仿真MTP采信率(%)"])/100, r["actual_rate"] if actual else .75)
        assert seen == set(CASES)


def close(x, y, tol=2.e-5):
    assert abs(float(x)-float(y)) < tol, (x,y)


def p_eval(k, times, gate=None):
    """Same max-plus pipeline and finite-client RR boundary as service49."""
    case = k[:3]
    obs = ds.p_sources()[case]
    ref = engine.anchor(case)
    base = engine.p_curve(ref)[0]["base"]
    dp, pp = k[5], k[4]
    busy, finish = [0.]*pp, [0.]*pp
    assert len(times) == len(ds.p_groups(k)[0])*pp
    for n, x in enumerate(times):
        i = n % pp
        busy[i] += x
        finish[i] = max(finish[i], finish[i-1] if i else 0.) + x
    period = max(busy) + max(0., obs["pergroup"]-base["period"]/ref[5])*dp
    lag = max(period, finish[-1]+max(0.,obs["lag"]-base["pipe"]))
    if gate is None:
        gate = ds.GATES[case[2]]
    value, rr, ms = service48.offered_limit(obs, dp, period, lag, gate,
                                           1000*obs["tokens_per_req"]/ds.CARDS[k[0]])
    return dict(tps=value, pressure=rr, ms=ms, stage=busy.index(max(busy)),
                period=max(busy), pipe=finish[-1], active=None)


@lru_cache(None)
def clients_q4(case,c):
    return ds.replay.resize(svc.normalized(case)[0],c)


def d_eval(k, times, rate, fixed=None, gate=20.):
    """Re-evaluate service49 at a fixed client count or search its full grid."""
    case = k[:3]
    dp = k[5]
    cap = ds.memory(k)["group_cap"]
    assert len(times)*dp == cap
    y = 1+ds.MTPS[k[1]]*rate
    rows = []
    if k[0]=="Q4":
        costs = [None]+[t/y for t in times for _ in range(dp)]
        if fixed:
            assert fixed <= cap
        for c in [fixed] if fixed else range(2,cap+1):
            runs = ds.replay.simulate(clients_q4(case,c),c,costs)
            x = ds.replay.score(runs,c)
            assert x["peak_decode"]<=cap
            rows.append(dict(tps=x["stable_tps"],pressure=c,ms=x["stable_tpot_ms"],
                             active=x["avg_decode_in_stable"],full=x["total_tps"]))
    else:
        v = ds.d_sources()[case]["data"]
        f = v["ttft_ms"]
        occ = v["mean_inflight"]/v["clients"]
        original = f+1023*v["tpot_ms"]
        last = int(cap*(1+f*y/(1023*times[-1]))/occ+1e-8)
        def interp(a):
            b=a/dp
            if b<=1:
                return times[0]/y
            if b>=len(times):
                return times[-1]/y
            i=int(b)
            return (times[i-1]+(b-i)*(times[i]-times[i-1]))/y
        for c in [fixed] if fixed else range(dp,last+1):
            mean = c*occ
            lo,hi = 0.,min(cap,mean)
            for _ in range(38):
                b=(lo+hi)/2
                tokens = 1023*interp(b)
                if mean*tokens/(f+tokens)>b:
                    lo=b
                else:
                    hi=b
            b=(lo+hi)/2
            t=interp(b)
            duration=f+1023*t
            assert abs(b-mean*1023*t/duration)<1.e-5 and b<=cap,(case,c,b,cap)
            window=v["window_ms"]*duration/original
            rows.append(dict(tps=3*c*1024*1000/window/ds.CARDS[k[0]],
                             pressure=c,ms=t,active=b))
    if fixed:
        return rows[0]  # Diagnostic can miss TPOT, never select it as the limit.
    return max((p for p in rows if p["ms"]<gate-1e-8), key=lambda z:z["tps"], default=None)


def calibrated(k):
    if k[2][0]=='P':
        return [[r[g+"_ms"] for g in GROUPS] for r in engine.p_curve(k)[1]]
    grid, _, raw = engine.d_curve(k)
    by_b = defaultdict(lambda: [0.]*len(GROUPS))
    for r in raw:
        for i,g in enumerate(GROUPS):
            by_b[r['b']][i] += r[g+'_ms']*r['weight']
    grid_values = list(zip(*(by_b[x] for x in grid)))
    return [[ds.linear(grid,vs,b) for vs in grid_values]
            for b in range(1,ds.memory(k)["memory_dp"]+1)]


def optimized(k):
    """Only GDN changes at an identical decode batch with measured acceptance."""
    d = k[2][0]=='D'
    values=[]
    for r in gpu.decode(k) if d else gpu.prefill(k)[1]:
        fields=[r.get("part_"+g,0.) for g in ds.GROUPS]
        diff=(r['measured_cost']-r['target'])/(1+r['tail_ratio']) if d else 0.
        fields[ds.GROUPS.index("GDN")]+=diff
        total=r['measured_cost'] if d else r['target']
        values.append(fields+[total-sum(fields)])
    return values


def bridge(c, masks, stages):
    k=engine.anchor(c)
    d=c[2][0]=="D"
    r=SUMMARY[c]
    orig=float(r['observed'])
    rate=float(r['actual_rate']) if d else None
    old, new=calibrated(k), optimized(k)
    assert len(old)==len(new)
    scope=("fit" if engine.use_fit(c) else "exclusive" if kernels.shares(*c) else "native")
    for j,(a,b) in enumerate(zip(old,new)):
        data=dict(**ds.fields(k),source=scope,stage=0 if d else j%k[4],
                  batch_or_chunk=j+1 if d else j//k[4]+1,base_ms=sum(a),new_ms=sum(b))
        for i,g in enumerate(GROUPS):
            data["base_"+g],data["new_"+g],data["save_"+g]=a[i],b[i],a[i]-b[i]
        stages.append(data)
    n=len(GROUPS)
    scores=[]
    fixed=int(r['old_clients'])
    # Keep the same clients for all 64 partial graphs. A mixture can be
    # slower than either endpoint, so check the residency of the worst
    # possible last batch and reduce clients only if it would overflow.
    if d and k[0]=='Q38':
        v=ds.d_sources()[c]['data']
        occ=v['mean_inflight']/v['clients']
        tp=max(sum((new[-1] if bits>>i&1 else old[-1])[i] for i in range(n))
               for bits in range(1<<n))/(1+ds.MTPS[k[1]]*rate)
        fixed=min(fixed,int(ds.memory(k)['group_cap']*(1+v['ttft_ms']/(1023*tp))/occ+1e-8))
    for bits in range(1<<n):
        times=[sum((b if bits>>i&1 else a)[i] for i in range(n))
               for a,b in zip(old,new)]
        pt=d_eval(k,times,rate,fixed) if d else p_eval(k,times)
        assert pt and pt['tps'] and pt['tps']>0,(k,bits,pt)
        masks.append(dict(**ds.fields(k),mask=bits,passed=pt["ms"]<ds.GATES[c[2]],
                     changed="+".join(g for i,g in enumerate(GROUPS) if bits>>i&1) or "base",**pt))
        scores.append(pt['tps'])
    phi={}
    for i,g in enumerate(GROUPS):
        phi[g]=sum((scores[m+(1<<i)]-scores[m])/(n*math.comb(n-1,bin(m).count("1")))
                   for m in range(1<<n) if not (m>>i&1))
    close(sum(phi.values()),scores[-1]-scores[0])
    if d:
        pt2=d_eval(k,[sum(a) for a in new],rate)
        assert pt2 and pt2['ms']<20
        best=pt2['tps']
        entry,=[v for v in limits if key(v)==c and v['layout']==gpu.layout(k)
                and v['condition']=='actual_rate' and v['policy']=='open' and v['gate']=='20']
        close(best,entry['stable'])
    else:
        best=scores[-1]
        close(best,r['same_layout'])
    aligned=float(r['at_measured_rate'] if d else r['target'])
    final=float(r["target"])
    origin=d_eval(k,[sum(a) for a in old],rate,int(r["old_clients"]))['tps'] if d else scores[0]
    parts=dict(rebase=origin-orig,**phi,concurrency=best-scores[-1]+scores[0]-origin,layout_gain=aligned-best,mtp=final-aligned)
    close(orig+sum(parts.values()),final)
    close(orig+sum(parts.values())-parts["mtp"],aligned)
    return dict(**ds.fields(k),source=scope,observed=orig,passed=r['observed_pass'],
                actual_rate=rate,reference=r['reference'],observed_clients=r['old_clients'],
                base_original_clients=origin,common_clients=fixed,baseline=scores[0],
                common_load_after=scores[-1],common_load_after_ms=pt["ms"],
                ref_opt=best,ref_clients=pt2['pressure'] if d else r['old_clients'],
                actual_layout=r['actual_rate_layout'] if d else r['layout'],
                actual_clients=r['actual_rate_clients'] if d else r['old_clients'],actual=aligned,
                fixed_layout=r['layout'],fixed_clients=r['clients'] if d else r['old_clients'],fixed75=final,
                **parts,**{name+'_pp':value*100/orig for name,value in parts.items()},
                core_pp=sum(phi[g] for g in ds.GROUPS)*100/orig,
                actual_pp=(aligned/orig-1)*100,fixed_pp=(final/orig-1)*100)


limits=ds.read(RES/'stable_limits.csv')


def run():
    targets()
    masks, stages=[],[]
    rows=[bridge(c,masks,stages) for c in CASES]
    assert len(masks)==1280
    return dict(bridge=rows,coalitions=masks,matched_costs=stages)


if __name__=="__main__":
    print(check_io())
    for x in run()['bridge']:
        print(*key(x),x['source'],*(round(x[n+'_pp'],1) for n in
              ('rebase',*GROUPS,'concurrency','layout_gain','mtp')),round(x['actual_pp'],1))
