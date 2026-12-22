"""Qwen3.8-Flash-Next four-card pure P. Python 3.9+; no live inference.

Service is fitted independently for each historical run. PP stages pipeline
requests within a lane, DP replicas accept interleaved requests. An effective
latency intercept can include scheduling/cache work outside the device and
must not be interpreted as a count of PP stages. Separate graph transfer is
scaled only at 16K within each platform; rank excerpts are diagnostics.
"""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = ROOT/'rerun4_2/results'
SERVICE = ROOT/'service-3.1'
MODEL = 'Qwen3.8-Flash-Next'
TOPOLOGY = {'A3':(2,4,1,2),'A5':(2,1,2,4)}
LENGTH = {'P1':16384,'P2':131072,'P3':131072}
CARDS = 4
SLO = {'P1':2000,'P2':15000,'P3':7000}


def _read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def _save(out,stem,rows):
    with (out/f'p_{stem}.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w = csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:round(v,9) if isinstance(v,float) else v for k,v in r.items()})


def inputs():
    """Pin 0.35.0rc raw reports. Never infer total input from target length."""
    raw = _read(ROOT/'service/service_benchmark.csv')
    hot = _read(SERVICE/'source/p3_benchmark.csv')
    summary = _read(SERVICE/'results/summary20.csv')
    cases = {}
    for hw,(tp,pp,dp,ep) in TOPOLOGY.items():
        topology = f'TP{tp}/PP{pp}/DP{dp}/EP{ep}'
        for tag,target in LENGTH.items():
            s, = [r for r in summary if (r['model'],r['platform'],r['case'])==('Q38',hw,tag)]
            assert s['version']=='0.35.0rc' and s['window']=='total' and s['latency_type']=='TTFT'
            assert topology==s['topology'] and int(s['cards_inferred'])==CARDS
            assert int(s['limit_ms'])==SLO[tag] and int(s['prefix_target_pct'])==(90 if tag=='P3' else 0)
            source,case,version = ((hot,'P3','version_label') if tag=='P3' else
                                    (raw,'P16' if tag=='P1' else 'P128','version'))
            r, = [x for x in source if (x['model'],x['platform'],x['case'],x[version])==
                  (MODEL,hw,case,s['version'])]
            assert tuple(int(r[k]) for k in ('tp','pp','dp','ep'))==(tp,pp,dp,ep)
            assert r['window']=='total' and int(r['output_len'])==1 and int(r['input_target'])==target
            assert int(r['failed'])==int(s['failed'])==0
            assert not s['actual_hit_pct'] and not r['actual_hit_pct']
            n,clients,tok = int(r['success']),int(r['client_max_concurrency']),int(r['input_tokens'])
            duration,rr,mean = float(r['duration_s']),float(r['rr_reported']),float(r['avg_ttft_ms'])
            p90 = float(r['p90_ttft_ms']) if tag=='P3' else None
            assert n==int(s['success'])==clients*4 and n%dp==0 and clients==int(s['clients'])
            assert tok==int(s['tokens']) and float(s['seconds'])==duration
            assert rr==float(s['rr']) and mean==float(s['mean_ms'])
            assert abs(tok/duration/CARDS-float(s['tps_card']))<.001
            cases[hw,tag]=dict(hw=hw,case=tag,cards=CARDS,topology=topology,pp=pp,dp=dp,
                gate_ms=SLO[tag],clients=clients,n=n,rr=rr,tokens=tok,tokens_per_req=tok/n,
                observed_qps=n/duration,observed_tps=tok/duration/CARDS,
                observed_mean_ms=mean,observed_p90_ms=p90,observed_duration_ms=1000*duration,
                observed_inflight=float(s['mean_concurrency']))
    return cases


def fit(o,use_tail=False):
    """Fit a regular-spacing ramp only in the non-blocking, positive-slope regime.

    With N a multiple of DP, each lane has m=N/DP customers and spacing DP*a.
    Total elapsed = (N-1)*a + L + (m-1)*(p-DP*a).
    Mean TTFT = L + (m-1)*(p-DP*a)/2. For empirical linear interpolation of
    duplicated DP latencies, compute the P90 rank on all N positions.
    """
    n,dp = o['n'],o['dp']
    assert n%dp==0
    k=n//dp-1
    a=1000/o['rr']
    mean=o['observed_mean_ms']
    if use_tail:
        if o['observed_p90_ms'] is None:
            raise ValueError('No P90 for this run')
        q=_p90([i//dp for i in range(n)])
        growth=(o['observed_p90_ms']-mean)/(q-k/2)
    else:
        last=o['observed_duration_ms']-(n-1)*a
        growth=2*(last-mean)/k
    lag=mean-k*growth/2
    period=dp*a+growth
    if growth<=0 or lag<period or lag+growth*k>=a*o['clients']:
        raise ValueError('Cannot identify a free-slot arrival ramp')
    return lag,period


def _p90(x):
    y=sorted(x)
    t=.9*(len(y)-1)
    i=int(t)
    return y[i]+(y[i+1]-y[i])*(t-i)


def replay(o,lag,period,rr=None,mult=1,trace=None,spacing_factor=1.):
    """Even RR through the group, cyclic DP assignment, one output token."""
    n,dp=o['n']*mult,o['dp']
    rr=o['rr'] if rr is None else rr
    a=1000/rr*spacing_factor if rr>0 else 0
    assert lag>=period>0 and rr>=0 and a>=0 and n%dp==0
    ends,latencies=[],[]
    ready=[0.]*dp
    for i in range(n):
        lane=i%dp
        send=max(a*i,ends[i-o['clients']] if i>=o['clients'] else 0.)
        start=max(ready[lane],send)
        ready[lane]=start+period
        end=start+lag
        if ends:
            assert end>=ends[-1]-1e-6
        ends.append(end)
        latencies.append(end-send)
        if trace is not None:
            trace.append(dict(hw=o['hw'],case=o['case'],index=i+1,lane=lane,
                              arrival_ms=send,service_ms=start,first_ms=end,ttft_ms=end-send))
    mean=fmean(latencies)
    qps=n*1000/ends[-1]
    continuous=dp*1000/period
    return dict(n_run=n,offered_rr=rr,lag_ms=lag,period_per_dp_ms=period,
                service_qps=continuous,service_tps=continuous*o['tokens_per_req']/CARDS,
                replay_elapsed_ms=ends[-1],replay_qps=qps,replay_tps=qps*o['tokens_per_req']/CARDS,
                replay_mean_ms=mean,replay_p90_ms=_p90(latencies),
                replay_inflight=n*mean/ends[-1],passed=mean<o['gate_ms'])


def bracket(o,lag,period):
    """Deterministic finite-run boundary. The RR at this boundary is not sustained QPS."""
    def trial(x):
        return replay(o,lag,period,rr=x)
    lo,hi=0.,2*o['rr']
    assert lag<o['gate_ms'] and not trial(hi)['passed']
    for _ in range(30):
        rr=(lo+hi)/2
        if trial(rr)['passed']:
            lo=rr
        else:
            hi=rr
    left,right=trial(lo),trial(hi)
    assert left['passed'] and not right['passed'] and 0<hi-lo<1e-6
    return left,right


def graphs(cases):
    """Read archived per-stage sums; never multiply times by TP or sum replicated lanes."""
    graph={}
    for r in _read(BASE/'prefill.csv'):
        if r['model']!='Q38' or r['reference']!='True' or r['mode']!='native':
            continue
        h,k,c=r['hw'],r['case'],int(r['chunk'])
        assert tuple(int(r[x]) for x in ('tp','pp','dp','ep'))==TOPOLOGY[h]
        assert (h,k,c) not in graph and r['feasible']=='True' and int(r['cards'])==CARDS
        stages=json.loads(r['stage_totals_ms'])
        o=cases[h,k]
        assert len(stages)==o['pp'] and abs(max(stages)-float(r['period_ms']))<1e-6
        assert abs(sum(stages)-float(r['latency_ms']))<1e-6
        assert math.isclose(float(r['tps']),LENGTH[k]*o['dp']*1000/max(stages)/CARDS,rel_tol=1e-8)
        graph[h,k,c]=dict(stages=stages,serial_ms=sum(stages),period_ms=max(stages),
                      pipelined_ms=float(r['chunk_pipeline_ms']),hit=int(r['hit_tokens']),
                      new=int(r['actual_new_tokens']),left_gib=float(r['left_gib']))
    assert len(graph)==12
    captures=_read(SERVICE/'source/p3_q38_capture.csv')
    for h in TOPOLOGY:
        r,=[x for x in captures if x['platform'].startswith(h)]
        g=graph[h,'P3',8192]
        assert int(r['hit_tokens'])==g['hit']
        assert int(r['hit_denominator'])-g['hit']==int(r['active_query_sum'])
        assert int(r['formal_requests'])==1 and int(r['concurrency'])==1
        assert g['new']==LENGTH['P3']-g['hit']
        # A3 capture covers 131122 prefix-query tokens vs 131072 modeled.
        g.update(single_capture_hit_pct=float(r['actual_hit_pct']),
                 single_capture_new=int(r['active_query_sum']),capture_chunks=r['active_query_by_step'])
    return graph


# De-identified extraction from q38-a5-2.tar.gz.
# No token IDs, URLs, timestamps or raw records. verify_archive can independently
# reconstruct these values from the local archive. One interval per rank per step.
ARCHIVE_SHA = '8cccfb0263512269502722c5b1c3d7bf2495b2270df482896904e110c2022405'
A5_SHAPES = {
    ('P1',0):([8192,8191,8192,8192,8192,8192,8192],[64,128,64,129,65,129,65]),
    ('P1',1):([8192,8192,8192,8190,8192,8191,8192],[64,129,65,128,64,128,64]),
    ('P2',0):([8192]*6,[577,641,705,769,833,897]),
    ('P2',1):([8192]*6,[257,321,385,449,513,577])}
A5_INTERVALS = {
    ('P1',0,0):[391.338072,414.315346,391.588948,422.688720,391.230089,412.869713],
    ('P1',0,1):[391.339019,414.318557,391.591829,422.688562,391.233942,412.871054],
    ('P1',1,0):[391.333971,414.320799,391.590202,422.690671,391.229628,412.870843],
    ('P1',1,1):[391.336335,414.321630,391.591099,422.686351,391.235314,412.868170],
    ('P2',0,0):[455.849877,461.567656,466.010724,473.429327,479.842923],
    ('P2',0,1):[455.857211,461.567273,466.013975,473.432735,479.846104],
    ('P2',1,0):[455.853238,461.568615,466.011735,473.431654,479.844922],
    ('P2',1,1):[455.856044,461.565610,466.012685,473.431524,479.845946]}


def verify_archive(path):
    import hashlib
    import io
    import re
    import tarfile
    from decimal import Decimal
    checksum=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024**2),b''):
            checksum.update(block)
    assert checksum.hexdigest()==ARCHIVE_SHA
    seen=set()
    with tarfile.open(path,'r|gz') as t:
        for member in t:
            z=re.search(r'/P/(16384|131072)/dp([01])_pp0_tp([01])_.*/kernel_details.csv$',member.name)
            if not z:
                continue
            case='P1' if z[1]=='16384' else 'P2'
            dp,tp=int(z[2]),int(z[3])
            slot=(case,dp,tp)
            assert slot not in seen
            times,attn=[],[]
            with io.StringIO(t.extractfile(member).read().decode('utf-8-sig')) as f:
                for r in csv.DictReader(f):
                    if r['Type']=='_ple_ngram_ids_kernel':
                        times.append(Decimal(r['Start Time(us)']))
                    if r['Type']=='GenericBlockSparseAttention':
                        shape=r['Input Shapes'].strip('"').split(';')
                        attn.append((int(shape[0].split(',')[0]),int(shape[1].split(',')[0])))
            assert len(attn)==13*len(times)
            assert attn[::13]==list(zip(*A5_SHAPES[case,dp]))
            assert [float((b-a)/1000) for a,b in zip(times,times[1:])]==A5_INTERVALS[slot]
            seen.add(slot)
    assert seen==set(A5_INTERVALS)


def capture_rows():
    """DP0/DP1 supply nonduplicated query counts; never sum 4 rank intervals."""
    rows=[]
    for case in ('P1','P2'):
        slots=[A5_INTERVALS[case,dp,tp] for dp in range(2) for tp in range(2)]
        for i,t in enumerate(zip(*slots)):
            q0,v0=A5_SHAPES[case,0]
            q1,v1=A5_SHAPES[case,1]
            assert max(t)-min(t)<.1 and min(q0[i],q1[i])>=8190
            rows.append(dict(case=case,step=i+1,dp0_query=q0[i],dp1_query=q1[i],
                             dp0_kv_pages=v0[i],dp1_kv_pages=v1[i],interval_ms=max(t),
                             dp0_tp0=t[0],dp0_tp1=t[1],dp1_tp0=t[2],dp1_tp1=t[3],
                             tps_if_repeated=(q0[i]+q1[i])*1000/max(t)/CARDS))
    assert len(rows)==11
    return rows


def rank_checks():
    """Independent diagnostics. Main-model fragments do not measure serving."""
    rows=[]
    for file,hw in [('q38_a3_main_partial_rank','A3'),('q38_a5_main_rank','A5'),
                    ('q38_a5_p16_8k_rank','A5'),('q38_a5_p16_8k_issue8_rank','A5')]:
        raw=_read(ROOT/'q38_ranks'/(file+'.csv'))
        for case in sorted({r['case'] for r in raw if r['case'].startswith('P')}):
            g=[r for r in raw if r['case']==case]
            slow=max(float(r['span_ms']) for r in g)
            q=sum(int(r['local_graph_tokens']) for r in g
                  if r['tp']=='0' and r['pp']=='0' and r['role']!='pad')
            prior=max(int(r['prefill_prior_ctx'] or 0) for r in g)
            rows.append(dict(hw=hw,source=file,case=case,prior=prior,seen_ranks=len(g),
                             useful_query=q,span_ms=slow,
                             tps_if_repeated=q*1000/slow/CARDS,
                             coverage=('PP0 TP0 only' if case=='P128' else 'TP0 of each PP') if hw=='A3'
                             else ('one DP padded' if any(r['role']=='pad' for r in g) else 'two active DP')))
    return rows


def _attention_proxy(h,k,shape,profiles,ranks):
    """Stress only. Vary the context-sensitive slowdown of a 16K-equivalent token.

    A3 uses PP0 same-rank windows. A5 uses the relative cycles of a separate
    capture, testing both mean and maximum KV-page load across DP lanes.
    This replaces, not multiplies, the native graph length ratio.
    """
    def query_rate(rows):
        return sum(r['dp0_query']+r['dp1_query'] for r in rows)/sum(r['interval_ms'] for r in rows)
    if h=='A5':
        small,big=([r for r in profiles if r['case']==name] for name in ('P1','P2'))
        trend=query_rate(small)/query_rate(big)
        def ratio(reduce):
            def context(rows):
                return fmean(reduce((r['dp0_kv_pages'],r['dp1_kv_pages']))*128 for r in rows)
            target=shape['hit']+shape['new']/2+4096
            return 1+(trend-1)*(target-context(small))/(context(big)-context(small))
        if k=='P1':
            return 1.,1.
        return ratio(fmean),ratio(max)
    a,b = [next(r for r in ranks if r['hw']=='A3' and r['case']==case)
           for case in ('P16','P128')]
    assert a['span_ms']==max(float(r['span_ms']) for r in _read(ROOT/'q38_ranks/q38_a3_main_partial_rank.csv')
                             if r['case']=='P16' and r['pp']=='0')
    trend=(b['span_ms']/b['useful_query'])/(a['span_ms']/a['useful_query'])
    if k=='P1':
        return 1.,1.
    target=shape['hit']+shape['new']/2
    return 1+(trend-1)*(target-8192)/(b['prior']+b['useful_query']/2-8192),trend


def project(o,shape,reference,p16_period,profile,ranks):
    h,k=o['hw'],o['case']
    scale=p16_period/reference['period_ms']
    tp=shape['period_ms']*scale
    device_tps=1000*o['dp']*o['tokens_per_req']/CARDS/tp
    service_lag,service_period=fit(o)
    # PP0...PP3 can overlap both consecutive requests and parts of one
    # request. A lag below the serialized sum need not violate the graph.
    piped=shape['pipelined_ms']*scale
    serial=shape['serial_ms']*scale
    trend,alt=_attention_proxy(h,k,shape,profile,ranks)
    def sensitivity(slope):
        estimate=p16_period*shape['new']/reference['new']*slope
        return 1000*o['dp']*o['tokens_per_req']/CARDS/estimate
    return dict(hw=h,case=k,cards=CARDS,scale_at_p16=scale,
                native_period_ms=shape['period_ms'],period_per_dp_ms=tp,
                device_tps=device_tps,device_new_tps=(1000*o['dp']*shape['new']/CARDS/tp
                                                     if k=='P3' else device_tps),
                graph_stages_ms=json.dumps([round(t*scale,6) for t in shape['stages']]),
                assumed_hit=shape['hit'],assumed_new=shape['new'],
                left_gib=shape['left_gib'],serial_ms=serial,best_chunk_pipeline_ms=piped,
                effective_lag_ms=service_lag,effective_period_ms=service_period,
                lag_below_pipeline=service_lag<piped-1e-6,lag_above_serial=service_lag>serial+1e-6,
                device_below_measured=device_tps<o['observed_tps'],
                needed_capacity_fraction=tp/service_period,
                active_dp_equivalent=tp/service_period*o['dp'],
                if_one_dp_active_tps=device_tps/o['dp'],
                profile_slope_per_token=trend,profile_sensitivity_tps=sensitivity(trend),
                sensitivity_below_measured=sensitivity(trend)<o['observed_tps'],
                profile_alt_sensitivity_tps=sensitivity(alt),
                **{x:shape[x] for x in ('single_capture_hit_pct','single_capture_new','capture_chunks')
                   if x in shape})


def historical(o,lag,period):
    """Transfer warm 0.35.0rc calibration to other versions without retuning."""
    rows=[]
    for r in _read(SERVICE/'source/p3_benchmark.csv'):
        if r['model']!=MODEL or r['platform']!=o['hw'] or r['version_label']=='0.35.0rc':
            continue
        assert tuple(int(r[x]) for x in ('tp','pp','dp','ep'))==TOPOLOGY[o['hw']]
        n=int(r['success'])
        assert n%o['dp']==0 and int(r['failed'])==0
        case=dict(o,n=n,clients=int(r['client_max_concurrency']),rr=float(r['rr_reported']),
                  tokens_per_req=int(r['input_tokens'])/n)
        z=replay(case,lag,period)
        actual=int(r['input_tokens'])/float(r['duration_s'])/CARDS
        rows.append(dict(hw=o['hw'],case='P3',version=r['version_label'],**z,
                         measured_tps=actual,tps_error_pct=100*(z['replay_tps']/actual-1),
                         measured_mean_ms=float(r['avg_ttft_ms']),
                         mean_error_ms=z['replay_mean_ms']-float(r['avg_ttft_ms'])))
    return rows


def run(out):
    out=Path(out)
    cases=inputs()
    graph=graphs(cases)
    profile=capture_rows()
    ranks=rank_checks()
    summaries,devices,sweeps,traces,extras,older=[],[],[],[],[],[]
    for (h,k),o in cases.items():
        lag,p=fit(o)
        z=replay(o,lag,p,trace=traces)
        assert abs(z['replay_mean_ms']-o['observed_mean_ms'])<1e-6
        assert abs(z['replay_tps']-o['observed_tps'])<1e-5
        low,high=bracket(o,lag,p)
        for label,test in [('anchor',z),('unthrottled',replay(o,lag,p,rr=0)),
                           ('at_ceiling',replay(o,lag,p,rr=z['service_qps'])),
                           ('last_pass',low),('first_fail',high),
                           ('twice_requests',replay(o,lag,p,mult=2)),
                           ('period_1pct_faster',replay(o,lag,p*.99)),
                           ('period_1pct_slower',replay(o,lag,p*1.01))]:
            sweeps.append(dict(hw=h,case=k,scenario=label,**test))
        for chunk in (4096,8192):
            ref=graph[h,'P1',8192]
            proj=project(o,graph[h,k,chunk],ref,fit(cases[h,'P1'])[1],profile,ranks)
            devices.append(dict(chunk=chunk,**proj))
        assert chunk==8192
        if k=='P3':
            tail=replay(o,*fit(o,True))
            assert abs(tail['replay_p90_ms']-o['observed_p90_ms'])<1e-5
            extras.append(dict(hw=h,case=k,check='mean_p90_fit',**tail,
                               heldout_tps=o['observed_tps'],
                               error_pct=100*(tail['replay_tps']/o['observed_tps']-1)))
            older.extend(historical(o,lag,p))
        # Local identifiability: an unobserved, longer dispatch gap may
        # eliminate positive queue growth. Never force a negative interval.
        limit_rr=(o['n']-1)*1000/(o['observed_duration_ms']-o['observed_mean_ms'])
        slope_slack_pct=100*(o['rr']/limit_rr-1)
        summaries.append(dict(**o,**z,service_interval_group_ms=p/o['dp'],
            rr_pass=low['offered_rr'],rr_fail=high['offered_rr'],
            pass_tps=low['replay_tps'],pass_qps=low['replay_qps'],
            pass_mean_ms=low['replay_mean_ms'],fail_mean_ms=high['replay_mean_ms'],
            max_spacing_increase_pct=slope_slack_pct,
            twice_requests_mean_ms=replay(o,lag,p,mult=2)['replay_mean_ms'],
            device_tps=proj['device_tps'],device_new_tps=proj['device_new_tps'],
            device_method='P1_service_period_x_Q38_graph_ratio',
            device_below_measured=proj['device_below_measured'],
            profile_sensitivity_tps=proj['profile_sensitivity_tps'],
            assumed_hit=proj['assumed_hit'],assumed_new=proj['assumed_new'],
            service_new_tps=(z['service_qps']*proj['assumed_new']/CARDS
                             if k=='P3' else z['service_tps']),
            confidence='single_point_weak_slope' if slope_slack_pct<.1 else 'single_point_conditional',
            note=('16K 归一化基准，设备与服务未独立识别' if k=='P1' else
                  '热前缀命中来自单请求另一轮，非原服实测' if k=='P3' else
                  '主表设备估计由本机 16K 归一化迁移')))
    assert len(summaries)==6 and len(traces)==sum(x['n'] for x in cases.values())
    for stem,rows in [('summary',summaries),('device',devices),('rates',sweeps),
                      ('traces',traces),('p90_check',extras),('other_versions',older),
                      ('rank_windows',ranks),('a5_intervals',profile)]:
        _save(out,stem,rows)
    return summaries


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True,help='Create a fresh directory')
    parser.add_argument('--verify-archive',type=Path,help='Optional local A5 P capture')
    args=parser.parse_args()
    if args.verify_archive:
        verify_archive(args.verify_archive)
    args.out.mkdir(parents=True,exist_ok=False)
    for row in run(args.out):
        print(row['hw'],row['case'],round(row['service_tps']),round(row['device_tps']))
