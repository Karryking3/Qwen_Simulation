"""Measured traces and unscaled graph timing curves. No profile-derived A5 D fit."""
import json
import math
import sys
from pathlib import Path
from functools import lru_cache

from replay import score, TOKENS

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SRC=HERE/'source'
V44=ROOT/'rerun4_4'
sys.path.insert(0,str(V44))
import calibrate as old
sys.path.insert(0,str(ROOT/'rerun4'))
import model
from calibrate import read,save

A3_GRID=(1,2,4,8,9,12,16,24,32,48,64)
A5_GRID=sorted({math.ceil(t/3) for t in (1,2,4,*range(8,256,8),*range(256,513,16))})
LABEL={'D16':'D1','D128':'D2'}
PLATFORMS=('A3','A5')


def cases():
    orig=read(ROOT/'service/service_benchmark.csv')
    a5=old.audit()
    counters=read(SRC/'a3_counters.csv')
    a3_bounds=read(SRC/'a3_boundaries.csv')
    cases={}
    for hw in PLATFORMS:
        source=read(SRC/'a3_requests.csv' if hw=='A3' else V44/'source/requests.csv')
        for name,run in [('D16','A'),('D128','B')]:
            r,=[v for v in orig if v['case']==name and v['platform']==hw and v['model'].startswith('Qwen4-')]
            n=int(r['client_max_concurrency'])
            series=[v for v in source if v['run']==run]
            assert len(series)==4*n and all(int(x['output_tokens'])==TOKENS for x in series)
            trace=[tuple(float(v[k]) for k in ('start_ms','first_token_ms','end_ms')) for v in series]
            assert trace==sorted(trace)
            stats=score(trace,n)
            mark='in_stable' if hw=='A3' else 'stable_selected'
            assert all(int(v[mark])==int(stats['left_ms']<=s<=stats['right_ms'])
                       for (s,_,_),v in zip(trace,series))
            if hw=='A3':
                both=[v for v in counters if v['run']==run]
                assert len(both)==2
                for v in both:
                    assert int(v['gen_end'])-int(v['gen_start'])==int(v['gen_delta'])==int(v['requests_delta'])*1024
                    assert int(v['draft_tokens_delta'])==3*int(v['drafts_delta'])
                assert sum(int(v['gen_delta']) for v in both)==len(series)*TOKENS
                num=sum(int(v['accepted_tokens_delta']) for v in both)
                den=sum(int(v['draft_tokens_delta']) for v in both)
                edge=next(v for v in a3_bounds if v['run']==run)
                for k,w in [('left_ms','stable_t0'),('right_ms','stable_t1')]:
                    assert abs(stats[k]-float(edge[w]))<=.001
                assert abs(stats['total_tps']-{'A':2359.6925,'B':1979.4133}[run])<.001
                drafts=3
            else:
                a=a5[name]
                num,den,drafts=a['accepted'],a['proposed'],2
                for k in ('stable_tpot_ms','total_tps','total_tpot_ms'):
                    assert abs(a[k]-stats[k])<1e-7
            assert abs(100*num/den-float(r['acceptance_pct_reported']))<.0051
            assert int(r['success'])==stats['selected']
            assert abs(stats['stable_s']-float(r['duration_s']))<.000002
            assert abs(stats['stable_tps']-float(r['output_tps_card']))<.001
            assert abs(stats['stable_tpot_ms']-float(r['avg_tpot_ms']))<.051
            cases[hw,name]=dict(hardware=hw,case=name,clients=n,trace=trace,drafts=drafts,
                rate=num/den,accepted=num,proposed=den,stats=stats)
    return cases


def slots(hw,b,grid):
    if grid=='exact':
        return b
    if grid=='eight':
        return math.ceil(b/8)*8
    values=A3_GRID if hw=='A3' else A5_GRID
    return next(x for x in values if x>=b)


@lru_cache(None)
def a3_samples():
    coefs={}
    for tag,v in json.loads((ROOT/'rerun4_2/results/fit.json').read_text()).items():
        h,c,stage=tag.split('/')
        if h=='A3' and c.startswith('D'):
            coefs[h,c,int(stage)]=v
    points={}
    for name in ['raw1','raw2','raw3','raw4']:
        for row in model.read_graphs(ROOT/'rerun4'/name):
            if (row['model'],row['hw'],row['tp'])!=('Q4','A3',1) or not row['case'].startswith('D'):
                continue
            assert row['dp']==2 and row['query']==4
            offset=row['history']+4-model.LENGTH[row['case']]
            points[row['case'],row['b'],offset]=row
    return coefs,points


@lru_cache(None)
def a3_cost(tag,active,graph):
    # Use actual active rows for sparse work, graph size for padded kernels.
    cf,pts=a3_samples()
    c=LABEL[tag]
    values=[model.times(pts[c,graph,x],cf,active) for x in [0,512,1023]]
    costs={mode:(values[0][mode][0]+4*values[1][mode][0]+values[2][mode][0])/6
           for mode in ('fit','half','goal')}
    base=min(pts[c,active,x]['left_gib'] for x in (0,512,1023))
    extra=max(0,pts[c,graph,1023]['activation_gib']-pts[c,active,1023]['activation_gib'])
    return costs,base-extra


@lru_cache(None)
def resource(hw,tag,grid='grid',mode='fit'):
    # Load is the combined decode concurrency of one physical card.
    dp=2 if hw=='A3' else 1
    if hw=='A3':
        cap=min(model.q4cap(LABEL[tag],1),64)
    else:
        assert mode=='fit'
        cap=old.pool_config()[tag]['cap']
        native=native_a5()[tag]
    rows=[None]
    for c in range(1,dp*cap+1):
        b=math.ceil(c/dp)
        g=slots(hw,b,grid)
        if hw=='A3':
            times,free=a3_cost(tag,b,g)
            ms=times[mode]
        else:
            ms,free=native[g]
        assert free>=0 and ms>0
        rows.append(dict(step=ms,dp=dp,largest_dp=b,slots_per_dp=g,free_graph=free,cap_dp=cap))
    return rows


@lru_cache(None)
def native_a5():
    return old.reference_curves()
