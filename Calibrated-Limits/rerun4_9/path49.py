"""Stage dependencies. Time in milliseconds, values per rank.
No inherited opaque service residual is added to this device cost.
"""
from collections import defaultdict
from functools import lru_cache
from statistics import median
import math

from common49 import SCENARIOS,ROOT,comm,roof,dataset as ds
import kernels
import coverage49


@lru_cache(None)
def unpriced(model,case):
    # Preserve the ratio of unclassified exclusive wall time to the time of
    # named, non-overlapping compute kernels. No assumed global speed factor.
    origin='P2' if case=='P3' else case
    v=[x for x in coverage49.evidence() if x['model']==model and x['case']==origin]
    return median(x['unpriced_ms']/sum(x[s+'_ms'] for s in ('matrix','attention','aux')) for x in v)


@lru_cache(None)
def gap_basis(m,h,t):
    # Empty device intervals only. Do not sum stalls on different streams.
    phase=t[0]
    label=phase+('16' if t.endswith('1') else '128')
    if h=='A5':
        src='4.8 per-rank markers'
        used='P2' if t=='P3' else t
        subset=[x for x in kernels.profile_evidence() if x['model']==m and x['case']==used]
        layers=roof.config(m)['num_hidden_layers']
        typical=[x['median_idle']*x['mean_ms']/layers for x in subset]
        best=[x['best_idle']*x['mean_ms']/layers for x in subset]
    elif m=='Q4':
        src='a3_752t/a3_rank_timing.csv'
        used=label
        subset=[x for x in ds.read(ROOT/src) if x['case']==label and int(x['step'])>0 and
                x['split'] not in ('mixed','boundary') and (phase=='D' or x['query']=='7680')]
        layers=20 if phase=='P' else 40
        typical=[float(x['gap_with_hcom_ms'])/layers for x in subset]
        best=typical
    else:
        src='q38_ranks/q38_a3_main_partial_rank.csv'
        used='D128' if phase=='D' else label
        subset=[x for x in ds.read(ROOT/src) if x['case']==used and x['role']!='pad']
        typical=[float(x['gap_ms'])/int(x['main_layers']) for x in subset]
        best=typical
    assert subset and min(typical)>=0
    return dict(model=m,hw=h,case=t,source=src,ref=used,samples=len(subset),
                fast=min(best),target=median(typical),slow=max(typical))


@lru_cache(None)
def agrs_evidence():
    # Main backbone only. AG/RS measurements include possible peer waits.
    # Use as a sensitivity for Q38 A5 P instead of counting both algorithms.
    rows=[]
    for file in ['q38_a5_p16_8k_issue8_rank.csv','q38_a5_p16_8k_rank.csv']:
        for r in ds.read(ROOT/'q38_ranks'/file):
            if int(r['local_graph_tokens'])<8000 or r['ep_type']!='HCCL_AG_RS':
                continue
            rows.append(float(r['ep_busy_ms'])/int(r['main_layers'])/int(r['local_graph_tokens']))
    assert rows
    return median(rows)


