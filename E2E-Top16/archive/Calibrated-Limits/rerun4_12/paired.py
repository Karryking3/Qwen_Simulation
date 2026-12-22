"""Paired services. Fit once on the original route, then freeze that mapping."""
from statistics import fmean
from unittest.mock import patch

from bridge import ds, engine, svc, service48, SUMMARY, close


def prefill(k, times, baseline, fixed=False):
    c=k[:3]
    ref=engine.anchor(c)
    v=ds.p_sources()[c]
    def pipeline(key, costs):
        pp=key[4]
        busy,finish=[0.]*pp,[0.]*pp
        for j,cost in enumerate(costs):
            i=j%pp
            busy[i]+=cost
            finish[i]=max(finish[i],finish[i-1] if i else 0.)+cost
        return max(busy)/key[5], finish[-1]
    base,lag0=pipeline(ref,baseline)
    period,pipe=pipeline(k,times)
    period=service48._map_time(v["pergroup"],base,period)*k[5]
    lag=max(period,service48._map_time(v["lag"],lag0,pipe))
    if fixed:
        assert k==ref
        r=ds.p38.replay(v,lag,period)
        return dict(tps=r["replay_tps"]*4/ds.CARDS[c[0]],ms=r["replay_mean_ms"],
                    pressure=v["rr"],raw_group=base,fitted_group=v["pergroup"],
                    raw_pipe=lag0,fitted_pipe=v["lag"])
    tps,rr,ms=service48.offered_limit(v,k[5],period,lag,ds.GATES[c[2]],
                                      1000*v["tokens_per_req"]/ds.CARDS[c[0]])
    return dict(tps=tps,pressure=rr,ms=ms)


def interpolate(grid,b):
    assert 0 <= b <= len(grid)+1e-6
    if b<=1:
        return grid[0]
    if b>=len(grid):
        return grid[-1]
    n=int(b)
    return grid[n-1]+(grid[n]-grid[n-1])*(b-n)


def fit_decode(c,baseline):
    # Q4 recalculates virtual work from original request intervals under
    # the revised unfused grid. A common scale cancels in the paired replay.
    ref=engine.anchor(c)
    v=ds.d_sources()[c]
    y=1+ds.MTPS[c[1]]*v["rate"]
    raw_step=interpolate(baseline,v["active"]/ref[5])
    if c[0]=="Q4":
        cost=[None]+[x/y for x in baseline for _ in range(ref[5])]
        items=ds.replay.recover(v["data"]["trace"],v["clients"],cost)
        factor=fmean(x[2] for x in items)/1023
        tasks=[(s,f,w/factor) for s,f,w in items]
    else:
        # One aggregate observation. Preserve its occupancy fraction and
        # stable-window definition. Apply one conversion to ALL layouts.
        tasks=None
        factor=v["tpot"]*y/raw_step
    return dict(factor=factor,raw_step=raw_step,tasks=tasks)


def curve(k,times,rate,fit,stress=False):
    scale=fit["factor"]
    cap=ds.memory(k)["group_cap"]
    assert len(times)*k[5]==cap
    if k[0]=="Q4":
        steps=[{"paired":scale*x} for x in times]
        with patch.object(svc,"decode",lambda key:steps), \
             patch.object(svc,"normalized",lambda c:(fit["tasks"],1.)):
            return list(svc.trace(k,"paired",rate,cap,stress))
    def cost(key,b,scenario):
        return scale*interpolate(times,b)
    with patch.object(svc,"step",cost):
        return list(svc.aggregate(k,"paired",rate,cap,stress))


def pick(rows, fixed=None):
    if fixed is None:
        r=max((v for v in rows if v["tpot"]<20-1e-8),key=lambda x:x["stable"],default=None)
    else:
        r=next((v for v in rows if v["clients"]==fixed),None)
    if not r:
        return None
    return dict(tps=r["stable"],pressure=r["clients"],ms=r["tpot"],
                active=r["active"],full=r["full"],window_ms=r["window_ms"],
                peak=r["peak"],selected=r["selected"],ttft_ms=r["ttft_ms"])


