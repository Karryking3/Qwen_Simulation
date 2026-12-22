"""Map the new critical path to the original pure-P and stable-D benchmarks."""
import math
from functools import lru_cache
from statistics import fmean
from common49 import engine,dataset as ds,service48
from device49 import prefill,decode,step,layout


def p_point(k,scenario):
    case=k[:3]
    m,h,t=case
    ref=engine.anchor(case)
    base=engine.p_curve(ref)[0]['base']
    o=ds.p_sources()[case]
    # Retain measured service time not explained by the original graph.
    # No device time scaling: the new device estimate remains a lower
    # bound for the time consumed under service.
    fixed=max(0.,o['pergroup']-base['period']/ref[5])
    extra=max(0.,o['lag']-base['pipe'])
    p=prefill(k)[0][scenario]
    dp=k[5]
    period=p['period']+fixed*dp
    lag=max(period,p['pipe']+extra)
    nominal=o['tokens_per_req']
    scale=1000*nominal/ds.CARDS[m]
    gate=ds.GATES[t]
    rate=1000/max(period/dp,lag/o['clients'])
    steady=scale*rate/1000
    n=o['n']
    smooth=scale*n/(lag+(n-1)*1000/rate)
    finite,rr,ttft=service48.offered_limit(o,dp,period,lag,gate,scale)
    valid=finite is not None and ttft<gate and p['margin']>=0
    actual=ds.model.LENGTH[t]-p['hit']
    return dict(**ds.fields(k),chunk=k[7],scenario=scenario,layout=layout(k),passed=valid,reference=k==ref,
                n=n,clients=o['clients'],gate=gate,smooth_rr=rate,smooth_ttft=lag,smooth=smooth,
                steady=steady,rr=rr,mean_ttft=ttft,finite=finite,group_done_qps=finite*ds.CARDS[m]/nominal if finite else None,
                device=scale*dp/p['period'],margin_gib=p['margin'],stage=p['bottleneck'],
                pipe_ms=p['pipe'],cycle_dp_ms=p['period'],service_fixed_group_ms=fixed,
                fixed_lag_ms=extra,period_ms=period,hit=p['hit'],nominal=nominal,new=actual,
                new_tps=finite*actual/nominal if finite else None)


@lru_cache(None)
def normalized(case):
    # Re-anchor the virtual work unit to a real emitted token. Dividing the
    # old grid costs by this same factor leaves every original time unchanged.
    records=service48.template(case)
    factor=1023/fmean(item[2] for item in records)
    return [(s,f,w*factor) for s,f,w in records],factor


def trace(k,scenario,rate,limit,stress):
    items,f=normalized(k[:3])
    y=1+ds.MTPS[k[1]]*rate
    cost=[None]+[decode(k)[math.ceil(i/k[5])-1][scenario]/y for i in range(1,limit+1)]
    original=ds.d_sources()[k[:3]]['clients']
    for c in range(2,limit+1):
        mult=max(1.,c/original) if stress else 1.
        tasks=ds.replay.resize(items,c,ttft_mult=mult)
        times=ds.replay.simulate(tasks,c,cost)
        v=ds.replay.score(times,c)
        assert v['peak_decode']<=limit
        yield dict(clients=c,active=v['avg_decode_in_stable'],peak=v['peak_decode'],
                   stable=v['stable_tps'],tpot=v['stable_tpot_ms'],full=v['total_tps'],
                   full_tpot=v['total_tpot_ms'],late=v['late'],selected=v['selected'],
                   window_ms=v['stable_s']*1000,ttft_ms=fmean(x[1] for x in tasks),weight_conversion=f)


def aggregate(k,scenario,rate,limit,stress):
    # No per-request timestamps are available for the four-card service.
    # Re-solve residency at each integer client count, never extrapolate
    # the device curve beyond the pool, even during root finding.
    v=ds.d_sources()[k[:3]]['data']
    y=1+ds.MTPS[k[1]]*rate
    f=v['ttft_ms']
    occupancy=v['mean_inflight']/v['clients']
    original=f+1023*v['tpot_ms']
    tp_cap=step(k,limit/k[5],scenario)/y
    # Stress only the nominal search interval; don't manufacture additional
    # throughput by increasing the first-token wait / reducing residency.
    last=int(limit*(1+f/(1023*tp_cap))/occupancy+1e-8)
    for c in range(k[5],last+1):
        wait=f*max(1.,c/v['clients']) if stress else f
        mean=c*occupancy
        lo,hi=0.,min(limit,mean)
        for _ in range(38):
            b=(lo+hi)/2
            t=step(k,b/k[5],scenario)/y
            val=mean*1023*t/(wait+1023*t)
            if val>b:
                lo=b
            else:
                hi=b
        b=(lo+hi)/2
        t=step(k,b/k[5],scenario)/y
        duration=wait+1023*t
        assert abs(b-mean*1023*t/duration)<1e-5 and b<=limit,(k,c,b,limit)
        window=v['window_ms']*duration/original
        yield dict(clients=c,active=b,peak=None,stable=3*c*1024*1000/window/ds.CARDS[k[0]],
                   tpot=t,full=None,full_tpot=None,selected=3*c,window_ms=window,ttft_ms=wait)


def curves(k,scenario,rate=ds.TARGET,stress=False):
    pool=ds.memory(k)
    fn=trace if k[0]=='Q4' else aggregate
    pre=dict(**ds.fields(k),scenario=scenario,rate=rate,stress=stress,layout=layout(k),
             cap=pool['group_cap'],default_cap=pool['default_dp']*k[5],reference=ds.reference(k))
    return [dict(**pre,**x) for x in fn(k,scenario,rate,pool['group_cap'],stress)]


def device_curve(k,scenario,rate=ds.TARGET):
    pool=ds.memory(k)
    y=1+ds.MTPS[k[1]]*rate
    result=[]
    for x in decode(k):
        b=x['b']
        tp=x[scenario]/y
        result.append(dict(**ds.fields(k),layout=layout(k),scenario=scenario,rate=rate,step=x[scenario],
            b=b,active=b*k[5],tpot=tp,device=b*k[5]*1000/ds.CARDS[k[0]]/tp,
            margin_gib=ds.linear(pool['xs'],pool['margin'],b),cap=pool['group_cap']))
    return result


def best(curve,gate,field='stable',policy='open'):
    # A value of exactly 20.0 is not a pass.
    def passed(r):
        if r['tpot']>=gate-1.e-8:
            return False
        if policy=='default':
            return (r.get('peak') or r['active'])<=r['default_cap']
        if policy=='joint':
            return r['full_tpot'] is not None and r['full_tpot']<gate-1.e-8
        if policy=='all_resident':
            return r['clients']<=r['cap']
        return True
    ok=[v for v in curve if passed(v)]
    if not ok:
        return None
    high=max(ok,key=lambda p:p[field])
    ix='clients' if field=='stable' else 'b'
    last=ok[-1][ix]
    nxt=next((p for p in curve if p[ix]==last+1),None)
    return dict(**high,policy=policy,gate=gate,last_pass=last,
        next_tpot=nxt['tpot'] if nxt else None,edge='capacity' if not nxt else
        'TPOT' if nxt['tpot']>=gate-1.e-8 else policy)
