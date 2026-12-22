"""Replace aligned backbone costs *before* scheduling and candidate ranking."""
from collections import defaultdict
import csv
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
from statistics import median, mean

import a3_pool
import fit_device
import holdout
import scan

HOME=Path(__file__).resolve().parent
BASE=HOME.parent
LENGTH=dict(P1=16384,P2=131072,P3=131072,D1=16384,D2=131072)
RENAME={'GMM1+SwiGLU':'GMM1','IndexScore':'Indexer','GDN+commit/10':'GDN'}
PAD={('A3','D1'):(32,32),('A3','D2'):(21,24),('A5','D1'):(111,112),('A5','D2'):(27,27)}
with (BASE/'service/q4_a5_monitor.csv').open(encoding='utf-8-sig') as source:
    MONITOR={r['case']:r for r in csv.DictReader(source) if r['profiling']=='no_stack'}
A5_COMMIT=tuple(1+int(MONITOR[c]['accepted_tokens'])/int(MONITOR[c]['drafts']) for c in ('D16','D128'))
COMMIT={('Q4','A3'):(2.708,2.708),('Q4','A5'):A5_COMMIT,
        ('Q38','A3'):(3.1,3.1),('Q38','A5'):(2.413,2.247)}
WEIGHTS=dict(map(json.loads,(BASE.parent/'Qwen4-35b-a3b-Simulation/deployment/replay/weights.jsonl').read_text().splitlines()))

def observations():
    with (BASE/'service-3.1/results/summary20.csv').open(encoding='utf-8-sig') as f:
        return {(r['model'],r['platform'],r['case']):r for r in csv.DictReader(f)}

def identity(r):
    return [r[x] for x in 'hw model tp pp dp case b query history chunk'.split()]

def read_graphs(folder):
    version=json.loads((folder/'version.json').read_text())
    for f,digest in version['files'].items():
        assert hashlib.sha256((HOME/f).read_bytes()).hexdigest()==digest, f
    tasks=json.loads((folder/'plan.json').read_text())
    result=[]
    for i,t in enumerate(tasks):
        path=folder/('%03d.jsonl'%i)
        rows=list(map(json.loads,path.read_text().splitlines()))
        assert list(map(identity,rows))==t, path
        for r in rows:
            r.setdefault('stage_ms',[r['step_ms']])
            assert math.isclose(sum(r['stage_ms']),r['step_ms']) and r['step_ms']>0
            assert r['cards']*(2 if r['hw']=='A3' else 1)==r['tp']*r['pp']*r['dp']
        result.extend(rows)
    return result

def ops(r,i):
    return {RENAME.get(k,k):v['ms'] for k,v in r['stage_ops'][i].items()}

def reference(r):
    m,h,c=r['model'],r['hw'],r['case']
    if m=='Q4':
        return r['tp']==1 and (h=='A5' or r['pp']==(2 if c[0]=='P' else 1))
    return r['tp']==2 and r['pp']==(4 if h=='A3' and c[0]=='P' else 1)

def roof(r,active):
    """Physical per-rank lower bounds in milliseconds for the Q4 layout only."""
    h,c,q,b=r['hw'],r['case'],r['query'],r['b']
    d=c.startswith('D')
    shape=(((q,r['history']+q,b),),active)
    # Include the per-ten-layer GDN commit in the D cost just once.
    commit=COMMIT['Q4',h][int(c[1])-1] if d else 1
    minima=holdout._roof(h,d,shape,commit)
    return {RENAME.get(k,k):n*minima[k]/1000 for k,n in holdout._calls(h,d).items()}

