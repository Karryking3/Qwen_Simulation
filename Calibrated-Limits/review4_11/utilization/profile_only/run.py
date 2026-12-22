"""Fixed workload test. No service-time fitting or layout search."""
import math
import sys
from pathlib import Path
from collections import Counter
from statistics import mean
from functools import lru_cache

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from build import ds, engine, gpu, wire, work, op_type, roof, fields, case, RESULT, CASES, text, aux

def cost(hw,peak,f,v,b):
    vec,bw=roof.PEAK[hw][2:]
    return max(f/(peak*1e6),v/(vec*1e6),b*1e6/(bw*2**40))

pool=[]
for i,r in enumerate(ds.read(HERE.parent/'data/pairs.csv'),2):
    if r['section']=='aux':
        continue
    z=cost(r['hw'],float(r['peak_tops']),*[float(r['measured_'+k]) for k in
        ('cube_flops','vector_ops','hbm_bytes')])
    pool.append((case(r),r['op'],r['section'],z,float(r['measured_us']),i))

def price(c,p):
    name=p['name']
    base=name.split('draft_')[-1]
    if p['section']=='aux':
        # Independent subkernel fits on raw buckets, no target fusion.
        sources=sorted(set('/'.join(aux._fit(c[0],c[1],op)[0][:2]) for op in p['kernels'].split('+')))
        return p['standalone_ms'],'aux_fit',','.join(sources)
    f,v,b,_=work(p)
    if p['section']=='attention':
        b=p['slow_bytes']/p['calls']
    elif base in ('GMM1','Shared_up'):
        n=p['rows']*p['n']
        if c[1]=='A5':
            b+=n*4 # unfused BF16 write and read
        elif base=='Shared_up':
            b+=n*3.5
    peak=op_type(c,p['section'],name,p.get('bits'))[1]
    z=cost(c[1],peak,f,v,b)
    def rank(item):
        src,op,sec,a,us,i=item
        return (op!=name,op!=base,src!=c,src[0]!=c[0],src[2]!=c[2],abs(math.log(z/a)),i)
    candidates=[x for x in pool if x[0][1]==c[1] and x[0][2][0]==c[2][0] and x[2]==p['section']]
    # Use same op before falling back to an analogous operator.
    near=[x for x in candidates if x[1] in (name,base)]
    src,op,_,a,us,i=min(near or candidates,key=rank)
    kind='proxy' if op!=name else 'local' if src==c else 'transfer'
    return us*z/a*p['calls']/1000,kind,str(i)

trace=[]
def stage(c,r,i,w):
    net=wire(r,i)
    totals=Counter()
    for p in gpu.operators(r,i):
        ms,kind,ref=price(c,p)
        totals[kind]+=ms
        trace.append(dict(**fields(c),stage=i,b=r['b'],query=r['query'],history=r['history'],
                          weight=w,op=p['name'],calls=p['calls'],basis=kind,pair_line_or_aux_source=ref,ms=ms))
    totals['tail']=sum(totals.values())*net['tail_ratio']
    totals['communication']=net['ep_ms']*(1-net['observed_ep_overlap'])+net['ep_draft_ms']+net['tp_ms']+net['pp_ms']
    totals['gap']=net['layers']*net['rank_gap']['target']
    return totals

def forecast(c,clients,n,rr,rate):
    k=engine.anchor(c)
    dp,pp,cards=k[5],k[4],ds.CARDS[c[0]]
    totals=Counter()
    if c[2][0]=='P':
        busy=[0.]*pp
        finish=busy.copy()
        for r in ds.p_groups(k)[0]:
            for i in range(pp):
                a=stage(c,r,i,1)
                totals.update(a)
                busy[i]+=sum(a.values())
                finish[i]=max(finish[i],finish[i-1] if i else 0)+sum(a.values())
        ready=[0.]*dp
        ends=[]
        waits=[]
        for i in range(n):
            sent=max(i*1000/rr,ends[i-clients] if i>=clients else 0)
            start=max(sent,ready[i%dp])
            ready[i%dp]=start+max(busy)
            ends.append(start+finish[-1])
            waits.append(ends[-1]-sent)
        scale=ds.model.LENGTH[c[2]]*1000/cards
        tps=n*scale/max(ends)
        ms=mean(waits)
        device=dp*scale/max(busy)
        limit=active=window=full=selected=None
    else:
        assert pp==1 and n==4*clients
        limit=ds.memory(k)['memory_dp']*dp
        active=min(limit,clients)
        @lru_cache(None)
        def step(batch):
            t=Counter()
            for r,w in gpu.shapes(k,batch):
                for key,val in stage(c,dict(r,acceptance=rate),0,w).items():
                    t[key]+=val*w
            return t
        totals=step(math.ceil(active/dp))
        ms=sum(totals.values())/(1+rate*ds.MTPS[c[1]])
        device=active*1000/ms/cards
        # Closed loop of identical requests. Each cohort completes together.
        starts=[0.]*clients
        ends=[]
        peaks=[0.]
        clock=0.
        while len(ends)<n:
            size=min(active,n-len(ends))
            clock+=1023*sum(step(math.ceil(size/dp)).values())/(1+rate*ds.MTPS[c[1]])
            ends.extend([clock]*size)
            starts.extend([clock]*min(size,n-len(starts)))
            if len(starts)-len(ends)==clients:
                peaks.append(clock)
        assert len(starts)==len(ends)==n and len(peaks)>=3
        full=n*1024*1000/clock/cards
        left,right=peaks[1],peaks[-1]
        window=right-left
        selected=sum(left<=x<=right for x in starts)
        tps=selected*1024*1000/window/cards
    return dict(layout=gpu.layout(k),cards=cards,clients=clients,n=n,rr=rr,rate=rate,
                resident_limit=limit,active=active,window_ms=window,selected=selected,full_tps=full,device_tps=device,
                gate_ms=ds.GATES[c[2]] if not rate else 20,predicted=tps,predicted_ms=ms,**{x+'_ms':totals[x] for x in
                ('local','transfer','proxy','aux_fit','communication','gap','tail')})

