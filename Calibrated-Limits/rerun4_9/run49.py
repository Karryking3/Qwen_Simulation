"""Recompute the complete 4.9 matrix. Results are created exclusively."""
import argparse
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

BASE=Path(__file__).resolve().parents[2]
FILES=set()


def record(event,args):
    if event=='open' and isinstance(args[0],str) and 'r' in str(args[1]):
        p=Path(args[0])
        if BASE in p.parents and p.suffix in ('.py','.json','.csv','.jsonl','.txt','.yaml'):
            FILES.add(p)


if __name__=='__main__':
    sys.addaudithook(record)

from common49 import OLD,HERE,ROOT,SCENARIOS,CASES,dataset as ds,engine,service48
import device49 as gpu
import service49 as svc
import matrices49
import attention49
import auxiliary49
from path49 import gap_basis
from checks import external_checks
import coverage49
from review49 import compare,layout_comparison


def calibration(case,old,results):
    ref=engine.anchor(case)
    m,h,t=case
    row=service48.check_prefill(case) if t[0]=='P' else service48.check_decode(case)
    assert abs(row['observed']-float(old['observed']))<.001
    if m=='Q4' and t[0]=='D':
        v=ds.d_sources()[case]
        items,unit=svc.normalized(case)
        cost=service48.unit_costs(ref,v['clients'],'base',v['rate'],True)
        runs=ds.replay.simulate(items,v['clients'],[None]+[x/unit for x in cost[1:]])
        assert max(abs(x-y) for a,b in zip(v['data']['trace'],runs) for x,y in zip(a,b))<1e-5
        row['work_unit']=unit
    results['calibration'].append(row)
    return dict(model=m,hw=h,case=t,cards=ds.CARDS[m],reference=gpu.layout(ref),
            observed=row['observed'],observed_ms=row['observed_ms'],gate=ds.GATES[t],
            observed_pass=row['observed_ms']<ds.GATES[t],actual_rate=row['rate'],
            old_clients=row['clients'],old_full=row.get('total'),old_active=row.get('active'),
            estimate48=float(old['eng']),ideal48=float(old['roof_device']),old_layout=old['eng_layout'],
            current75=float(old['current_75']) if t[0]=='D' else None)


def collect_operators(results,points):
    for (k,b),reasons in points.items():
        for x in gpu.audit(k,b):
            results['operators'].append(dict(x,selection='+'.join(reasons)))
        results['time_breakdown'].append(dict(gpu.score_stage(k,b),selection='+'.join(reasons)))


def run_p(case,keys,results):
    prefix=engine.anchor(case)
    candidates={}
    for k in keys:
        results['stage_costs'].extend(gpu.prefill(k)[1])
        for tag in gpu.MODES:
            r=svc.p_point(k,tag)
            candidates[k,tag]=r
            results['prefill'].append(r)
    def best(tag):
        pool=[k for k in keys if candidates[k,tag]['passed']]
        if not pool:
            return None,None
        win=max(pool,key=lambda p:candidates[p,tag]['finite'])
        return win,candidates[win,tag]
    k,v=best('target')
    if not k:
        raise ValueError(('No prefill solution',case))
    audit=defaultdict(list)
    audit[prefix,None].append('original')
    audit[k,None].append('selected')
    collect_operators(results,audit)
    row=dict(layout=gpu.layout(k),target=v['finite'],same_layout=candidates[prefix,'target']['finite'],
             target_ms=v['mean_ttft'],margin_gib=v['margin_gib'],device=v['device'],
             steady=v['steady'],rr=v['rr'],smooth=v['smooth'],smooth_rr=v['smooth_rr'],
             smooth_ms=v['smooth_ttft'],hit=v['hit'],new=v['new'],new_tps=v['new_tps'],
             device_cycle_ms=v['cycle_dp_ms'],fixed_group_ms=v['service_fixed_group_ms'],
             fixed_lag_ms=v['fixed_lag_ms'],n=v['n'],done_qps=v['group_done_qps'])
    for tag in ('slow','fast','serial_net','agrs','floor','no_tail'):
        w,p=best(tag)
        if p:
            row[tag]=p['finite']
            row[tag+'_layout']=gpu.layout(w)
    return row


