"""A5 Qwen4 1152. Profile-free, local calibration and validation. Python >=3.9."""
import argparse
import csv
import hashlib
import json
import math
import runpy
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE = HERE / 'source'
V4 = ROOT / 'rerun4'
PREV = ROOT / 'rerun4_2/results'
SLAB = ROOT.parent / 'A5-C8-C4-Calibration/scripts/cache_slab.py'
LENGTH = {'D16':16384, 'D128':131072}
CONFIG = json.loads((SOURCE / 'run.json').read_text())
OUTPUT = CONFIG['output']
CYCLE = OUTPUT/(OUTPUT-1)


def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def save(folder, name, rows):
    with (folder / (name+'.csv')).open('x',encoding='utf-8-sig',newline='') as f:
        fields = list(dict.fromkeys(k for row in rows for k in row))
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})


def pct(x,ref):
    return 100*(x/ref-1)


def audit():
    """Reproduce all 552 requests; never infer same-window emissions from packet counts."""
    summary = read(SOURCE/'summary.csv')
    clients = read(SOURCE/'requests.csv')
    logs = read(SOURCE/'d_log.csv')
    stages = read(SOURCE/'stage.csv')
    assert len(clients)==552 and len(logs)==14 and len(summary)==2 and len(stages)==4
    out = {}
    for row in summary:
        tag,run,b = row['case'],row['run'],int(row['max_concurrency'])
        req = [v for v in clients if v['run']==run]
        lg = [v for v in logs if v['run']==run]
        assert len(req)==b*4==sum(int(v['finished_interval']) for v in lg)
        assert all(int(v['output_tokens'])==OUTPUT for v in req)
        times = [(float(v['start_ms']),float(v['first_token_ms']),float(v['end_ms'])) for v in req]
        assert min(t[0] for t in times)==0 and all(s<f<e for s,f,e in times)
        events = sorted((t,sign) for s,f,e in times for t,sign in ((s,1),(e,-1)))
        peaks, n = [], 0
        for t,sign in events:
            n += sign
            assert 0<=n<=b
            if n==b and sign==1:
                peaks.append(t)
        left,right = peaks[1],peaks[-1]
        assert (left,right)==(float(row['stable_start_ms']),float(row['stable_end_ms']))
        sel = [(s,f,e) for s,f,e in times if left<=s<=right]
        assert all(int(v['stable_selected'])==(left<=s<=right) for v,(s,f,e) in zip(req,times))
        late=sum(e>right for s,f,e in sel)
        assert late==int(row['selected_done_later'])
        duration=max(e for s,f,e in times)
        def latency(data):
            return mean(e-f for s,f,e in data)/(OUTPUT-1)
        tp, criterion = latency(times),latency(sel)
        total = len(times)*OUTPUT*1000/duration
        reported = len(sel)*OUTPUT*1000/(right-left)
        for stage,rate,lat in [('total',total,tp),('stable',reported,criterion)]:
            stage_row,=[x for x in stages if x['run']==run and x['stage']==stage]
            assert abs(rate-float(stage_row['output_tps']))<.0001 and abs(lat-float(stage_row['tpot_ms']))<.0001
        proposed=sum(int(v['draft_tokens_interval']) for v in lg)
        accepted=sum(int(v['accepted_tokens_interval']) for v in lg)
        assert proposed==int(row['d_log_draft_tokens_sum']) and accepted==int(row['d_log_accepted_tokens_sum'])
        a = accepted/proposed
        # Overlap of client first-to-last intervals, not a reading of server running.
        effective = sum(e-f for s,f,e in times)/duration
        assert math.isclose(effective*1000*CYCLE/tp,total,rel_tol=1e-10)
        middle=lg[1:-1]
        assert all(int(v['running'])==b and int(v['waiting'])==0 for v in middle)
        rates=[float(v['avg_generation_tps']) for v in middle]
        blocks=CONFIG['pool_blocks']-CONFIG['reserved_null']
        observed_blocks=[float(v['kv_pct'])*blocks/(100*b) for v in middle]
        out[tag]=dict(case=tag,clients=b,requests=len(times),success=len(times),
            total_s=duration/1000,total_tokens=OUTPUT*len(times),total_tps=total,total_tpot_ms=tp,
            stable_start_ms=left,stable_end_ms=right,selected=len(sel),selected_late=late,
            client_stable_tps=reported,stable_tpot_ms=criterion,stable_vs_total_pct=pct(reported,total),
            proposed=proposed,accepted=accepted,acceptance=a,expected_commit=1+CONFIG['mtp']*a,
            effective_decode_clients=effective,fill=effective/b,mean_ttft_ms=mean(f-s for s,f,e in times),
            log_intervals=len(middle),middle_d_min=min(rates),middle_d_max=max(rates),
            running_at_print=b,waiting_at_print=0,blocks_per_active_min=min(observed_blocks),
            blocks_per_active_max=max(observed_blocks),stable_d_counter=None)
    return out


