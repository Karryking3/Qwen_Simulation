"""4.8: immutable local inputs and per-rank capacity tests."""
import csv
import json
import math
import sys
from collections import defaultdict
from functools import lru_cache
from bisect import bisect_left
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
V4=ROOT/'rerun4'
for folder in ('rerun4','rerun4_5','rerun4_7'):
    sys.path.insert(1,str(ROOT/folder))
import model
import inputs as q4
import replay
import decode as q38
import prefill as p38

TAGS={'P1':'纯P 16K','P2':'纯P 128K','P3':'纯P 128K PrefixCache90',
      'D1':'单前缀纯D 16K','D2':'单前缀纯D 128K'}
MTPS={'A3':3,'A5':2}
MODELS={'Q4':'Qwen4-35B-A3B','Q38':'Qwen3.8-Flash-Next'}
CARDS={'Q4':1,'Q38':4}
TARGET=.75
GROUPS=('GMM1','GMM2','QSA','GDN','Indexer')
MODES=('base','operator','overlap','engineering','half','local','theory')
GATES={'P1':2000,'P2':15000,'P3':7000,'D1':20,'D2':20}


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def write(path,stem,rows):
    assert rows,stem
    with (path/(stem+'.csv')).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for row in rows for k in row)),lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:round(v,9) if isinstance(v,float) else v for k,v in row.items()})


def linear(xs,ys,x):
    if x<=xs[0]:
        return ys[0]
    if x>xs[-1]+1e-7:
        raise ValueError((x,xs[-1]))
    j=min(len(xs)-1,bisect_left(xs,x))
    a,b=xs[j-1],xs[j]
    return ys[j-1]+(ys[j]-ys[j-1])*(x-a)/(b-a)


def topo(key):
    return 'TP%d/PP%d/DP%d/EP%d'%key[3:7]


def fields(key):
    return dict(model=key[0],hw=key[1],case=key[2],cards=CARDS[key[0]],topology=topo(key),
                tp=key[3],pp=key[4],dp=key[5],ep=key[6])


@lru_cache(None)
def graphs():
    raw={}
    for folder in sorted(V4.glob('raw[1-4]')):
        for r in model.read_graphs(folder):
            k=tuple(model.identity(r))
            if k in raw:
                assert raw[k]['stage_ms']==r['stage_ms'] and raw[k]['stage_ops']==r['stage_ops']
            assert r['cards']==CARDS[r['model']]
            raw[k]=r
    groups=defaultdict(list)
    for r in raw.values():
        key=tuple(r[k] for k in 'model hw case tp pp dp ep'.split())
        if key[2].startswith('P'):
            key+=(r['chunk'],)
        else:
            assert r['mtp']==MTPS[key[1]] and r['query']==r['mtp']+1
        groups[key].append(r)
    return {k:sorted(v,key=lambda r:(r['b'],r['history'])) for k,v in groups.items()}


@lru_cache(None)
def d_sources():
    refs={}
    for (h,t),v in q4.cases().items():
        case='D1' if t=='D16' else 'D2'
        refs['Q4',h,case]=dict(data=v,rate=v['rate'],obs=v['stats']['stable_tps'],
            tpot=v['stats']['stable_tpot_ms'],clients=v['clients'],active=v['stats']['avg_decode_in_stable'])
    for r in q38.refs():
        refs['Q38',r['hw'],r['case']]=dict(data=r,rate=r['reported_rate'],obs=r['observed_tps'],
            tpot=r['tpot_ms'],clients=r['clients'],active=r['active_est'])
    assert len(refs)==8
    return refs


