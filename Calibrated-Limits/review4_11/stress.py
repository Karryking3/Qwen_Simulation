"""Controlled offline checks with independent re-selection under the 4.9 SLOs."""
import bisect
import math
import json
from collections import defaultdict
from statistics import median
from functools import lru_cache
from unittest.mock import patch

from bridge import (BASE, SUMMARY, CASES, ds, gpu, engine, p_eval, d_eval, close,
                    run as attribution, check_io)
import attention49 as att
import matrices49 as mat
from path49 import wire, schedule
from auxiliary49 import agrs_extra_ms


def sample_summary():
    bins=defaultdict(list)
    swiglu=defaultdict(list)
    for m,t,rank,op,n,capacity,count,duration,mac,vec in json.loads((BASE/'matrix_a5.json').read_text())['samples']:
        if op=='swiglu':
            swiglu[m,t,n].append(duration)
    for r in mat.samples():
        if r['op'] not in ('HC','GMM1','GMM2','QKV','GDN_in','GDN_out','QSA_out','Shared_up'):
            continue
        bins[r['model'],r['hw'],r['case'],r['op'],r['tokens']].append(r)
    for (m,h,t,op,tokens),xs in sorted(bins.items()):
        tp=2 if m=='Q38' else 1
        dp=2 if m=='Q38' or (h=='A3' and t[0]=='D') else 1
        y=mat._one(m,h,tp,dp,tokens,op)
        actual=median(x['actual_us'] for x in xs)
        a=swiglu.get((m,t,tokens)) if h=='A5' and op=='GMM1' else None
        extra=median(a) if a else 0.
        yield dict(model=m,hw=h,case=t,op=op,tp=tp,dp=dp,tokens=tokens,local_rows=y['rows'],
                   samples=len(xs),observed_kernel_us=actual,extra_swiglu_us=extra,
                   reference_us=actual+extra,target_us=y['target_us'],
                   target_speedup=(actual+extra)/y['target_us'],
                   median_mac_us=median(x['mac_us'] for x in xs),
                   effective_bytes_over_peak=max(x['byte_share'] for x in xs),
                   cube_assumed=y['achievable_cube'],mbu_assumed=y['achievable_mbu'])


@lru_cache(None)
def hc_grid(m,h):
    ns=defaultdict(list)
    for x in mat.samples():
        if x['model']==m and x['hw']==h and x['op']=='HC' and x['case'][0]=='D':
            ns[x['rows']].append(x['actual_us'])
    grid=sorted(ns)
    return grid,[median(ns[b]) for b in grid]


def hc_ms(k,r,calls):
    grid,ys=hc_grid(*k[:2])
    n=r["query"]*r["b"]
    if k[:2]==('Q38','A5'):
        n=math.ceil(n/k[3])
    # Bounded sensitivity, not extrapolation of a benchmark or of capacity.
    return calls*ds.linear(grid,ys,min(grid[-1],n))/1000


@lru_cache(None)
def own_gdn(m,h,t,q,end,tp):
    """For Q38 A5 prefill use its own archived 8192-token TP2 kernel."""
    other='P2' if t=='P3' else t
    ev,=[x for x in att.SNAP['counters'] if (x['model'],x['case'],x['op'])==(m,other,'GDN')]
    ref=dict(att.source(m,h,t,'GDN'), ref_model=m,ref_tp=2,ref_q=8192,ref_b=1,
             ref_ms=ev['observed_us']/1000,mac=ev['mac'],vec=ev['vec'],
             mte=max(ev['cube_mte'],ev['vec_mte']))
    row=dict(model=m,hw=h,case=t,tp=tp,query=q,b=1,history=end-q)
    src=att.work(m,h,2,8192,ref['ref_end'],1,False,'GDN')
    with patch.object(att,'source',lambda *x:ref), patch.object(att,'basis',lambda *x:src):
        return att.estimate(row,'GDN',1)['target_ms']