def wire(r,i):
    """A2A, hidden-state PP send and TP collectives in the TensorCast graph.
    Include draft prefill or k causal drafts, accounting for first-pass width.
    """
    m,h,t=r['model'],r['hw'],r['case']
    q,b=r['query'],r['b']
    tp,ep,pp=r['tp'],r['ep'],r['pp']
    hidden,top,e=comm.SHAPE[m]
    last=i==pp-1
    layers=r['stage_layers'][i][1]-r['stage_layers'][i][0]
    n=b*q
    decode=t.startswith('D')
    repeats=(r['mtp'] if decode else 1) if last else 0
    def block(width,count):
        if not count or ep==1:
            return 0.,0.,0.
        peak,bw,lat,launch=comm._link(h,ep)
        hot=comm._critical_load(math.ceil(width/tp)*top,ep,e)
        useful=2*(ep-1)/ep*width/tp*top*2*hidden*count
        traffic=2*(ep-1)*hot*2*hidden*count
        elapsed=traffic/bw+2*count*(launch+math.log2(ep)*lat)
        return elapsed,useful/peak,traffic
    ep_main,ep_floor,ep_bytes=block(n,layers)
    dn=b if decode else n
    first=int(decode and repeats>0 and r.get('first_draft_q',1)>1)
    fd=b*r.get('first_draft_q',1)
    ep_d,extra,eb=block(dn,repeats-first)
    efd,xfd,bfd=block(fd,first)
    ep_d+=efd
    extra+=xfd
    eb+=bfd
    tp_ms=tp_bytes=tp_floor=0.
    if tp>1:
        peak,bw,lat,launch=comm._link(h,tp)
        frac=(tp-1)/tp
        ag=launch+math.log2(tp)*lat
        for width,count in ((n,layers),(dn,repeats-first),(fd,first)):
            ar=2*frac*width*hidden*2
            ar_ms=min(2*(tp-1)*lat+ar/bw,2*math.log2(tp)*lat+2*width*hidden*2/bw)
            shard=(tp-1)*math.ceil(width/tp)*hidden*2
            tp_ms+=(launch+ar_ms+ag+shard/bw)*count
            tp_bytes+=count*(ar+shard)
        if last:
            samples=(q+repeats) if decode else 1
            logits=2*comm.VOCAB*frac*b*samples
            tp_ms+=ag*(1+(repeats if decode else 0))+logits/bw
            tp_bytes+=logits
        tp_floor=tp_bytes/peak
    pp_ms=r['stage_link_ms'][i]
    pp_bytes=0 if last else n*hidden*2
    pp_floor=0 if last else pp_bytes/comm._link(h,pp*ep)[0]
    rates=comm._overlaps(m,h,t[0]) if ep>1 else {}
    measured=rates.get(t[0]+('16' if t.endswith('1') else '128'),0.)
    # At least one full 16-row tile per expert in each group before splitting.
    per_expert=n*r['dp']*top/e
    possible=4 if per_expert>=64 else 2 if per_expert>=32 else 1
    ag_alt=None
    if (m,h,t[0])==('Q38','A5','P') and ep>1:
        ag_alt=agrs_evidence()*layers*n*2/tp
    return dict(layers=layers,ep_ms=ep_main,ep_draft_ms=ep_d,ep_bytes=ep_bytes+eb,
                tp_ms=tp_ms,tp_bytes=tp_bytes,pp_ms=pp_ms,pp_bytes=pp_bytes,
                link_floor_ms=ep_floor+extra+tp_floor+pp_floor,observed_ep_overlap=measured,
                max_waves=possible,agrs_ms=ag_alt,rank_gap=gap_basis(m,h,t),tail_ratio=unpriced(m,t))


def schedule(network,parts,scenario):
    """Serialize layer dependencies. Hide only EP transfers with independent
    shared work or other tiles' GMM. TP and outgoing PP stay exposed.
    """
    groups=defaultdict(float)
    for x in parts:
        groups[x['family']]+=x[scenario+'_ms']
    ep=network['ep_ms']
    waves=min(network['max_waves'],{'slow':1,'target':2,'fast':4}[scenario])
    gmm=groups['GMM1']+groups['GMM2']
    shared=groups['Shared']
    # The measured fraction describes the unsplit path. The alternatives
    # reuse the same time window and must not be added to that fraction.
    existing=min(ep*network['observed_ep_overlap'],shared+gmm)
    tiled=min(ep*(waves-1)/waves,gmm*(waves-1)/waves) if waves>1 else 0.
    hidden=max(existing,min(ep,shared+tiled)) if scenario!='slow' else existing
    exposed=ep-hidden+network['ep_draft_ms']+network['tp_ms']+network['pp_ms']
    gap=network['rank_gap'][scenario]*network['layers']
    raw=sum(groups.values())
    tail=raw*network['tail_ratio']
    return dict(kernel_ms=raw,hidden_ms=hidden,exposed_ms=exposed,gap_ms=gap,waves=waves,unpriced_ms=tail,
                elapsed_ms=raw+tail+exposed+gap,**{'part_'+k:v for k,v in groups.items()})
