"""Empirical Qwen3.8 four-card D calibration. No Qwen4 duration or fill factors."""
import csv
import json
import math
from bisect import bisect_left
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SRC=HERE/'source'
DRAFT={'A3':3,'A5':2}
DP={'A3':4,'A5':2}
TAG={'D16':'D1','D128':'D2'}
CARDS=4
OUT=1024
TARGET=.75


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def save(out,name,rows):
    with (out/(name+'.csv')).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in r.items()})


def refs():
    full={r['case']:r for r in read(SRC/'a3_full.csv')}
    rows=[]
    for r in read(ROOT/'service/service_benchmark.csv'):
        if r['model']!='Qwen3.8-Flash-Next' or not r['case'].startswith('D'):
            continue
        h,t=r['platform'],r['case']
        c,n,selected=map(int,(r['client_max_concurrency'],r['requests_whole_benchmark'],r['success']))
        assert (int(r['tp']),int(r['dp']),int(r['ep']),int(r['pp']))==(2,DP[h],DP[h]*2,1)
        assert int(r['active_stage_cards_inferred'])==CARDS and float(r['rr_reported'])==0
        assert int(r['failed'])==0 and r['window']=='stable' and int(r['output_len'])==OUT
        assert n==4*c and selected==3*c and selected*OUT==int(r['output_tokens_incl_first'])
        window=float(r['duration_s'])*1000
        tps=selected*OUT*1000/window/CARDS
        assert abs(tps-float(r['output_tps_card']))<.0002
        delay,ttft=map(float,(r['avg_tpot_ms'],r['avg_ttft_ms']))
        mean_c=float(r['mean_concurrency'])
        a=float(r['acceptance_pct_reported'])/100
        full_ms,full_tpot,full_tps,full_overlap=None,None,None,None
        if h=='A3':
            x=full[t]
            assert int(x['clients'])==c and int(x['requests'])==n and int(x['selected'])==selected
            assert int(x['tokens'])==n*OUT and int(x['selected_tokens'])==selected*OUT
            assert abs(float(x['right_ms'])-float(x['left_ms'])-window)<.002
            assert abs(float(x['stable_ms'])-window)<.002 and float(x['stable_tpot_ms'])==delay
            full_ms=float(x['full_ms'])
            full_tpot=float(x['full_tpot_ms'])
            full_tps=n*OUT*1000/full_ms/CARDS
            assert abs(full_tps*CARDS-float(x['full_group']))<.0002
            full_overlap=n*(OUT-1)*full_tpot/full_ms
        # Little's-law approximation over a closed-loop cycle. Stable cohorts
        # include post-window decoding, so this cannot recover server running.
        dec=delay*(OUT-1)
        b=mean_c*dec/(dec+ttft)
        rows.append(dict(hw=h,case=TAG[t],label=t,topology='TP2/PP1/DP%d/EP%d'%(DP[h],2*DP[h]),
            cards=CARDS,clients=c,mean_inflight=mean_c,requests=n,selected=selected,window_ms=window,
            observed_tps=tps,tpot_ms=delay,ttft_ms=ttft,reported_rate=a,draft_assumption=DRAFT[h],
            per_step=1+DRAFT[h]*a,active_est=b,full_ms=full_ms,full_tpot_ms=full_tpot,
            full_tps=full_tps,full_overlap=full_overlap,
            stable_over_total_pct=100*(tps/full_tps-1) if full_tps else None,
            strict_pass_reported=delay<20))
    assert len(rows)==4
    return rows


@lru_cache(None)
def grids():
    groups={}
    for r in read(ROOT/'rerun4_2/results/decode.csv'):
        if (r['model'],r['reference'],r['mode'],r['padding'])!=('Q38','True','native','observed'):
            continue
        h,t=r['hw'],r['case']
        assert (int(r['cards']),int(r['tp']),int(r['dp']),int(r['pp']))==(CARDS,2,DP[h],1)
        g=groups.setdefault((h,t),{})
        b=int(r['b'])
        assert b not in g and b==int(r['graph_b'])
        g[b]=[float(r['step_ms']),float(r['left_gib']),r['feasible']=='True',float(r['state_gib'])]
    return {k:(sorted(g),g) for k,g in groups.items()}


def interpolate(h,t,b,col=0):
    xs,g=grids()[h,t]
    if b<=1:
        return g[1][col]
    j=min(len(xs)-1,bisect_left(xs,b))
    x,y=xs[j-1],xs[j]
    # Only the alternative graph rounding scenario can exceed the saved
    # A5 grid. The KV pool is always charged on unpadded requests.
    return g[x][col]+(g[y][col]-g[x][col])*(b-x)/(y-x)