original_tiles=att.sparse_tiles


def no_reuse(q,end,d):
    tile=original_tiles(q,end,d)
    return (*tile[:4],tile[3],*tile[5:])


@lru_cache(None)
def matched_p(m,h,t):
    # Full main projection/GMM calls on large tiles only, scaled for tail chunks.
    sample='P2' if t=='P3' else t
    ref=7680 if h=='A3' else 8192
    return {x['op']:x['reference_us']/ref for x in sample_summary()
            if (x['model'],x['hw'],x['case'],x['tokens'])==(m,h,sample,ref)}


# Each family change uses 4.9 slow times with the target gap, TP/EP and tail.
CLASSES={'GMM':{'GMM1','GMM2'},'QSA':{'QSA'},'GDN':{'GDN'},'Indexer':{'Indexer'},
         'HC':{'HC','AuxHC'},'Route':{'Route','Router'},'Draft':{'Draft'},
         'Projection':{'Projection'},'Cache':{'Cache'},'NormAct':{'Norm','Activation','Quant'},
         'Shared':{'Shared'},'PLE':{'PLE','AuxPLE'},'Head':{'Head','Sampling'}}


def scenarios(k,r,i):
    m,h,t=k[:3]
    d=t.startswith('D')
    network=wire(r,i)
    pts=gpu.operators(r,i)
    # QSA main and draft only. Keep the measured reference cost and geometry.
    with patch.object(att,'sparse_tiles',no_reuse):
        mem=sum(att.estimate(r,'QSA',p['calls'],p['family']=='Draft',p['core_query'])['target_ms']
                - p['target_ms'] for p in pts if p['name'].endswith('QSA') and p['section']=='attention')
    assert mem>=-1.e-7
    for mode in (('actual','fixed75') if d else ('both',)):
        parts=pts
        if mode=='actual':
            row=dict(r,acceptance=ds.d_sources()[k[:3]]['rate'])
            parts=[att.estimate(row,'GDN',p['calls']) | {'section':'attention'}
                   if p['family']=='GDN' else p for p in pts]
        base=schedule(network,parts,'target')
        ref=base['elapsed_ms']
        tail=1+network['tail_ratio']
        values={'target':ref,'no_ep_overlap':ref+base['hidden_ms'],
                'no_extra_kv_reuse':ref+mem*tail}
        for tag,groups in CLASSES.items():
            if tag in ('GMM','Shared'):
                v=schedule(network,[dict(x,target_ms=x['slow_ms']) if x['family'] in groups else x
                                    for x in parts],'target')['elapsed_ms']
            else:
                v=ref+tail*sum(x['slow_ms']-x['target_ms'] for x in parts if x['family'] in groups)
            values['slow_'+tag]=v
        aux=sum(p['standalone_ms']-p['target_ms'] for p in parts if p['section']=='aux')
        values['aux_unfused']=ref+aux*tail
        values['joint']=ref+(aux+mem)*tail+base['hidden_ms']
        if d and hc_grid(m,h)[0]:
            hc=sum(p['calls'] for p in parts if p['family']=='HC')
            diff=max(0.,hc_ms(k,r,hc)-base['part_HC'])
            values['HC_samples']=ref+diff*tail
        if (m,h,t[0])==('Q38','A5','P'):
            gdn=sum((own_gdn(m,h,t,r['query'],r['query']+r['history'],r['tp'])*x['calls']-x['target_ms'])
                    for x in parts if x['family']=='GDN')
            values['GDN_own']=ref+gdn*tail
            values['AG_RS']=ref-network['ep_ms']+base['hidden_ms']+network['agrs_ms']+agrs_extra_ms(r,i)*tail
        if not d and (m,h)!=('Q38','A3') and k==engine.anchor(k[:3]):
            # Original layout only. Hold the EP overlap budget fixed. The
            # captured GMM1/SwiGLU and HC timings include the original kernel.
            unit=matched_p(m,h,t)
            def delta(groups):
                return sum(max(0.,unit[p['family']]*p['calls']*r['query']/1000-p['target_ms'])
                           for p in parts if p['family'] in groups)
            hc=delta({'HC'})*tail
            gmm=delta({'GMM1','GMM2'})*tail
            values.update(raw_P_HC=ref+hc,raw_P_GMM=ref+gmm,raw_P_both=ref+gmm+hc)
        yield mode,values