def history():
    """Only 1152 MXFP8 non-profiled benchmarks with the same workload and exact counts."""
    rows=[]
    for v in read(PREV/'server_runs.csv'):
        if v['kv_dtype']!='mxfp8' or int(v['block_tokens'])!=1152:
            continue
        size=int(v['length'])
        tag,=[k for k,x in LENGTH.items() if x==size]
        case_id = v['path'].split('_')[-1]
        group = v['path'].rsplit('/',1)[0]
        b = int(v['clients'])
        assert int(v['requests'])==4*b and int(v['server_tokens'])==4*b*OUTPUT
        assert int(v['full_draft_k'])==2 and float(v['d_hits'])==0 and float(v['p_hit_pct'])>90
        fill=float(v['client_decode_mean'])/b
        tpot=float(v['client_all_tpot_ms'])
        a=float(v['full_accept_pct'])/100
        actual=float(v['full_tps'])
        assert math.isclose(fill*b*1000*CYCLE/tpot,actual,rel_tol=1e-7)
        rows.append(dict(case=tag,id=case_id,group=group,clients=b,acceptance=a,
            total_tpot_ms=tpot,fill=fill,total_tps=actual,equivalent_cycle_ms=tpot*(1+2*a)))
    assert len(rows)==34 and len({v['group'] for v in rows})==5
    return rows


def reference_curves():
    # Only raw CPU graph costs. Do not import the 1536 step factors, 111->112
    # padding assumption, monitored capacity or acceptance used for 4.2.
    observations=defaultdict(dict)
    for name in ['raw1','raw2','raw3','raw4']:
        base=V4/name
        for path in sorted(base.glob('*.jsonl')):
            for line in path.read_text().splitlines():
                v=json.loads(line)
                if (v['model'],v['hw'],v['tp'],v['dp'],v['pp'])!=('Q4','A5',1,1,1) or v['case'] not in ('D1','D2'):
                    continue
                tag={'D1':'D16','D2':'D128'}[v['case']]
                assert v['memory']['block_size']==1152 and v['mtp']==2 and v['query']==3
                assert v['device']=='ATLAS_950_486T_96G' and v['left_gib']>=0
                index=v['history']+v['query']-LENGTH[tag]
                p=observations[tag,v['b']]
                sample=(v['step_ms'],v['left_gib'])
                if index in p:
                    assert p[index]==sample
                p[index]=sample
    curves=defaultdict(dict)
    for (tag,b),p in observations.items():
        assert set(p)=={0,512,1023}
        ms=(p[0][0]+4*p[512][0]+p[1023][0])/6
        curves[tag][b]=(ms,min(x[1] for x in p.values()))
    return curves


def fill_from_history(rows):
    groups=defaultdict(list)
    for v in rows:
        groups[v['group']].append(v['fill'])
    # A campaign with many repeats should not dominate a different deployment.
    return median(median(vals) for vals in groups.values())


def empirical_prior(rows):
    """Slope sensitivity and transfer check; never fit to the target run here."""
    batches=defaultdict(list)
    for r in rows:
        batches[r['clients']].append(r['equivalent_cycle_ms'])
    x=list(batches)
    y=[median(batches[b]) for b in x]
    mx,my=mean(x),mean(y)
    slope=sum((u-mx)*(v-my) for u,v in zip(x,y))/sum((u-mx)**2 for u in x)
    assert slope>0
    return my-slope*mx,slope


def forecast(b, tpot, fill):
    # TPS includes one first token per request. TPOT excludes it.
    return 1000*b*fill*CYCLE/tpot


