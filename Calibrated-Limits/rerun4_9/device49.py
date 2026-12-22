"""Device path model, independent of measured throughput and of 4.8 body time."""
from functools import lru_cache
from collections import defaultdict
from common49 import SCENARIOS, dataset as ds, engine
from path49 import wire,schedule

from matrices49 import parts as matrices
from attention49 import parts as attention
from auxiliary49 import parts as auxiliary,agrs_extra_ms
from attention49 import estimate

MODES=SCENARIOS+('floor','serial_net','compact','agrs','measured_cost','no_tail')
CORE={'GMM1','GMM2','QSA','Indexer','GDN'}


def layout(k):
    return ds.topo(k)+(f' @{k[-1]}' if len(k)==8 else '')


def operators(row,i):
    parts=[]
    for tag,fn in [('matrix',matrices),('attention',attention),('aux',auxiliary)]:
        for x in fn(row,i):
            if not (0<=x['floor_ms']<=x['fast_ms']+1e-7 and
                    x['fast_ms']<=x['target_ms']+1e-7 and x['target_ms']<=x['slow_ms']+1e-7):
                raise ValueError((tag,x))
            assert x['calls']>=0 and x['hbm_bytes']>=0 and x['flops']>=0
            parts.append(dict(x,section=tag))
    return parts


def stage(k,r,i):
    net=wire(r,i)
    parts=operators(r,i)
    times={s:schedule(net,parts,s) for s in SCENARIOS}
    g=times['target']
    floor=max(sum(p['floor_ms'] for p in parts),net['link_floor_ms'])
    slow,goal,fast=(times[s]['elapsed_ms'] for s in SCENARIOS)
    if not (floor<=fast+1.e-6 and fast<=goal+1.e-6 and goal<=slow+1.e-6):
        raise ValueError((k,r['b'],i,floor,slow,goal,fast))
    core=sum(x['target_ms'] for x in parts if x['family'] in CORE)
    # Keep full first-pass verification in the primary result. Separately
    # evaluate one position per proposal and isolate the acceptance effect.
    compact=measured=goal
    if r['mtp'] and i==r['pp']-1:
        compressed=dict(r,first_draft_q=1)
        compact=schedule(wire(compressed,i),operators(compressed,i),'target')['elapsed_ms']
        current=dict(r,acceptance=ds.d_sources()[k[:3]]['rate'])
        for x in parts:
            if x['family']=='GDN':
                measured+=(estimate(current,'GDN',x['calls'])['target_ms']-x['target_ms'])*(1+net['tail_ratio'])
    ag=goal
    if net['agrs_ms'] is not None:
        ag=goal-net['ep_ms']+g['hidden_ms']+net['agrs_ms']+agrs_extra_ms(r,i)*(1+net['tail_ratio'])
    return dict(**ds.fields(k),chunk=r['chunk'],b=r['b'],history=r['history'],query=r['query'],stage=i,
                slow=slow,target=goal,fast=fast,floor=floor,serial_net=goal+g['hidden_ms'],
                compact=compact,agrs=ag,measured_cost=measured,no_tail=goal-g['unpriced_ms'],
                core_ms=core,other_ms=goal-core,
                **{f'{tag}_ms':sum(x['target_ms'] for x in parts if x['section']==tag)
                   for tag in ('matrix','attention','aux')},
                **{key:val for key,val in net.items() if key!='rank_gap'},**g)


@lru_cache(None)
def prefill(k):
    items,hit=ds.p_groups(k)
    data=[[stage(k,r,i) for i in range(k[4])] for r in items]
    modes={}
    for scenario in MODES:
        busy,finish=[0.]*k[4],[0.]*k[4]
        for block in data:
            for i,part in enumerate(block):
                busy[i]+=part[scenario]
                finish[i]=max(finish[i],finish[i-1] if i else 0)+part[scenario]
        modes[scenario]=dict(period=max(busy),pipe=finish[-1],bottleneck=busy.index(max(busy)),
                             margin=min(r['left_gib'] for r in items),hit=hit,stages=busy)
    return modes,[row for block in data for row in block]


def shapes(k,b):
    """Geometry at actual useful b, at prefix, midpoint, and output tail.
    Never borrow a timing from the row used to obtain layer assignments.
    """
    r=ds.graphs()[k][0]
    for x,weight in [(0,1/6),(512,4/6),(1023,1/6)]:
        yield dict(r,b=b,history=ds.model.LENGTH[k[2]]-r['query']+x,first_draft_q=r['query']),weight


@lru_cache(None)
def decode(k):
    stats=[]
    for b in range(1,ds.memory(k)['memory_dp']+1):
        contributions=[(stage(k,r,0),w) for r,w in shapes(k,b)]
        v=contributions[0][0].copy()
        for name in list(v):
            if name in ('history','query','b','chunk','cards','tp','pp','dp','ep','stage'):
                continue
            if isinstance(v[name],(int,float)):
                v[name]=sum(w*x[name] for x,w in contributions)
        v['history']+=512
        stats.append(v)
    return stats


def step(k,active,scenario):
    table=decode(k)
    assert 0<=active<=len(table)+1e-6,(k,active,len(table))
    if active<=1:
        return table[0][scenario]
    if active>=len(table):
        return table[-1][scenario]
    b=int(active)
    return table[b-1][scenario]+(active-b)*(table[b][scenario]-table[b-1][scenario])


def audit(k,b=None):
    # All chunks of the winning layout and all three decode positions.
    work=shapes(k,b) if b else ((r,1.) for r in ds.p_groups(k)[0])
    for r,w in work:
        for i in range(k[4]):
            info=dict(**ds.fields(k),stage=i,chunk=r['chunk'],b=r['b'],history=r['history'],
                      query=r['query'],weight=w)
            for p in operators(r,i):
                yield {**p,**info}


def score_stage(k,b=None):
    if b is None:
        modes,rows=prefill(k)
        slow=modes['target']['bottleneck']
        items=[x for x in rows if x['stage']==slow]
    else:
        items=[decode(k)[b-1]]
        slow=0
    keep=['kernel_ms','core_ms','other_ms','matrix_ms','attention_ms','aux_ms','unpriced_ms',
          'ep_ms','tp_ms','pp_ms','ep_draft_ms','hidden_ms','exposed_ms','gap_ms','target']
    keep+=sorted({n for r in items for n in r if n.startswith('part_')})
    return dict(**ds.fields(k),layout=layout(k),b=b,stage=slow,**{n:sum(v.get(n,0.) for v in items) for n in keep})
