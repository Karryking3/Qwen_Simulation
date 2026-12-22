"""Replay benchmark statistics separately from saturated device throughput."""
import math
from functools import lru_cache
from dataset import (p_sources,d_sources,MTPS,CARDS,MODES,TARGET,GATES,fields,
                     linear,memory,p_groups,reference,q4,q38,replay,p38,model)
from engine import anchor,cost,norm,p_curve


def _map_time(observed,ref,cand):
    # Transfer only graph time. Preserve positive unmodeled overhead. Where
    # the fit overshoots, scale changes by the small observed/modelled ratio.
    return max(0.,observed-ref)+min(1.,observed/ref)*cand


def offered_limit(obs,dp,period,lag,gate,scale):
    """Minimize arrival spacing subject to strict mean TTFT in the original N.

    Before clients block, TTFT rises linearly each round of DP. Fall back to
    FIFO replay with client-slot backpressure if that assumption fails.
    """
    n,c=obs['n'],obs['clients']
    if lag>=gate:
        return None,None,None
    rounds,tail=divmod(n,dp)
    mean_rank=(dp*rounds*(rounds-1)/2+tail*rounds)/n
    delta=min(period,max(0.,gate-lag-1.e-5)/mean_rank)
    a=(period-delta)/dp
    if lag+delta*((n-1)//dp)<a*c:
        total=lag+((n-1)//dp)*period+((n-1)%dp)*a
        return n*scale/total,1000/a,lag+delta*mean_rank

    def replay_at(spacing):
        ends=[]
        ready=[0.]*dp
        latency=0.
        for i in range(n):
            sent=max(i*spacing,ends[i-c] if i>=c else 0.)
            start=max(sent,ready[i%dp])
            ready[i%dp]=start+period
            ends.append(start+lag)
            latency+=ends[-1]-sent
        return n*scale/ends[-1],latency/n

    rate,mean=replay_at(0.)
    if mean<gate-1.e-6:
        return rate,0.,mean
    low,high=0.,max(period/dp,lag/c)
    for _ in range(42):
        mid=(low+high)/2
        if replay_at(mid)[1]<gate-1.e-5:
            high=mid
        else:
            low=mid
    rate,mean=replay_at(high)
    return rate,1000/high,mean


def prefill(k,mode):
    case=k[:3]
    m,h,t=case
    obs=p_sources()[case]
    dp=k[5]
    ref=p_curve(anchor(case))[0]['base']
    x=p_curve(k)[0][mode]
    nominal=obs['tokens_per_req']
    hit=p_groups(k)[1]
    new=model.LENGTH[t]-hit
    scale=nominal*1000/CARDS[m]
    base_ms=ref['period']/anchor(case)[5]
    dev=x['period']/dp
    period=_map_time(obs['pergroup'],base_ms,dev)*dp
    lag=max(period,_map_time(obs['lag'],ref['pipe'],x['pipe']))
    if mode=='theory':
        lag,period=x['pipe'],x['period']
    # Constant-rate arrivals at the service period avoid growing queues.
    # Report throughput over exactly N requests as well as infinite streams.
    group_ms=max(period/dp,lag/obs['clients'])
    duration=lag+(obs['n']-1)*group_ms
    continuous=scale/group_ms
    smooth=scale*obs['n']/duration
    finite,rr,mean=offered_limit(obs,dp,period,lag,GATES[t],scale)
    if finite is not None:
        assert finite>=smooth-1e-6 and mean<GATES[t]
    return dict(**fields(k),reference=reference(k),chunk=k[7],mode=mode,hit=hit,new=new,
        input_per_request=nominal,group_ms=group_ms,lag_ms=lag,gate_ms=GATES[t],
        passed=lag<GATES[t] and x['margin']>=0,rr=rr,mean=mean,smooth_rr=1000/group_ms,smooth=smooth,n=obs['n'],
        continuous=continuous,finite=finite,device=scale/dev,device_pass=x['pipe']<GATES[t] and x['margin']>=0,
        finite_new=finite*new/nominal if finite else None,continuous_new=continuous*new/nominal,
        device_new=1000*new/dev/CARDS[m],**x)


def check_prefill(case):
    obs=p_sources()[case]
    v=prefill(anchor(case),'base')
    ref=p38.replay(obs,v['lag_ms'],v['group_ms']*obs['dp'])
    tps=ref['replay_tps']*4/CARDS[case[0]]
    assert abs(tps-obs['observed_tps'])<.001
    assert abs(ref['replay_mean_ms']-obs['observed_mean_ms'])<1.e-4
    return dict(**fields(anchor(case)),observed=obs['observed_tps'],replayed=tps,
                observed_ms=obs['observed_mean_ms'],replayed_ms=ref['replay_mean_ms'],
                clients=obs['clients'],n=obs['n'],rr=obs['rr'],rate=None,method='N, mean and elapsed fit')


def device(k,mode,rate=TARGET):
    m,h,t=k[:3]
    a=memory(k)
    out=[]
    for b in range(1,a['memory_dp']+1):
        step=cost(k,b,mode)
        tp=step/(1+MTPS[h]*rate)
        out.append(dict(**fields(k),mode=mode,b=b,active=b*k[5],rate=rate,step_ms=step,tpot_ms=tp,
                  device=1000*b*k[5]/CARDS[m]/tp,graph_margin_gib=linear(a['xs'],a['margin'],b),
                  default_pass=b<=a['default_dp']))
    return out


@lru_cache(None)
def q4_grid(case):
    _,h,t=case
    tag='D16' if t=='D1' else 'D128'
    return q4.resource(h,tag)


def unit_costs(k,limit,mode,rate,grid=False):
    h=k[1]
    y=1+MTPS[h]*rate
    if grid:
        assert k==anchor(k[:3]) and mode=='base'
        return [None]+[v['step']*norm(k[:3])/y for v in q4_grid(k[:3])[1:limit+1]]
    return [None]+[cost(k,math.ceil(n/k[5]),mode)/y for n in range(1,limit+1)]


@lru_cache(None)
def template(case):
    v=d_sources()[case]
    raw=v['data']
    costs=unit_costs(anchor(case),v['clients'],'base',v['rate'],True)
    return replay.recover(raw['trace'],v['clients'],costs)


def q4_curve(k,mode,rate,grid=False,only=None):
    limit=memory(k)['group_cap'] if not grid else len(q4_grid(k[:3]))-1
    t=template(k[:3])
    costs=unit_costs(k,limit,mode,rate,grid)
    for c in [only] if only else range(2,limit+1):
        runs=replay.simulate(replay.resize(t,c),c,costs)
        row=replay.score(runs,c)
        assert row['peak_decode']<=limit
        yield dict(clients=c,active=row['avg_decode_in_stable'],peak=row['peak_decode'],cap=limit,
                stable=row['stable_tps'],total=row['total_tps'],tpot=row['stable_tpot_ms'],
                total_tpot=row['total_tpot_ms'],window=row['stable_s']*1000,selected=row['selected'],
                late=row['late'],active_per_dp=row['avg_decode_in_stable']/k[5])


class Aggregate(q38.Estimate):
    """No Q38 request timestamps available. Follow the 4.7 closed-loop model."""
    def __init__(self,k,mode,limit):
        v=d_sources()[k[:3]]['data']
        # Omit the 4.7 fill/drain extrapolation at distant timing/TP settings.
        super().__init__(dict(v,full_ms=None))
        self.key=k
        self.mode=mode
        self.limit=limit

    def tp(self,active,rate):
        return cost(self.key,active/self.key[5],self.mode)/(1+self.k*rate)

    def sweep(self,rate):
        # A much faster hypothetical chip may spend most of its cycle in
        # TTFT. The former arbitrary 4*limit break need not reach saturation.
        v=self.v
        ratio=v['mean_inflight']/v['clients']
        max_c=self.limit*(1+v['ttft_ms']/(1023*self.tp(self.limit,rate)))/ratio
        rows=[]
        for c in range(self.key[5],math.ceil(max_c)+3):
            x=self.point(c,rate)
            if x is None:
                return rows
            rows.append(x)
        raise ValueError((self.key,rate,max_c))


def d_service(k,mode,rate,grid=False,only=None):
    m,h,t=k[:3]
    if m=='Q4':
        return list(q4_curve(k,mode,rate,grid,only))
    cap=memory(k)['group_cap']
    svc=Aggregate(k,mode,cap)
    curve=[svc.point(only,rate)] if only else svc.sweep(rate)
    return [dict(clients=r['clients'],active=r['mean_decode_est'],active_per_dp=r['mean_decode_est']/k[5],
                 peak=None,cap=cap,stable=r['stable_tps'],total=None,tpot=r['tpot_ms'],
                 total_tpot=None,window=r['window_ms'],selected=r['clients']*3,late=None) for r in curve]


def ttft_stress(k,c):
    """At the same engineered point, let TTFT rise in proportion to clients."""
    case=k[:3]
    limit=memory(k)['group_cap']
    if k[0]=='Q4':
        costs=unit_costs(k,limit,'engineering',TARGET)
        items=replay.resize(template(case),c,ttft_mult=max(1.,c/d_sources()[case]['clients']))
        return replay.score(replay.simulate(items,c,costs),c)['stable_tps']
    scenario=Aggregate(k,'engineering',limit)
    if c>d_sources()[case]['clients']:
        scenario.variant='scale_ttft'
    return scenario.point(c,TARGET)['stable_tps']


def check_decode(case):
    v=d_sources()[case]
    k=anchor(case)
    r,=d_service(k,'base',v['rate'],True,v['clients'])
    assert abs(r['stable']-v['obs'])<.001 and abs(r['tpot']-v['tpot'])<.0001,(k,r)
    full=v['data']['stats']['total_tps'] if case[0]=='Q4' else v['data']['full_tps']
    if r['total']:
        assert abs(r['total']-full)<.001
    return dict(**fields(k),observed=v['obs'],replayed=r['stable'],observed_ms=v['tpot'],
                replayed_ms=r['tpot'],clients=v['clients'],n=v['clients']*4,rr=0,rate=v['rate'],
                active=v['active'],total=full,window_ms=r['window'],method='request replay' if case[0]=='Q4'
                else 'aggregate window fit',norm=norm(case))


def best_d(rows,gate,metric,limit=None):
    tp='tpot' if metric=='stable' else 'tpot_ms'
    ix='clients' if metric=='stable' else 'b'
    ok=[r for r in rows if r[tp]<gate-1.e-8 and (limit is None or r['active']<=limit)]
    if not ok:
        return None
    top=max(ok,key=lambda r:r[metric])
    last=ok[-1]
    nxt=next((v for v in rows if v[ix]==last[ix]+1),None)
    edge='TPOT' if nxt and nxt[tp]>=gate-1.e-8 else 'capacity'
    return dict(**top,gate=gate,last_pass=last[ix],next_tp=nxt[tp] if nxt else None,boundary=edge)