def transfer(targets,hist):
    # Separate historical pool at a different deployment. Fit the two campaigns
    # with multiple load levels; hold out C8 HC, TGR-A/B and the actual #11 runs.
    checks=[]
    for tag,t in targets.items():
        sample=[x for x in hist if x['case']==tag]
        train=[x for x in sample if x['group'].startswith(('q4-slo-','q4-kv-ab-'))]
        test=[x for x in sample if x not in train]
        offset,slope=empirical_prior(train)
        util=fill_from_history(train)
        for row in test+[dict(t,id='#11',group='original')]:
            b=row['clients']
            tp=(offset+slope*b)/(1+2*row['acceptance'])
            pred=forecast(b,tp,util)
            checks.append(dict(case=tag,id=row['id'],group=row['group'],clients=b,
                train_count=len(train),train_points=len({x['clients'] for x in train}),
                intercept=offset,slope=slope,known_acceptance=row['acceptance'],
                predicted_tpot_ms=tp,observed_tpot_ms=row['total_tpot_ms'],historical_fill=util,
                predicted_total=pred,observed_total=row['total_tps'],error_pct=pct(pred,row['total_tps'])))
    return checks


def compare(targets,hist):
    rows=[]
    for tag,t in targets.items():
        c={'D16':'D1','D128':'D2'}[tag]
        b=t['clients']
        old,=[v for v in read(PREV/'decode.csv') if v['model']=='Q4' and v['hw']=='A5' and
              v['case']==c and v['mode']=='fit' and int(v['active'])==b and v['reference']=='True']
        old_tps=float(old['tps'])
        changed=b*1000*t['expected_commit']/float(old['step_ms'])
        service=forecast(b,t['total_tpot_ms'],fill_from_history([r for r in hist if r['case']==tag]))
        rows.append(dict(case=tag,clients=b,actual_total=t['total_tps'],old_full_load_tps=old_tps,
            old_gap_pct=pct(old_tps,t['total_tps']),old_step_ms=float(old['step_ms']),
            old_acceptance=(float(old['commit'])-1)/2,actual_acceptance=t['acceptance'],
            old_step_new_acceptance_full_load=changed,changed_gap_pct=pct(changed,t['total_tps']),
            new_tpot_old_step_ms=float(old['step_ms'])/t['expected_commit'],
            full_tpot_ms=t['total_tpot_ms'],conditional_total_1152=service,
            conditional_gap_pct=pct(service,t['total_tps'])))
    return rows


def pool_config():
    assert CONFIG['block_tokens']==1152 and CONFIG['mtp']==2 and CONFIG['output']==1024
    assert CONFIG['kv_dtype']=='mxfp8' and CONFIG['rr']==0
    slab=runpy.run_path(str(SLAB))['compute_qwen4_slab_pool'](
        model='qwen4',kv_format='c8',tp=1,pp=1,num_mtp_tokens=2)
    assert slab['block_size']==CONFIG['block_tokens'] and slab['num_mamba_groups']==3
    # TP1, no D prefix reuse, no ReplaySSM. Three GDN groups and one
    # PLE group each need current + MTP2, and the raw ring uses one.
    # Keep the old slab recipe (+14) separately as a sensitivity.
    blocks=CONFIG['pool_blocks']-CONFIG['reserved_null']
    pools={}
    for tag,length in LENGTH.items():
        pages=math.ceil((length+OUTPUT)/CONFIG['block_tokens'])
        extra=(slab['num_mamba_groups']+1)*(1+CONFIG['mtp'])+1
        legacy=slab['num_mamba_groups']+11
        assert slab['max_conc_'+tag[1:]+'k']==slab['num_blocks']//(pages+legacy)
        pools[tag]=dict(total_blocks=CONFIG['pool_blocks'],usable=blocks,context_pages=pages,
            extra=extra,reserved_per_req=pages+extra,cap=blocks//(pages+extra),
            legacy_cap=blocks//(pages+legacy),legacy_reserved_per_req=pages+legacy,
            initial_blocks_per_req=math.ceil(length/CONFIG['block_tokens'])+extra)
    return pools