def run(out):
    raw=ds.read(RESULT/'calibration.csv')
    forecasts={}
    for r in raw:
        c=case(r)
        assert tuple(int(r[k]) for k in ('tp','pp','dp','ep'))==engine.anchor(c)[3:7]
        forecasts[c]=forecast(c,int(r['clients']),int(r['n']),float(r['rr']),float(r['rate']) if r['rate'] else None)
    assert set(forecasts)==set(CASES)
    rows=[]
    archive=HERE.parent/'qwen4_a3_decode/data'
    windows={case(x):x for x in ds.read(archive/'window.csv')}
    services={case(x):x for x in ds.read(archive/'service.csv')}
    diagnostic={case(x):x for x in ds.read(archive/'dispersion.csv') if x['scenario']=='relative_from_trace'}
    assert set(windows)==set(services)==set(diagnostic)=={('Q4','A3',t) for t in ('D1','D2')}
    lines=['# 原布局、原并发的 profiling 外推结果','','[方法与限制](../README.md) · [完整结果](comparison.csv) · [算子来源](operators.csv)','',
           'P 为原 RR 下的输入 TPS/卡和平均 TTFT。D 为同步四轮假设下的模拟 stable 输出 TPS/卡和 TPOT。设备列为持续吞吐。时延单位为 ms。无本场景样本的行完全依赖其他场景外推。所有行均有缺项估算。','',
           '**Qwen4 A3 纯 D 两行按「原模拟 → 校准后」显示**，依次对比 stable TPS、相对实测差异和 TPOT。校准后使用历史首 token 等待、补发间隔和动态活跃并发。设备 TPS 和表后统计仍取原模拟。详见[校准方法](../../qwen4_a3_decode/README.md)。','',
           '|场景|并发|MTP 采信率|本场景算子样本|实测 TPS|模拟 TPS|差异|设备 TPS|实测时延|模拟时延|',
           '|---|---:|---:|---|---:|---:|---:|---:|---:|---:|']
    for r in raw:
        c=case(r)
        x=forecasts[c]
        obs=float(r['observed'])
        latency=float(r['observed_ms'])
        err=100*(x['predicted']/obs-1)
        rows.append(dict(**fields(c),**x,observed=obs,observed_ms=latency,observed_full=r["total"],error_pct=err,
                         sim_pass=x["predicted_ms"]<x["gate_ms"],actual_pass=latency<x["gate_ms"],
                         latency_error_pct=100*(x['predicted_ms']/latency-1)))
        rate='—' if x['rate'] is None else f"{100*x['rate']:.2f}%"
        tps,delta,ms=f"{x['predicted']:,.1f}",f"{err:+.1f}%",f"{x['predicted_ms']:.2f}"
        if c in windows:
            w,v=windows[c],services[c]
            assert abs(float(w['previous_stable'])-x['predicted'])<1e-5
            assert abs(float(v['previous_tpot'])-x['predicted_ms'])<1e-5
            new=float(w['predicted_stable'])
            delay=float(v['predicted_tpot'])
            change=100*(new/obs-1)
            rows[-1].update(calibrated_stable_tps=new,calibrated_error_pct=change,
                            calibrated_tpot_ms=delay,calibrated_pass=delay<x['gate_ms'],
                            trace_diagnostic_tps=float(diagnostic[c]['stable']))
            tps+=f" → **{new:,.1f}**"
            delta+=f" → **{change:+.1f}%**"
            ms+=f" → **{delay:.2f}**"
        lines.append(f"|{text(c)}|{x['clients']}|{rate}|{'部分' if x['local_ms'] else '无'}|{obs:,.1f}|{tps}|{delta}|{x['device_tps']:,.1f}|{latency:.2f}|{ms}|")
    lines+=['','仅作诊断时，加入同轮请求完成时间推算的相对工作量，Qwen4 A3 的 16K 和 128K 分别为 2,870 和 2,668 TPS/卡。该结果依赖历史完成时间，未计入校准后预测。','','**原模拟统计**']
    for phase in ("P","D"):
        sub=[x for x in rows if x['case'][0]==phase]
        lines+=['',f"{phase} 的 TPS 平均绝对百分比误差为 {mean(abs(x['error_pct']) for x in sub):.1f}%，时延为 {mean(abs(x['latency_error_pct']) for x in sub):.1f}%。时延门槛判断一致 {sum(x['sim_pass']==x['actual_pass'] for x in sub)}/{len(sub)}。"]
    out.mkdir()
    ds.write(out,'comparison',rows)
    ds.write(out,'operators',trace)
    (out/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf8')

if __name__=='__main__':
    run(Path(sys.argv[1]))
