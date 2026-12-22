"""A3 decode only. Conditional diagnostics, no service TPS in device model."""
import sys
from pathlib import Path
from functools import lru_cache
from statistics import median,mean
import math
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'profile_only'))
from run import ds,engine,gpu,stage,trace,case,fields,CASES,text
from build import ROOT

device=[]
operators=[]
service=[]
window=[]
curve=[]
dispersion=[]
prior={case(x):x for x in ds.read(here.parent/'profile_only/data/comparison.csv')}

@lru_cache(None)
def shape(c,b):
    k=engine.anchor(c)
    rate=ds.d_sources()[c]['rate']
    total=main=attention=0.
    for r,w in gpu.shapes(k,b):
        offset=len(trace)
        a=stage(c,dict(r,acceptance=rate),0,w)
        parts=trace[offset:]
        excluded=sum(x['ms'] for x in parts if 'draft_' in x['op'] or x['op'] in
                     ('aux_verify_logits','aux_reject'))
        total+=w*sum(a.values())
        main+=w*(sum(a.values())-excluded*(1+a['tail']/sum(x['ms'] for x in parts)))
        attention+=w*sum(x['ms'] for x in parts if x['op'] in ('GDN','QSA','Indexer'))
    return total,main,attention

def calibration(c,label):
    ranks=[r for r in ds.read(ROOT/'a3_752t/a3_rank_timing.csv') if r['case']==label]
    raw=[r for r in ds.read(ROOT/'a3_752t/operators.csv') if r['case']==label]
    def value(split,col):
        return median(float(r[col]) for r in ranks if r['split']==split and r[col])
    active=int(value('train','active'))
    slots=int(value('train','graph'))
    obs=value('train','start_to_next_ms')
    target=shape(c,slots)[0]+shape(c,active)[2]-shape(c,slots)[2]
    factor=obs/target
    for split in ['train','time','rank']:
        measured=value(split,'start_to_next_ms')
        device.append(dict(**fields(c),sample=split,scope='step',active=active,slots=slots,
            measured_ms=measured,model_ms=target,adjusted_ms=obs,error_pct=100*(obs/measured-1),
            main_span_ms=value(split,'main_span_ms'),gap_ms=value(split,'gap_ms')))
    for r in raw:
        if r['split']!='train':continue
        x=float(r['actual_us'])
        for s in ['time','rank']:
            y=float(next(z for z in raw if z['op']==r['op'] and z['split']==s)['actual_us'])
            operators.append(dict(**fields(c),op=r['op'],split=s,train_us=x,sample_us=y,
                calls=float(r['calls'])/float(r['rank_steps']),error_pct=100*(x/y-1)))
    return factor


def analyze(c):
    d=ds.d_sources()[c]
    raw=d['data']
    a=prior[c]
    k=engine.anchor(c)
    dp=k[5]
    n=d['clients']
    factor=calibration(c,'D16' if c[-1]=='D1' else 'D128')
    yield_=1+3*d['rate']
    limit=ds.memory(k)['memory_dp']*dp
    @lru_cache(None)
    def step(b):
        original,main,_=shape(c,b)
        adjusted=original*factor
        curve.append(dict(**fields(c),local_batch=b,raw_ms=original,main_proxy_ms=main,adjusted_ms=adjusted))
        return adjusted/yield_
    actual=d['tpot']
    b=math.ceil(d['active']/dp)
    orig=shape(c,b)[0]/yield_
    controlled=step(b)
    tr=sorted(raw['trace'])
    ends=sorted(x[2] for x in tr)
    jobs=[(s-(ends[i-n] if i>=n else 0),f-s,1023.) for i,(s,f,e) in enumerate(tr)]
    assert min(x[0] for x in jobs)>=0 and n<=limit
    costs=[None]+[step(math.ceil(i/dp)) for i in range(1,n+1)]
    result=ds.replay.score(ds.replay.simulate(jobs,n,costs),n)
    seen=ds.replay.score(tr,n)
    # Diagnostic only. Infer relative demand, then remove the absolute time scale.
    ev=sorted([(f,1) for s,f,e in tr]+[(e,-1) for s,f,e in tr])
    clock={}
    ticks=0.
    prev=count=0
    for time,diff in ev:
        if count:ticks+=(time-prev)/costs[count]
        clock[time]=ticks
        count+=diff
        prev=time
    demand=[clock[e]-clock[f] for s,f,e in tr]
    weights=[z/mean(demand) for z in demand]
    varied=ds.replay.score(ds.replay.simulate([(s,f,w*a) for (s,f,w),a in zip(jobs,weights)],n,costs),n)
    for label,v in [('observed',seen),('equal',result),('relative_from_trace',varied)]:
        dispersion.append(dict(**fields(c),scenario=label,left=v['left_ms'],right=v['right_ms'],
            duration=v['stable_s'],full=v['total_tps'],stable=v['stable_tps'],tpot=v['stable_tpot_ms'],
            relative_p10=sorted(weights)[len(weights)//10],relative_p90=sorted(weights)[9*len(weights)//10]))
    active=result['avg_decode_in_stable']
    full=result['total_tps']
    stable=result['stable_tps']
    span=result['stable_s']*1000
    selected=result['selected']
    tpot=result['stable_tpot_ms']
    observed_span=seen['stable_s']*1000
    actual_count=seen['selected']
    check=seen['stable_tps']
    ttft=mean(f-s for s,f,e in tr)
    assert abs(check-d['obs'])<1e-4
    service.append(dict(**fields(c),clients=n,rate=d['rate'],ttft_input_ms=ttft,observed_active=d['active'],
        predicted_active=active,observed_tpot=actual,previous_tpot=float(a['predicted_ms']),
        controlled_batch=b,batch_only_tpot=orig,adjusted_same_batch=controlled,
        device_factor=factor,predicted_tpot=tpot,error_pct=100*(tpot/actual-1),
        implied_step=yield_*actual,sim_step=yield_*tpot))
    full_obs=float(a['observed_full'])
    window.append(dict(**fields(c),observed_full=full_obs,observed_stable=d['obs'],
        observed_multiplier=d['obs']/full_obs,old_multiplier=float(a['predicted'])/float(a['full_tps']),
        previous_stable=float(a['predicted']),predicted_full=full,predicted_stable=stable,
        predicted_multiplier=stable/full if full else None,observed_window_ms=observed_span,
        predicted_window_ms=span,observed_selected=actual_count,predicted_selected=selected,
        accounting_check=check,stable_error_pct=100*(stable/d['obs']-1) if stable else None))

if __name__=='__main__':
    out=Path(sys.argv[1])
    for c in CASES:
        if c[:2]==('Q4','A3') and c[2] in ('D1','D2'):analyze(c)
    out.mkdir()
    for key,data in [('device',device),('operators',operators),('service',service),('window',window),('curve',curve),('dispersion',dispersion)]:
        ds.write(out,key,data)