def evaluate(targets, hist, curves, previous_checks):
    rows=[]
    for tag, t in targets.items():
        original=t['clients']
        y=t['expected_commit']
        pool=pool_config()[tag]
        graph=curves[tag]
        ref_fill=fill_from_history([r for r in hist if r['case']==tag])
        slope=next(x['slope'] for x in previous_checks if x['case']==tag)
        # Shape sensitivity, normalized at the same reference load in each
        # scenario. The actual capture buckets of the #11 run are unknown.
        policies=['native_ratio','local_slope','bucket8','shared_token_grid']
        if tag=='D16':
            policies.append('bucket16')
        for policy in policies:
            width=int(policy[6:]) if policy.startswith('bucket') else 1
            def slots(n):
                if policy=='shared_token_grid':
                    shared=[1,2,4,*range(8,256,8),*range(256,513,16)]
                    return min(math.ceil(s/3) for s in shared if math.ceil(s/3)>=n)
                return math.ceil(n/width)*width
            ref=graph[slots(original)][0]
            # Focus on high concurrency, near or above the observed range.
            for b in range(64 if tag=='D16' else 18, pool['cap']+2):
                slots_b=slots(b)
                raw,free=graph[slots_b]
                correction=raw/ref
                if policy=='local_slope':
                    correction=1+slope*(b-original)/(t['total_tpot_ms']*y)
                assert correction>0
                tp=t['total_tpot_ms']*correction
                tp_gate=t['stable_tpot_ms']*correction
                active_rate=1000*b/tp
                margin=pool['usable']-pool['reserved_per_req']*b
                client_rate=forecast(b,tp,t['fill'])
                rows.append(dict(case=tag,policy=policy,clients=b,at_anchor=b==original,
                    graph_slots_assumed=slots_b,raw_step_ms=raw,graph_left_gib=free,
                    acceptance=t['acceptance'],step_equivalent_ms=tp*y,
                    tpot_total_ms=tp,tpot_gate_ms=tp_gate,all_active_proxy=active_rate,
                    forecast_total_local_fill=client_rate,
                    forecast_total_historical_fill=forecast(b,tp,ref_fill),
                    block_budget=pool['usable'],free_blocks=margin,
                    memory_ok=margin>=0 and free>=0,legacy_memory_ok=b<=pool['legacy_cap'],
                    pass20=margin>=0 and free>=0 and tp_gate<20,
                    min_acceptance_for_gate20=(tp_gate*y/20-1)/2))
                if b==original:
                    # Identity for in-sample replay, NOT a validation error.
                    assert math.isclose(client_rate,t['total_tps'],rel_tol=1e-8)
    bounds=[]
    for tag,policy in sorted({(r['case'],r['policy']) for r in rows}):
        group=[r for r in rows if (r['case'],r['policy'])==(tag,policy)]
        for gate,lim in [('tpot_gate_ms',20),('tpot_total_ms',20),('tpot_gate_ms',50)]:
            passed=[r for r in group if r['memory_ok'] and r[gate]<lim]
            best=max(passed,key=lambda r:r['forecast_total_local_fill'])
            conservative=max((r for r in passed if r['legacy_memory_ok']),
                             key=lambda r:r['forecast_total_local_fill'])
            last=max(r['clients'] for r in passed)
            next_row,=[r for r in group if r['clients']==last+1]
            assert not next_row['memory_ok'] or next_row[gate]>=lim
            bounds.append(dict(case=tag,policy=policy,gate=gate,limit_ms=lim,clients=best['clients'],
                gate_ms=best[gate],all_active_proxy=best['all_active_proxy'],
                local_fill_total=best['forecast_total_local_fill'],
                historical_fill_total=best['forecast_total_historical_fill'],
                free_blocks=best['free_blocks'],max_pass=last,next_clients=last+1,next_gate_ms=next_row[gate],
                bound='KV' if not next_row['memory_ok'] else 'TPOT',
                legacy_best_b=conservative['clients'],legacy_best_total=conservative['forecast_total_local_fill']))
    return rows,bounds


def prediction_check(targets,hist):
    # Split by order, not by completion time or stable membership. The halves
    # overlap in time, so this is a within-run check, not two independent runs.
    req=read(SOURCE/'requests.csv')
    scores=[]
    for tag,t in targets.items():
        rows=[r for r in req if r['case']==tag]
        fill=fill_from_history([r for r in hist if r['case']==tag])
        def tpot(parts):
            return mean((float(r['end_ms'])-float(r['first_token_ms']))/(OUTPUT-1) for r in parts)
        mid=len(rows)//2
        train=tpot(rows[:mid])
        test=tpot(rows[mid:])
        pred=forecast(t['clients'],train,fill)
        scores.append(dict(case=tag,train_n=mid,holdout_n=len(rows)-mid,
            tp_first_ms=train,tp_last_ms=test,first_vs_last_pct=pct(train,test),
            historical_fill=fill,first_half_based_total=pred,observed_total=t['total_tps'],
            total_gap_pct=pct(pred,t['total_tps'])))
    return scores