@lru_cache(None)
def p_sources():
    out={('Q38',h,c):x for (h,c),x in p38.inputs().items()}
    for (m,h,c),x in model.observations().items():
        if m=='Q4' and c.startswith('P'):
            assert int(x['failed'])==0 and x['window']=='total'
            n=int(x['success'])
            out[m,h,c]=dict(hw=h,case=c,dp=1,clients=int(x['clients']),n=n,
                tokens_per_req=int(x['tokens'])/n,tokens=int(x['tokens']),rr=float(x['rr']),
                gate_ms=float(x['limit_ms']),observed_duration_ms=float(x['seconds'])*1000,
                observed_tps=float(x['tps_card']),observed_mean_ms=float(x['mean_ms']))
    for (m,h,c),o in out.items():
        l,p=p38.fit(o)
        assert abs(o['tokens']*1000/o['observed_duration_ms']/CARDS[m]-o['observed_tps'])<1e-5
        o.update(lag=l,pergroup=p/o['dp'],service=o['tokens_per_req']*o['dp']*1000/p/CARDS[m])
    assert len(out)==12
    return out


def reference(key):
    return model.reference(graphs()[key][0])


@lru_cache(None)
def memory(key):
    """Capacity is per DP. Distinguish terminal memory, dispatch caps and sampling bounds."""
    m,h,c,tp,pp,dp,ep=key
    data=defaultdict(dict)
    for r in graphs()[key]:
        data[r['b']][r['history']+r['query']-model.LENGTH[c]]=r
    xs=sorted(data)
    points=[]
    bf16=[]
    for x in xs:
        p=data[x]
        assert 512 in p and 1023 in p
        state=0.
        if (m,h)==('Q38','A3'):
            state=36*48*128**2*x/tp/2**30
        conv=36*(16*2+48)*128*3*2*x/tp/2**30 if state else 0.
        free=min(p[i]['left_gib'] for i in (512,1023))-conv
        bf16.append(free-state*2)
        points.append(free-state*4)
    assert xs[0]==1
    model_cap=max(x for x in range(1,xs[-1]+1) if linear(xs,points,x)>=0)
    if h=='A3' and m=='Q4':
        pool=model.q4cap(c,tp)
        mem_source='33.89 GiB per rank'
    elif h=='A5' and m=='Q4':
        pool=3838//(29 if c=='D1' else 128)
        mem_source='3838 usable, block 1152'
        assert data[1][512]['memory']['block_size']==1152
    elif h=='A5':
        pool=int(data[1][512]['max_b'])
        mem_source='Q38 slab 90%%, block %d'%data[1][512]['memory']['block_size']
    else:
        pool=model_cap
        mem_source='A3 graph plus FP32 state, BF16 conv'
    cap=min(model_cap,pool)
    dispatch=64 if m=='Q4' and h=='A3' else 128 if m=='Q38' and h=='A5' else None
    bf16cap=max(x for x in range(1,xs[-1]+1) if linear(xs,bf16,x)>=0) if (m,h)==('Q38','A3') else None
    return dict(sample_max=xs[-1],memory_dp=cap,group_cap=dp*cap,pool_dp=pool,dispatch_dp=dispatch,bf16_dp=bf16cap,
        default_dp=min(cap,dispatch or cap),mem_source=mem_source,
        margin_at_cap_gib=linear(xs,points,cap),sample_limited=(xs[-1]==cap and h=='A3' and points[-1]>0),
        xs=xs,margin=points)


def p_groups(key):
    g=graphs()[key]
    m,h,c=key[:3]
    hit=model.scan.PREFIX[m,h] if c=='P3' else 0
    assert [r['history'] for r in g]==list(range(hit,model.LENGTH[c],key[7]))
    assert sum(r['query'] for r in g)==model.LENGTH[c]-hit
    return g,hit


def d_groups(key):
    items=defaultdict(dict)
    for r in graphs()[key]:
        items[r['b']][r['history']+r['query']-model.LENGTH[key[2]]]=r
    for x,g in sorted(items.items()):
        if 0 in g and key[0]=='Q4' and key[3]==1:
            yield x,[(g[0],1/6),(g[512],4/6),(g[1023],1/6)]
        else:
            yield x,[(g[512],1.)]