def fit(raw):
    """Each anchor includes 5 operator groups and one signed net remainder.
    Length-interpolation points are held back. For the long A3 PP1 stage,
    the receiver wait in its first observed block is also excluded from fit.
    """
    ref={(r['hw'],r['case'],r['b'],r['query'],r['history']):r for r in raw if reference(r) and r['model']=='Q4'}
    coefficients=defaultdict(list)
    audit=[]
    for a in fit_device.anchors():
        h,c,i=a['hw'],a['case'],a['stage']
        rows=[ref[(h,c,*shape)] for shape in a['shapes']]
        active=PAD[h,c][0] if c[0]=='D' else 1
        minimum={k:sum(roof(r,active)[k] for r in rows) for k in a['groups_ms']}
        total=sum(r['stage_ms'][i] for r in rows)
        net=total-sum(sum(ops(r,i).values()) for r in rows)
        actual=a['elapsed_ms']-sum(a['groups_ms'].values())
        assert net>0 and actual>0
        eta={k:minimum[k]/v for k,v in a['groups_ms'].items()}
        assert all(0<e<=1 for e in eta.values()), (a,eta)
        include=c!='P2' or a['shapes'][0][2]==(53760 if h=='A3' else 32768)
        params=dict(**eta,net_ratio=actual/net,net_delta_ms=actual-net)
        if include:
            coefficients[h,c,i].append(params)
        audit.append(dict(**a,fit=include,native_ms=total,native_net_ms=net,actual_net_ms=actual,
                          minimum_ms=minimum,params=params))
    fitted={k:{name:median(x[name] for x in v) for name in v[0]} for k,v in coefficients.items()}
    assert len(fitted)==11
    for a in audit:
        cf=fitted[a['hw'],a['case'],a['stage']]
        est=a['native_net_ms']*cf['net_ratio']+sum(v/cf[k] for k,v in a['minimum_ms'].items())
        a.update(predicted_ms=est,error_pct=(est/a['elapsed_ms']-1)*100)
    return fitted,audit

def times(r,coefs,active):
    """Return stage work in ms. Do not transfer coefficients across topologies."""
    h,c=r['hw'],r['case']
    modes={'native':r['stage_ms']}
    if r['model']!='Q4' or not reference(r) or (h,c,0) not in coefs:
        return modes
    lower=roof(r,active)
    for i,ms in enumerate(r['stage_ms']):
        cfg=coefs[h,c,i]
        raw=ops(r,i)
        groups={k:v/cfg[k] for k,v in lower.items()}
        rest=ms-sum(raw.values())
        adjusted=rest*cfg['net_ratio']
        assert rest>0 and adjusted>0
        base=adjusted+sum(groups.values())
        saving={k:max(0,groups[k]-max(lower[k],raw[k])) for k in ['QSA','GDN']}
        for tag,value in [('fit',base),('qsa',base-saving['QSA']),
                          ('goal',base-sum(saving.values())),('half',base-sum(saving.values())*.5),
                          ('offset',sum(groups.values())+max(0,rest+cfg['net_delta_ms']))]:
            modes.setdefault(tag,[]).append(value)
    return modes

def point(r):
    return {k:r[k] for k in ('model','hw','case','tp','pp','dp','ep','cards','chunk')}

def prefill(raw,coefs):
    by=defaultdict(list)
    for r in raw:
        if r['case'][0]=='P':
            by[tuple(point(r).values())].append(r)
    out=[]
    for group in by.values():
        rows=sorted(group,key=lambda r:r['history'])
        r=rows[0]
        c,h,m=r['case'],r['hw'],r['model']
        length=LENGTH[c]
        start=scan.PREFIX[m,h] if c=='P3' else 0
        assert [v['history'] for v in rows]==list(range(start,length,r['chunk']))
        assert sum(v['query'] for v in rows)==length-start
        costs=[times(v,coefs,1) for v in rows]
        for mode in costs[0]:
            # Sequential chunks within a single request. PP stages can overlap
            # different requests. Also report the ideal intra-request overlap.
            stages=[sum(col) for col in zip(*(s[mode] for s in costs))]
            finish=[0.]*len(stages)
            for part in costs:
                for i,x in enumerate(part[mode]):
                    finish[i]=max(finish[i],finish[i-1] if i else 0)+x
            interval=max(stages)
            latency=sum(stages)
            throughput=1000*r['dp']*length/(interval*r['cards'])
            out.append(dict(**point(r),reference=reference(r),mode=mode,hit_tokens=start,
                actual_new_tokens=length-start,parts=len(rows),stage_totals_ms=stages,
                latency_ms=latency,period_ms=interval,chunk_pipeline_ms=finish[-1],
                feasible=all(v['feasible'] for v in rows),peak_gib=max(v['peak_gib'] for v in rows),
                left_gib=min(v['left_gib'] for v in rows),weight_gib=r['weight_gib'],
                tps=throughput,new_tps=throughput*(length-start)/length))
    return out