def check_shape(hist,curves):
    """No #11 data. Use the most repeated historical D16 load to predict every other load."""
    group=[v for v in hist if v['case']=='D16' and v['group'].startswith('q4-slo-')]
    train=[v for v in group if v['clients']==102]
    assert len(train)==7 and len(group)==16
    ref=median(v['equivalent_cycle_ms'] for v in train)
    fill=median(v['fill'] for v in train)
    graph=curves['D16']
    result=[]
    for r in group:
        b=r['clients']
        if b==102:
            continue
        y=1+2*r['acceptance']
        tp=ref*graph[b][0]/graph[102][0]/y
        pred=forecast(b,tp,fill)
        result.append(dict(id=r['id'],train_b=102,heldout_b=b,known_acceptance=r['acceptance'],
            predicted_tpot_ms=tp,actual_total_tpot_ms=r['total_tpot_ms'],
            tpot_gap_ms=tp-r['total_tpot_ms'],predicted_total=pred,actual_total=r['total_tps'],
            error_pct=pct(pred,r['total_tps'])))
    return result


def run(out):
    if out.exists():
        raise FileExistsError(out)
    targets,hist,curves=audit(),history(),reference_curves()
    checks=transfer(targets,hist)
    base=compare(targets,hist)
    estimates,bounds=evaluate(targets,hist,curves,checks)
    # A5 D-only output. Do not silently mix the old optimization targets or
    # 1536 profiling latencies into this estimate.
    report=[]
    for tag,t in targets.items():
        b,=[r for r in bounds if r['case']==tag and r['policy']=='native_ratio'
            and r['gate']=='tpot_gate_ms' and r['limit_ms']==20]
        prev,=[r for r in base if r['case']==tag]
        report.append({'输入':tag[1:]+'K','原压测并发':t['clients'],'实测全程TPS':t['total_tps'],
            '4.3同档满载估算':prev['old_full_load_tps'],'旧估算相对全程差值%':prev['old_gap_pct'],
            'MTP2采信%':100*t['acceptance'],'全程平均TPOT毫秒':t['total_tpot_ms'],
            '入选请求平均TPOT毫秒':t['stable_tpot_ms'],'历史占用比例重放TPS':prev['conditional_total_1152'],
            'D日志中段最低TPS':t['middle_d_min'],'D日志中段最高TPS':t['middle_d_max'],
            '20ms候选并发':b['clients'],'候选TPOT毫秒':b['gate_ms'],
            '沿用原轮占用比例候选全程TPS':b['local_fill_total'],
            '沿用历史占用比例候选全程TPS':b['historical_fill_total'],
            '下一档并发':b['next_clients'],'限制':b['bound']})
    artifacts={'review':report,'measured':list(targets.values()),'old_comparison':base,
               'history1152':hist,'transfer':checks,'split':prediction_check(targets,hist),
               'limits':bounds,'curves':estimates,'heldout_loads':check_shape(hist,curves)}
    out.mkdir()
    for name,rows in artifacts.items():
        save(out,name,rows)
    files=[Path(__file__),SLAB,PREV/'decode.csv',PREV/'server_runs.csv',
           *SOURCE.glob('*.csv'),SOURCE/'run.json',*V4.glob('raw[1-4]/*.jsonl')]
    with (out/'audit.json').open('x') as f:
        json.dump(dict(version='4.4',pool=pool_config(),hardware=CONFIG,history_runs=len(hist),
          profile_fitted=False,stable_tps_fitted=False,
          shape='1152 native, 486T, weights 1:4:1 at output offsets 0/512/1023, fixed acceptance per input',
          sha256={str(p.relative_to(ROOT.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}),
          f,indent=2,allow_nan=False)
    print('Verified 552 requests, 14 intervals,',len(hist),'historical 1152 runs,',len(estimates),'scenarios.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    run(parser.parse_args().out)