def run_d(case,keys,results):
    ref=engine.anchor(case)
    raw=ds.d_sources()[case]
    opts,device={},{}
    for k in keys:
        cap=ds.memory(k)
        results['capacity'].append(dict(**ds.fields(k),**{n:x for n,x in cap.items() if n not in ['xs','margin']}))
        results['stage_costs'].extend(gpu.decode(k))
        for tag in ('slow','fast','target','floor'):
            series=svc.device_curve(k,tag)
            if tag=='target':
                results['device_curve'].extend(series)
            for gate in [20,50]:
                b=svc.best(series,gate,'device')
                if b:
                    results['device_limits'].append(b)
                    device[k,tag,gate]=b
        tests=[(tag,tag,ds.TARGET,False) for tag in (*SCENARIOS,'serial_net','compact','no_tail')]
        tests.extend([('actual_rate','measured_cost',raw['rate'],False),
                      ('ttft_rises','target',ds.TARGET,True)])
        for label,scenario,rate,stress in tests:
            rows=svc.curves(k,scenario,rate,stress)
            if label=='target':
                results['stable_curve'].extend(rows)
            searches=[(20,'open')]
            if label=='target':
                searches.extend([(50,'open'),(20,'default'),(20,'all_resident'),(20,'joint')])
            for gate,policy in searches:
                point=svc.best(rows,gate,policy=policy)
                if not point:
                    continue
                opts[k,label,gate,policy]=point
                results['stable_limits'].append(dict(point,condition=label))
    def choice(tag,gate=20,policy='open'):
        options=[k for k in keys if (k,tag,gate,policy) in opts]
        if not options:
            return None,None
        key=max(options,key=lambda p:opts[p,tag,gate,policy]['stable'])
        return key,opts[key,tag,gate,policy]
    k,v=choice('target')
    if not k:
        raise ValueError(('No decode solution',case))
    cap=ds.memory(k)
    charged=math.ceil((v['peak'] or v['active'])/k[5])
    d=device.get((k,'target',20))
    b=d['b'] if d else math.ceil(v['active']/k[5])
    audit=defaultdict(list)
    audit[ref,math.ceil(raw['active']/ref[5])].append('original')
    audit[k,math.ceil(v['active']/k[5])].append('selected')
    audit[k,b].append('device')
    collect_operators(results,audit)
    z=opts.get((ref,'target',20,'open'))
    row=dict(layout=gpu.layout(k),target=v['stable'],target_ms=v['tpot'],same_layout=z['stable'] if z else None,
            target_rate=ds.TARGET,k=ds.MTPS[k[1]],clients=v['clients'],active=v['active'],
            peak=v['peak'],charged=charged,cap_dp=cap['memory_dp'],cap=cap['group_cap'],
            default_dp=cap['default_dp'],dispatch_relaxed=charged>cap['default_dp'],
            mem_source=cap['mem_source'],margin_gib=ds.linear(cap['xs'],cap['margin'],charged),
            ttft_ms=v['ttft_ms'],full=v['full'],full_tpot=v['full_tpot'],window_ms=v['window_ms'],
            selected=v['selected'],late=v.get('late'),last_pass=v['last_pass'],next_ms=v['next_tpot'],edge=v['edge'],
            device=d['device'] if d else None,device_b=b if d else None,
            device_cycle_ms=d['step'] if d else None,device_tpot=d['tpot'] if d else None)
    for name,tag,gate,policy in ([(a,a,20,'open') for a in ('slow','fast','actual_rate','compact','serial_net','ttft_rises','no_tail')]
                         +[('at50','target',50,'open')]+[(a,'target',20,a) for a in ('default','all_resident','joint')]):
        key,item=choice(tag,gate,policy)
        if item:
            row[name if name!='actual_rate' else 'at_measured_rate']=item['stable']
            row[name+'_layout']=gpu.layout(key)
            row[name+'_clients']=item['clients']
            row[name+'_tpot']=item['tpot']
            if name=='joint':
                row.update(joint_full=item['full'],joint_full_tpot=item['full_tpot'])
    return row


def run():
    results=defaultdict(list)
    historic={(r['model'],r['hw'],r['case']):r for r in ds.read(OLD/'results'/'summary.csv')}
    for case in CASES:
        keys=sorted(k for k in ds.graphs() if k[:3]==case)
        r=calibration(case,historic[case],results)
        fn=run_p if case[2][0]=='P' else run_d
        r.update(fn(case,keys,results))
        results['matched_layout'].extend(compare(case))
        r['vs_measured_pct']=100*(r['target']/r['observed']-1)
        r['vs_48_pct']=100*(r['target']/r['estimate48']-1)
        results['summary'].append(r)
        print(*case,r['layout'],*(round(r.get(k) or 0,2) for k in ('slow','target','fast','same_layout','device','target_ms')),flush=True)
    results['gap_sources']=[gap_basis(*case) for case in CASES]
    results['matrix_sources']=matrices49.evidence()
    results['matrix_samples']=matrices49.samples()
    results['attention_sources']=attention49.evidence()
    results['aux_sources']=auxiliary49.evidence()
    results['aux_occupancy']=auxiliary49.occupancy()
    results['aux_validation']=auxiliary49.validation()
    results['coverage']=[{k:v for k,v in x.items() if k!='names'} for x in coverage49.evidence()]
    results['other_runs']=external_checks()
    results['all_cases_4_9']=list(layout_comparison(results['summary']))
    return results


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(tables,out):
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in tables.items():
        ds.write(out,name,rows)
    inputs=sorted(FILES|set(HERE.glob('*.py'))|set(HERE.glob('*.json')))
    meta=dict(version='4.9',counts={k:len(v) for k,v in tables.items()},
        inputs={str(p.relative_to(BASE)):digest(p) for p in inputs if p.is_file()},
        outputs={p.name:digest(p) for p in sorted(out.glob('*.csv'))})
    (out/'manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    out=parser.parse_args().out.resolve()
    if out.exists():
        parser.error('Output must be a new directory')
    tables=run()
    save(tables,out)