def paired(c,tables,point,output):
    ref=engine.anchor(c)
    d=c[2].startswith("D")
    observed=SUMMARY[c]
    clients=int(observed["old_clients"])
    results=[]
    for alt in ([False,True] if c[:2]==("Q38","A3") else [False]):
        name="alt_" if alt else ""
        base="alternate" if alt else "unfused"
        target="alternate_fused" if alt else "fused"
        first="actual" if d else "both"
        raw=tables[first,ref][base]
        fit=fit_decode(c,raw) if d else None
        if d:
            origin=curve(ref,raw,ds.d_sources()[c]["rate"],fit)
            old=pick(origin,clients)
            old.update(factor=fit["factor"],raw_step_ms=fit["raw_step"])
            if c[:2]==("Q38","A5"):
                # The second run has no MTP rate. Only compare under the
                # original rate assumption and report the mismatch.
                tags={"D1":"D16","D2":"D128"}
                src,=[r for r in ds.read(ds.ROOT/"rerun4_7/source/a5_comparison.csv")
                      if r["case"]==tags[c[2]]]
                test=pick(origin,int(src["clients"]))
                obs=float(src["stable_group"])/int(src["cards"])
                output["cross_run"].append(dict(model=c[0],hw=c[1],case=c[2],assumed_rate=ds.d_sources()[c]["rate"],
                    actual_ms=float(src["tpot_ms"]),observed_tps=obs,err_pct=100*(test["tps"]/obs-1),**test))
            if c==("Q4","A3","D1"):
                for r in ds.read(ds.ROOT/"rerun4_9/results/other_runs.csv"):
                    if (r["model"],r["hw"],r["case"],r["scope"])==(*c,"other clients"):
                        p=pick(origin,int(r["clients"]))
                        obs=float(r["obs"])
                        output["other_loads"].append(dict(clients=p["pressure"],actual_ms=obs,
                            predicted_ms=p["ms"],error_pct=100*(p["ms"]/obs-1),
                            verdict_matches=(p["ms"]<20)==(obs<20)))
        else:
            old=prefill(ref,raw,raw,True)
        close(old["tps"],observed["observed"],1e-4)
        close(old["ms"],observed["observed_ms"],1e-5)
        output["calibration"].append(dict(model=c[0],hw=c[1],case=c[2],alternative=alt,
            measured=float(observed["observed"]),measured_ms=float(observed["observed_ms"]),**old))
        for (mode,k),values in tables.items():
            rate=None if not d else ds.d_sources()[c]["rate"] if mode=="actual" else .75
            for tag in ([target] if alt else [base,target]):
                label=name+("limit" if tag==target else "tune")
                if d:
                    points=curve(k,values[tag],rate,fit)
                    best=pick(points)
                    if tag==target and not alt:
                        for p in points:
                            output["decode_curve"].append(dict(**ds.fields(k),mode=mode,
                                capacity=ds.memory(k)["group_cap"],**p))
                        if k==ref:
                            same=pick(points,clients)
                            output["fixed_load"].append(dict(model=c[0],hw=c[1],case=c[2],mode=mode,
                                rate=rate,requested_clients=clients,feasible=bool(same and same["ms"]<20-1e-8),
                                **(same or {})))
                        if c[0]=="Q38":
                            # Same original point, but transfer absolute step
                            # differences instead of relative step changes.
                            shift=(fit["factor"]-1)*fit["raw_step"]
                            alt_grid=[x+shift for x in values[tag]]
                            assert min(alt_grid)>0
                            offset=pick(curve(k,alt_grid,rate,dict(fit,factor=1.)))
                            results.append(point(k,"offset",mode,rate,offset))
                        test=pick(curve(k,values[tag],rate,fit,True))
                        results.append(point(k,"ttft_stress",mode,rate,test))
                else:
                    best=prefill(k,values[tag],raw) if min(r["left_gib"] for r in ds.p_groups(k)[0])>=0 else None
                    if k==ref and tag==target and not alt:
                        same=prefill(ref,values[tag],raw,True)
                        output["fixed_load"].append(dict(model=c[0],hw=c[1],case=c[2],mode=mode,
                            requested_clients=clients,feasible=same["ms"]<ds.GATES[c[2]],**same))
                results.append(point(k,label,mode,rate,best))
    return results
