"""Stage model. Keep fit, headroom and ideal resource bounds separate."""
from functools import lru_cache
import json
from dataset import (GROUPS, MODES, ROOT, MTPS, graphs, model, d_sources, p_sources,
                     p_groups, d_groups, fields, linear, reference, q4)
import kernels
import comm
import roof


@lru_cache(None)
def anchor(case):
    ref,=[k for k in graphs() if k[:3]==case and reference(k) and (len(k)==7 or k[7]==8192)]
    return ref


@lru_cache(None)
def coefficients():
    fit=json.loads((ROOT/'rerun4_2/results/fit.json').read_text())
    for i in [0,1]:
        fit['A3/P3/%d'%i]=fit['A3/P2/%d'%i]
    return fit


def raw(r,i):
    ops=model.ops(r,i)
    return dict(ops,rest=r['stage_ms'][i]-sum(ops.values()))


def use_fit(case):
    m,h,t=case
    return m=='Q4' and (h=='A3' or t[0]=='P')


def calibrated(r,i,native):
    coef=coefficients()['%s/%s/%d'%(r['hw'],r['case'],i)]
    lower=model.roof(r,r['b'])
    return dict({g:lower[g]/coef[g] for g in GROUPS},rest=native['rest']*coef['net_ratio'])


@lru_cache(None)
def transfer(case,b):
    """Alternative layouts follow the change of each native component."""
    k=anchor(case)
    rows=graphs()[k]
    if case[2][0]=='D':
        q=min((r['b'] for r in rows),key=lambda x:abs(b-x))
        rows=[r for r in rows if r['b']==q]
    pairs=[]
    for r in rows:
        for i in range(r['pp']):
            a=raw(r,i)
            pairs.append((a,calibrated(r,i,a)))
    return {g:sum(y[g] for x,y in pairs)/sum(x[g] for x,y in pairs) for g in a}


@lru_cache(None)
def norm(case):
    """D anchors the net step at the run's acceptance, P38 anchors only P1."""
    m,h,t=case
    if t[0]=='P':
        if m=='Q4':
            return 1.
        ref=anchor((m,h,'P1'))
        rows,_=p_groups(ref)
        p=max(map(sum,zip(*(r['stage_ms'] for r in rows))))
        return p_sources()[ref[:3]]['pergroup']*ref[5]/p
    v=d_sources()[case]
    k=anchor(case)
    xs,ys=[],[]
    for b,rows in d_groups(k):
        xs.append(b)
        ys.append(sum(w*(sum(calibrated(r,0,raw(r,0)).values()) if use_fit(case)
                         else r['stage_ms'][0]) for r,w in rows))
    # Reference demand is the *mean decoding* workload, not client count.
    return v['tpot']*(1+MTPS[h]*v['rate'])/linear(xs,ys,v['active']/k[5])


@lru_cache(None)
def goals(case):
    m,h,t=case
    shares=kernels.shares(m,h,t)
    if m=='Q38' and h=='A5':
        ratios=kernels.profile_ratios(m,h,t)
        source='Q38 same shape P25/median'+(' from P2' if t=='P3' else '')
    else:
        ratios=kernels.ratios(h,t)
        source='same platform Q4 relative efficiency' if m=='Q38' else 'Q4 operator efficiency'
    assert set(ratios)==set(GROUPS) and all(0<x<=1 for x in ratios.values())
    return shares,ratios,kernels.targets(h,t),kernels.gap(h,t,m),source


def stage(k,r,i):
    case=k[:3]
    m,h,t=case
    a=raw(r,i)
    if use_fit(case):
        if reference(k):
            a=calibrated(r,i,a)
        else:
            scale=transfer(case,r['b'])
            a={g:v*scale[g] for g,v in a.items()}
    a={g:v*norm(case) for g,v in a.items()}
    base=sum(a.values())
    phys,net=roof.stage(r,i),comm.stage(r,i)
    theory=max(phys['roof_ms'],net['floor_ms'])
    shares,ratios,targets,gap,source=goals(case)
    if shares and not use_fit(case) and reference(k):
        # Measured exclusive durations prevent counting work hidden by other streams.
        a={g:base*shares[g] for g in GROUPS}
        a['rest']=base-sum(a.values())
    if use_fit(case) and reference(k):
        minima=model.roof(r,r['b'])
        desired={g:min(a[g],norm(case)*minima[g]/targets[g]) for g in GROUPS}
    else:
        desired={g:a[g]*ratios[g] for g in GROUPS}
    if theory>base+1e-6 or a['rest']<=0:
        raise ValueError((k,r['b'],base,theory,a))
    op_save=min(base-theory,sum(a[g]-desired[g] for g in GROUPS))
    op=base-op_save
    overlap=op-min(net['saved_ms'],a['rest'],op-theory)
    # Do not remove operator, gap and EP time from the same piece of work.
    idle=min(base*gap,max(0.,a['rest']-net['comm_ms']),overlap-theory)
    end=overlap-idle
    local=end+(op_save if (m,h)==('Q38','A3') else 0.)
    values=(base,op,overlap,end,(base+end)/2,local,theory)
    assert 0<theory<=end+1e-7 and end<=overlap<=op<=base
    audit=dict(**fields(k),chunk=r['chunk'],b=r['b'],history=r['history'],query=r['query'],
               stage=i,stage_native_ms=r['stage_ms'][i],norm=norm(case),op_source=source,
               measured_shares=bool(shares and not use_fit(case) and reference(k)),
               **dict(zip(MODES,values)),**{g+'_ms':v for g,v in a.items()},
               **{g+'_save_ms':a[g]-desired[g] for g in GROUPS},
               operator_saving_ms=op_save,overlap_saving_ms=op-overlap,idle_saving_ms=idle,
               **phys,**net)
    return audit


@lru_cache(None)
def d_curve(k):
    xs,ys,audit=[],{mode:[] for mode in MODES},[]
    for b,items in d_groups(k):
        xs.append(b)
        rows=[dict(stage(k,r,0),weight=w) for r,w in items]
        audit.extend(rows)
        for mode in MODES:
            ys[mode].append(sum(r[mode]*r['weight'] for r in rows))
    return xs,ys,audit


def cost(k,b,mode):
    xs,ys,_=d_curve(k)
    return linear(xs,ys[mode],b)


@lru_cache(None)
def p_curve(k):
    items,hit=p_groups(k)
    table=[[stage(k,r,i) for i in range(k[4])] for r in items]
    result={}
    for mode in MODES:
        busy,finish=[0.]*k[4],[0.]*k[4]
        for block in table:
            for i,part in enumerate(block):
                busy[i]+=part[mode]
                finish[i]=max(finish[i],finish[i-1] if i else 0.)+part[mode]
        result[mode]=dict(pipe=finish[-1],period=max(busy),serial=sum(busy),
                          peak_stage=busy.index(max(busy)),margin=min(r['left_gib'] for r in items))
    return result,[s for block in table for s in block]