@lru_cache(None)
def q4cap(case,tp):
    return a3_pool.q4(case,tp)['max_b']

def decode(raw,extra,coefs,policy='observed'):
    points={tuple(identity(r)):r for r in extra if r['case'][0]=='D'}
    mids={tuple(identity(r)):r for r in raw if r['case'][0]=='D'}
    results=[]
    for key,r in mids.items():
        h,m,c,b=r['hw'],r['model'],r['case'],r['b']
        q4ref=m=='Q4' and reference(r)
        act,graph=PAD[h,c]
        if policy!='observed' and not q4ref:
            continue
        if policy=='bucket':
            stride=8 if h=='A3' else 16 if c=='D1' else 1
            graph=math.ceil(b/stride)*stride
        elif policy=='none' or b!=act:
            graph=b
        if q4ref and b!=graph:
            k=list(key)
            k[6]=graph
            if tuple(k) not in mids:
                continue
            r=mids[tuple(k)]
        def pos(offset):
            k=identity(r)
            k[8]+=offset-512
            return points[tuple(k)]
        tail=pos(1023)
        triplet=[pos(0),r,tail] if q4ref else [r]
        rows=[times(s,coefs,b) for s in triplet]
        cap=r.get('max_b')
        if m=='Q4' and h=='A3':
            cap=q4cap(c,r['tp'])
        monitor_cap=None
        if m=='Q4' and h=='A5':
            mon=MONITOR['D16' if c=='D1' else 'D128']
            unit=math.ceil(int(mon['kv_used_max'])/float(mon['running_max']))
            monitor_cap=int(mon['kv_blocks_usable'])//unit
            cap=min(cap,monitor_cap)
        # Use real active B for residence, graph B only for time. Read the
        # original (unpadded) batch's peak at both middle and end.
        unpadded=list(key)
        unpadded[8]+=511
        end=points[tuple(unpadded)]
        pad_gib=max(0,tail['activation_gib']-end['activation_gib'])
        # No A3 Q38 service slab is known. Keep the plotted native margin
        # and additionally budget one BF16 recurrent + conv state per request.
        graph_left=min(mids[key]['left_gib'],end['left_gib'])-pad_gib
        state=0.
        if m=='Q38' and h=='A3':
            assert end['fixed_cache_gib']==0
            state=36*(48*128**2+(16*2+48)*128*3)*2*b/r['tp']/2**30
        headroom=graph_left-state
        feasible=headroom>=0 and (cap is None or b<=cap)
        for mode in rows[0]:
            v=[x[mode][0] for x in rows]
            commit=COMMIT[m,h][int(c[1])-1]
            cycle=(v[0]+4*v[1]+v[2])/6 if q4ref else v[0]
            tpot=worst=cycle/commit
            tps=1000*b*r['dp']/tpot/r['cards']
            if q4ref and h=='A3':
                lat=[sum(a*t for a,t in zip(x,v)) for x,_ in WEIGHTS[b]]
                rates=[1000/sum(a*t for a,t in zip(y,v))*r['dp']/r['cards'] for _,y in WEIGHTS[b]]
                tpot,worst,tps=mean(lat),max(lat),mean(rates)
                commit=mean(1/(b*sum(y)) for _,y in WEIGHTS[b])
                cycle=mean(sum(a*t for a,t in zip(y,v))/sum(y) for _,y in WEIGHTS[b])
            results.append(dict(**point(r),reference=reference(r),mode=mode,b=b,graph_b=r['b'],
                active=b*r['dp'],commit=commit,mid_ms=v[len(v)//2],step_ms=cycle,
                tpot=tpot,worst_ms=worst,tps=tps,required_commit_20ms=cycle/20,
                weight_gib=r['weight_gib'],peak_gib=end['peak_gib']+pad_gib+state,left_gib=headroom,
                graph_left_gib=graph_left,state_gib=state,
                cap_b=cap,slab_b=r.get('max_b'),monitor_b=monitor_cap,padding=policy,
                feasible=feasible,scheduler_ok=not(m=='Q4' and h=='A3' and b>32)))
    return results