def capacity(h,t,variant):
    xs,g=grids()[h,t]
    mem=max(x for x in xs if g[x][2])
    assert mem=={('A3','D1'):238,('A3','D2'):36,('A5','D1'):154,('A5','D2'):42}[h,t]
    if h=='A5':
        blocks=24 if t=='D1' else 88
        assert (3714-1)//blocks==mem
        if variant=='pool95' and t=='D2':
            return (4050-1)//blocks  # sensitivity with terminal slope extended
        if variant!='pool_only':
            return min(mem,128) # independent deployment, not verified for #9
    elif variant=='extra_states':
        return max(b for b in range(1,mem+1) if interpolate(h,t,b,1)>=3*interpolate(h,t,b,3))
    return mem


def grid_step(h,t,total,variant='main'):
    b=max(1,total/DP[h])
    if variant=='padded':
        tokens=b*(1+DRAFT[h])
        width=8 if tokens<=256 else 16
        b=math.ceil(math.ceil((tokens-1.e-9)/width)*width/(1+DRAFT[h]))
    return interpolate(h,t,b)


class Estimate:
    """Predict a local shift in the stable window. No request times are invented."""
    def __init__(self,ref,variant='main'):
        self.v=ref
        self.h=h=ref['hw']
        self.t=t=ref['case']
        self.variant=variant
        self.limit=capacity(h,t,variant)*DP[h]
        self.k=3 if variant=='yield_k3' else DRAFT[h]
        if variant=='observed_peak_ratio':
            r=profiles()[ref['label']]
            self.limit*=r['active_mean']/r['active_max']
        self.t0=ref['tpot_ms']+{'tpot_low':-.05,'tpot_high':.05}.get(variant,0.)
        self.base_cycle=ref['ttft_ms']+(OUT-1)*self.t0
        self.ref_active=ref['mean_inflight']*(OUT-1)*self.t0/self.base_cycle
        self.ref_step=grid_step(h,t,self.ref_active,variant)
        self.scale=1.
        if variant=='profile_timing':
            r=profiles()[ref['label']]
            self.scale=r['mean_ms']/(self.tp(r['active_mean'],TARGET)*(1+self.k*TARGET))

    def tp(self,active,rate):
        scale=grid_step(self.h,self.t,active,self.variant)/self.ref_step
        return self.t0*self.scale*scale*(1+self.k*self.v['reported_rate'])/(1+self.k*rate)

    def point(self,c,rate):
        # Solve active = clients * inflight fraction * decoding fraction.
        # If the estimated mean would exceed the pool, end the search
        # instead of asserting any particular behavior for preemptions.
        v=self.v
        f=v['ttft_ms']*(c/v['clients'] if self.variant=='scale_ttft' else 1.)
        m=c*v['mean_inflight']/v['clients']
        a=min(self.limit,m*(self.ref_active/v['mean_inflight']))
        for _ in range(80):
            tp=self.tp(a,rate)
            d=(OUT-1)*tp
            nxt=m*d/(f+d)
            if abs(nxt-a)<1.e-7:
                break
            if nxt>self.limit+1.e-6 and a>=self.limit-1.e-6:
                return None
            a=min(nxt,self.limit)
        else:
            raise ValueError((self.h,self.t,self.variant,c,rate,'no fixed point'))
        if nxt>self.limit+1.e-6:
            return None
        # Keep selected count=3C and the observed fraction of a 3-cycle
        # window. Its denominator changes with both TTFT and decode time.
        cycle=f+d
        w=v['window_ms']*cycle/self.base_cycle
        if self.variant=='fixed_offset':
            w=v['window_ms']+3*(cycle-self.base_cycle)
        assert w>0
        st=3*c*OUT*1000/w/CARDS
        full=None
        if v['full_ms']:
            # Four full request generations + observed residual for fill/drain.
            # Full-run TPOT shifts proportionally to stable TPOT. A5 full
            # duration is unknown, so no estimated A5 total is shown.
            ms=v['full_ms']+4*((OUT-1)*v['full_tpot_ms']*(tp/self.t0-1)+f-v['ttft_ms'])
            assert ms>w and ms>0
            full=4*c*OUT*1000/ms/CARDS
        return dict(hw=self.h,case=self.t,variant=self.variant,clients=c,rate=rate,
          assumed_k=self.k,mean_decode_est=nxt,mean_dp_est=nxt/DP[self.h],cap_group=self.limit,
          ttft_ms=f,tpot_ms=tp,pass20=tp<20,pass50=tp<50,
          window_ms=w,stable_tps=st,full_tps=full,
          cycle_tps=m*OUT*1000/cycle/CARDS,net_step_proxy_ms=tp*(1+self.k*rate),
          shape_ms=grid_step(self.h,self.t,nxt,self.variant))

    def sweep(self,rate):
        out=[]
        # Solve on every integer client count through the first pool bind.
        for c in range(DP[self.h],int(4*self.limit)+1):
            r=self.point(c,rate)
            if r is None:
                break
            out.append(r)
        assert out and len(out)<4*self.limit-DP[self.h]+1
        return out