def tables(k):
    bins=defaultdict(list)
    if k[2][0]=='P':
        for r in ds.p_groups(k)[0]:
            for i in range(k[4]):
                for mode,values in scenarios(k,r,i):
                    for tag,value in values.items():
                        bins[mode,tag].append(value)
    else:
        for b in range(1,ds.memory(k)['memory_dp']+1):
            step=defaultdict(float)
            for row,w in gpu.shapes(k,b):
                for mode,values in scenarios(k,row,0):
                    for tag,value in values.items():
                        step[mode,tag]+=w*value
            for test,v in step.items():
                bins[test].append(v)
    return bins


def evaluate(c):
    r=SUMMARY[c]
    d=c[2][0]=='D'
    all_rows=[]
    for k in sorted(k for k in ds.graphs() if k[:3]==c):
        if not d and min(x['left_gib'] for x in ds.p_groups(k)[0])<0:
            continue
        memo={}
        for (mode,tag),times in tables(k).items():
            rate=(float(r['actual_rate']) if mode=='actual' else .75) if d else None
            cachekey=(rate,tuple(times))
            if cachekey not in memo:
                memo[cachekey]=d_eval(k,times,rate) if d else p_eval(k,times)
            pt=memo[cachekey]
            if pt and pt['tps'] is not None and pt['ms']<ds.GATES[c[2]]:
                all_rows.append(dict(**ds.fields(k),layout=gpu.layout(k),mode=mode,test=tag,
                                    rate=rate,original_layout=k==engine.anchor(c),**pt))
    selected=[]
    for mode,tag in sorted(set((row['mode'],row['test']) for row in all_rows)):
        best=max((row for row in all_rows if row['mode']==mode and row['test']==tag),
                 key=lambda p:p['tps'])
        ref=float(r['at_measured_rate'] if mode=='actual' else r['target'])
        if tag.startswith('raw_P_'):
            ref=float(r['same_layout'])
        if tag=='target':
            close(best['tps'],ref)
            assert best['layout']==r['actual_rate_layout' if mode=='actual' else 'layout']
            if d:
                assert int(r['actual_rate_clients' if mode=='actual' else 'clients'])==best['pressure']
        if tag=='no_ep_overlap' and mode!='actual':
            close(best['tps'],r['serial_net'])
        if tag=='AG_RS':
            close(best['tps'],r['agrs'])
        selected.append(dict(**best,reference_tps=ref,observed=float(r['observed']),
                        loss_pct=100*(1-best['tps']/ref),
                        vs_obs_pct=100*(best['tps']/float(r['observed'])-1)))
    assert len([x for x in selected if x['test']=='target'])==(2 if d else 1)
    return selected,all_rows


def run(dest):
    inputs=check_io()
    data=attribution()
    data['shape_check']=list(sample_summary())
    data['stress']=[]
    data['stress_layouts']=[]
    for c in CASES:
        selected,sweep=evaluate(c)
        data['stress'].extend(selected)
        data['stress_layouts'].extend(sweep)
        print(*c,len(selected),len(sweep),flush=True)
    assert inputs==check_io()
    dest.mkdir()
    for name,rows in data.items():
        ds.write(dest,name,rows)
    import hashlib
    meta=dict(upstream=inputs,counts={k:len(v) for k,v in data.items()},
              files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.glob('*.csv'))})
    (dest/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    import argparse
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    arg=cli.parse_args()
    if arg.output.exists():
        cli.error('use a new output directory')
    run(arg.output)