def best(curve,gate):
    ok=[p for p in curve if p['tpot_ms']<gate]
    x=max(ok,key=lambda p:p['stable_tps'])
    following=next((p for p in curve if p['clients']==ok[-1]['clients']+1),None)
    return dict(**x,gate_ms=gate,max_pass_clients=ok[-1]['clients'],
                next_clients=ok[-1]['clients']+1,next_tpot_ms=following['tpot_ms'] if following else None,
                boundary='TPOT' if following else 'scheduler_assumed' if
                   x['hw']=='A5' and x['cap_group']==256 else 'KV_model',
                margin_ms=gate-x['tpot_ms'])


@lru_cache(None)
def profiles():
    p=json.loads((SRC/'a5_profile.json').read_text())
    assert p['cards']==CARDS and p['mtp']==DRAFT['A5']
    for name,z in p['cases'].items():
        assert sum(z['active_counts'].values())==z['intervals']
        assert z['intervals']=={'D16':41,'D128':55}[name]
        assert abs(sum(int(b)*n for b,n in z['active_counts'].items())/z['intervals']-z['active_mean'])<1.e-6
    return p['cases']


def compare(v):
    e=Estimate(v)
    m=profiles()[v['label']]
    other,=[x for x in read(SRC/'a5_comparison.csv') if x['case']==v['label']]
    assert int(other['cards'])==4 and int(other['selected'])==480 and int(other['clients'])==160
    # A different build and load. Give the forecast the #9 rate; the other
    # benchmark's measured acceptance is not available. Do not update the fit.
    act=m['active_mean']
    step=e.tp(act,TARGET)*(1+2*TARGET)
    z=e.point(int(other['clients']),v['reported_rate'])
    report=float(other['stable_group'])/CARDS
    return dict(hw=v['hw'],case=v['case'],other_clients=160,other_tpot=float(other['tpot_ms']),
        other_stable=report,rate_assumption=v['reported_rate'],pred_stable=z['stable_tps'],
        pred_tpot=z['tpot_ms'],gap_pct=100*(z['stable_tps']/report-1),
        profile_active=act,profile_min=m['active_min'],profile_max=m['active_max'],
        profile_intervals=m['intervals'],profile_ms=m['mean_ms'],model_at_profile_active_ms=step,
        step_gap_pct=100*(step/m['mean_ms']-1),profile_device_tps_at75=m['physical_tps_card_at_75'],
        profile_device_tpot_at75=m['tpot_ms_at_75'])


def run(out):
    baseline=refs()
    curves,limits,alternates,check,observations=[],[],[],[],[]
    for v in baseline:
        engine=Estimate(v)
        z=engine.point(v['clients'],v['reported_rate'])
        assert abs(z['tpot_ms']-v['tpot_ms'])<1.e-6 and abs(z['stable_tps']-v['observed_tps'])<1.e-4
        if v['full_tps']:
            assert abs(z['full_tps']-v['full_tps'])<1.e-4
        else:
            assert z['full_tps'] is None
        observations.append(dict(**v,replay_tpot_ms=z['tpot_ms'],replay_stable=z['stable_tps'],
                                 replay_full=z['full_tps'],model_resident_cap=engine.limit))
        for label,rate in [('reported',v['reported_rate']),('70%',.70),('75%',TARGET),('80%',.80)]:
            rows=engine.sweep(rate)
            curves.extend(dict(rate_label=label,**row) for row in rows)
            for gate in (20,50):
                limits.append(dict(rate_label=label,**best(rows,gate)))
        variants=['padded','scale_ttft','fixed_offset','tpot_low','tpot_high']
        if v['hw']=='A5':
            check.append(compare(v))
            variants+=['yield_k3','pool_only','profile_timing']
            if v['case']=='D2':
                variants+=['observed_peak_ratio','pool95']
        else:
            variants+=['extra_states']
        for variant in variants:
            rows=Estimate(v,variant).sweep(TARGET)
            for gate in (20,50):
                alternates.append(best(rows,gate))
    for name,rows in [('anchors',observations),('curves',curves),('limits',limits),
                      ('sensitivity',alternates),('a5_crosschecks',check)]:
        save(out,'d_'+name,rows)
    return observations,curves,limits,alternates,check
