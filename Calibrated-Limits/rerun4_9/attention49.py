"""Attention core scenario model. Per PP rank and chunk or verification step.

Useful work and executed tiles are kept separate. Starting from the same-shape
profile service cost, expose overlapping compute, vector, and memory demands.
A3 has no direct MTE2 counters in the exports, so the memory proxy for sparse
gather is the whole observed service time. Dense GDN prefill uses its measured
activation + chunk-checkpoint traffic envelope. The effective reuse hypotheses
are not measured HBM hit rates or promises of feasible fusion. Copying time
between 425T and 486T or from the 1536 D capture is deliberately avoided.

QSA restore, packing, and GDN external gate/norm/conv are accounted for by
aux49. This module charges QKV read, core writes, new KV write, Indexer reads
and top-k outputs. All core durations include one device dispatch proxy.
"""
import json
import math
from statistics import mean, median
from functools import lru_cache

from common49 import HERE, ROOT, dataset as ds, roof
import kernels

OPS=('QSA','Indexer','GDN')
SNAP=json.loads((HERE/'attention_profile49.json').read_text())
assert all(SNAP['sha256'][p]==v[1] for p,v in kernels.ARCHIVES.items())


def up(n,grain):
    return math.ceil(n/grain)*grain


@lru_cache(None)
def launch(hw):
    # Smallest observed helper median as a per-call service intercept, not an
    # extra host-side gap. Avoid using A5 decode 1536 timing.
    file=(ROOT/'a3_752t/auxiliary.csv' if hw=='A3' else
          ROOT.parent/'A5-C8-C4-Calibration/data/486t_nostack/auxiliary.csv')
    return min(float(x.get('median_us',x.get('actual_us'))) for x in ds.read(file)
               if not x['case'].startswith('d')) / 1000


@lru_cache(None)
def source(m,h,t,op):
    """One auditable anchor, not a global speedup. P2 uses a late chunk."""
    d=t[0]=='D'
    model='Q38' if (m,h,d)==('Q38','A5',True) else 'Q4'
    tp=2 if model=='Q38' else 1
    case='P2' if t=='P3' and h=='A3' else t
    hot='P2' if case=='P3' else case
    if model=='Q38':
        rows=[x for x in kernels.profile_evidence() if x['model']==model and x['case']==case]
        b=mean(x['mean_active'] for x in rows)
        q=3
        end=ds.model.LENGTH[t]+512
        duration=mean(x[op+'_raw_median_ms'] for x in rows)/(36 if op=='GDN' else 12)
        ref='Q38 A5 TP2 matched D main calls'
    else:
        pool=[x for x in kernels.observation_evidence() if x['hw']==h and x['op']==op and
              x['case']==case and len(json.loads(x['layout']))==1]
        anchor=max(pool,key=lambda x:json.loads(x['layout'])[0][1])
        q,end,_=json.loads(anchor['layout'])[0]
        b=anchor['active']
        duration=anchor['observed_us']/1e3
        ref=anchor['source']
    if h=='A3':
        name=case[0]+('16' if case.endswith('1') else '128')
        rows=[x for x in ds.read(ROOT/'a3_752t/operators.csv') if x['case']==name and
              int(x['q'])==q and int(x['seq_est'])==end]
        def counter(field):
            base=median(float(x[field]) for x in rows if x['op']==op)
            if d and op=='GDN':
                base+=median(float(x[field]) for x in rows if x['op']=='GDN_commit')/10
            return base/(duration*1000)
        mac,vec=counter('aic_mac_time(us)'),counter('aiv_vec_time(us)')
        mte=None
    else:
        r,=[x for x in SNAP['counters'] if x['op']==op and x['case']==hot and x['model']==model]
        mac,vec=r['mac'],r['vec']
        mte=max(r['cube_mte'],r['vec_mte'])
    return dict(model=m,hw=h,case=t,op=op,ref_model=model,ref_case=case,ref_tp=tp,
                ref_q=q,ref_end=end,ref_b=b,ref_ms=duration,ref_source=ref,mac=mac,vec=vec,
                mte=mte,dispatch_ms=launch(h),counter_case=hot)


def draft_ratio(m,h,t,op,single):
    if op=='GDN' or h=='A3':
        return None
    return next(v['ratio'] for v in SNAP['drafts'] if (v['model'],v['case'],v['op'],v['pass_no'])
                ==(m,'P2' if t=='P3' else t,op,2 if single else 1))


def evidence():
    return [dict(source(m,h,t,op),union8_16k=SNAP['counts'][0]['p50'],
            draft_first_ratio=draft_ratio(m,h,t,op,False),
            draft_next_ratio=draft_ratio(m,h,t,op,True) if t.startswith('D') else None,
            union8_128k=SNAP['counts'][1]['p50'])
            for m in ds.MODELS for h in ds.MTPS for t in ds.TAGS for op in OPS]


def expansion(length):
    # Replay of Q38 layer 11, block counts only, median over 8 adjacent rows.
    # Interpolate by log context length, bounded by the number of causal keys.
    a,b=SNAP['counts']
    frac=max(0.,min(1.,math.log(length/a['length'])/math.log(b['length']/a['length'])))
    return ((1-frac)*a['p50']+frac*b['p50'])/512


@lru_cache(None)
def sparse_tiles(q,end,decode):
    """Issue a 16-row MMA, a 128-key sweep, gather groups of 4 KV positions.
    Adjacent groups retain their masks. Sharing pages affects traffic only.
    The union cardinality at group width g uses S*g**gamma, passing through
    the measured S at 1 and U at 8. Extrapolation past 8 is a sensitivity.
    """
    group=1 if decode else 8
    history=end-q
    query_tiles=math.ceil(q/group)
    selected,candidates,_=roof._visible(history,q,4,2048)
    gamma=math.log(expansion(end),8)
    padded=sum(up(min(x,2048*group**gamma),128) for x in
               (history+min(q,(j+1)*group) for j in range(query_tiles)))
    def loads(width):
        cost=0
        for j in range(0,q,width):
            n=min(width,q-j)
            cost+=up(min(history+j+n,2048*n**gamma),4)
        return cost
    # Decode verification queries can share gathers within a request; a
    # single draft at q=1 gets no adjacent-row benefit.
    return selected,candidates,padded,loads(group),loads(2*group),loads(q if decode else 4*group),gamma


def work(m,h,tp,q,end,b,d,op,draft=False,acceptance=.75):
    if not 0 <= acceptance <= 1:
        raise ValueError('invalid MTP acceptance')
    cfg=roof.config(m)
    peak8,peak16,vpeak,bw=roof.PEAK[h]
    bw*=2**40/1000
    tokens=b*q
    scalar=0.
    meta={}
    if op=='QSA':
        heads=cfg['num_attention_heads']//tp
        kv=max(1,cfg['num_key_value_heads']//tp)
        dim=cfg['head_dim']
        stored=2 if (h=='A3' and not d) or (draft and m=='Q38' and h=='A5') else (1 if h=='A3' else 33/32)
        width=stored if d else 2
        peak=peak16 if width==2 else peak8
        pairs,_,tiles,slow,target,fast,gamma=sparse_tiles(q,end,d)
        flops=4*heads*dim*b*pairs
        # Tile width rounds within each KV head, not across separate heads.
        row_tile=up(heads//kv*(1 if d else 8),16)
        issued=4*kv*row_tile*dim*b*tiles
        qo=tokens*heads*dim*(width+2)
        fixed=qo+tokens*2*kv*dim*stored
        traffic=[fixed+2*b*kv*dim*width*x for x in (slow,target,fast)]
        units=issued
        vec_units=b*pairs*heads
        meta=dict(union8=8**gamma,group_q=1 if d else 8,kv_heads=kv,
                  row_tile=row_tile,kv_storage=stored,kv_operand=width,selected_pairs=b*pairs)
    elif op=='Indexer':
        heads=cfg['indexer_n_heads']
        dim=cfg['indexer_head_dim']
        width=2*dim if draft else dim+(2 if h=='A3' else 4)
        scores=sparse_tiles(q,end,d)[1]
        flops=2*b*scores*heads*dim
        peak=peak16 if draft else peak8
        # A query tile contains 16 score vectors (4 rows x 4 heads).
        tiles=index_tiles(q,end)
        issued=2*b*tiles*16*dim
        output=tokens*(512*4+heads*(2 if h=='A3' and not draft else 4))
        packed=tokens*heads*width+output
        # Read keys in blocks of 32 compressed positions and write only
        # top-k. No full score matrix, no TP split of the Indexer.
        keys=b*up(end//4,32)*width
        traffic=[packed+keys]*3
        units=issued
        vec_units=b*scores
        meta=dict(candidates=vec_units,index_bytes=keys,topk_bytes=output,
                  index_operand='BF16' if draft else 'INT8' if h=='A3' else 'MXFP8')
    elif op=='GDN':
        v=cfg['linear_num_value_heads']//tp
        a=cfg['linear_num_key_heads']//tp
        vd=cfg['linear_value_head_dim']
        ad=cfg['linear_key_head_dim']
        state=v*vd*ad
        width=4 if (m,h)==('Q38','A3') else 2
        s=b*state*width
        acts=tokens*2*(2*a*ad+2*v*vd)
        peak=peak16
        if d:
            # State projection for verification. Acceptance comes later
            # on A3, requiring a separate read+write and buffered updates.
            flops=4*tokens*state
            issued=flops
            accepted=1+(q-1)*acceptance
            scalar=(4 if h=='A3' else 3)*b*state*accepted
            meta.update(accepted_span=accepted,acceptance=acceptance)
            if h=='A3':
                updates=b*v*(ad+vd+1)*4
                traffic=[acts+3*s+(q+accepted)*updates]*3
            else:
                # RecurrentGatedDeltaRule uses a single state path.
                traffic=[acts+2*s]*3
            units=flops
            # A3 verifies all proposed rows and commits only accepted
            # updates. A5's fused path visits all q candidate states.
            vec_units=b*state*(q+accepted if h=='A3' else q)
        else:
            # Prepare/H/O cold intermediate geometry from the 752T audit.
            # Preserve all 64-token chunks. Co-locate H and O to bypass one
            # checkpoint roundtrip per tile, then fuse Prepare as sensitivity.
            flops=6*tokens*state
            issued=6*b*up(q,64)*state
            checkpoint=s*(1+int(end>q))
            chunk_bytes=2*math.ceil(q/64)*s
            extra=tokens*2*(4*64*v+2*a*ad+6*v*vd)
            fast=acts+checkpoint
            traffic=[fast+extra+chunk_bytes,fast+extra,fast]
            units=issued
            vec_units=b*up(q,64)*v
            meta.update(chunk_state_bytes=chunk_bytes)
        meta.update(state_bytes=s,state_width=width,vector_flops=scalar)
    else:
        raise ValueError(op)
    floor=max(flops/peak/1e9,scalar/vpeak/1e9,traffic[2]/bw)
    return dict(flops=flops+scalar,issued=issued,mac_ms=issued/peak/1e9,
                vec_ms=scalar/vpeak/1e9,units=units,vec_units=vec_units,
                traffic=traffic,io=[x/bw for x in traffic],floor=floor,metadata=meta)


@lru_cache(None)
def index_tiles(q,end):
    return sum(up((end-q+min(i+4,q))//4,32) for i in range(0,q,4))


@lru_cache(None)
def basis(m,h,t,op):
    a=source(m,h,t,op)
    return work(a['ref_model'],h,a['ref_tp'],a['ref_q'],a['ref_end'],a['ref_b'],
                t[0]=='D',op)


def estimate(row,op,calls,draft=False,query=None):
    m,h,t,tp=(row[k] for k in ['model','hw','case','tp'])
    q,b=row['query'],row['b']
    d=t.startswith('D')
    end=row['history']+q
    if draft and d:
        q=query or 1
    # Causal new keys have one read and one write. Masked key unions are
    # counted once per group sharing a working set in the target scenarios.
    w=work(m,h,tp,q,end,b,d,op,draft,acceptance=row.get('acceptance',.75))
    ref=source(m,h,t,op)
    src=basis(m,h,t,op)
    dispatch=ref['dispatch_ms']
    ratio=None
    if draft and h=='A5':
        # Compare each draft with its own step's median backbone kernel.
        # Change the geometric denominator too, so the speed ratio is
        # applied exactly once. The second pass has only one query per row.
        single=d and q==1
        ratio=draft_ratio(m,h,t,op,single)
        src=work(ref['ref_model'],h,ref['ref_tp'],1 if single else ref['ref_q'],
                 ref['ref_end'],ref['ref_b'],d,op,True)
    span=ref['ref_ms']*(ratio or 1.)-dispatch
    mac_ratio=w['units']/src['units']
    vec_ratio=w['vec_units']/src['vec_units']
    io_ratio=w['traffic'][0]/src['traffic'][0]
    if op=='Indexer':
        service=io_ratio if d else vec_ratio
    elif op=='QSA':
        service=io_ratio
    else:
        service=io_ratio if d else vec_ratio
    if draft and h=='A3' and op=='Indexer' and not d:
        # A3 has no isolated BF16 draft counter. Transfer the P score
        # rate by peak arithmetic for the changed operand type.
        service*=roof.PEAK[h][0]/roof.PEAK[h][1]
    # The measured elapsed time is a conservative rate proxy for each
    # limiting stream. Padded MMA rows and vector work also constrain TP.
    mac=max(w['mac_ms'],span*mac_ratio*ref['mac'])
    vector=max(w['vec_ms'],span*vec_ratio*ref['vec'])
    base=max(w['io'][0],span*service,mac,vector)
    cores=24 if h=='A3' else 32
    if op=='QSA':
        tiles=b*math.ceil(q/(1 if d else 8))*w['metadata']['kv_heads']
    elif op=='Indexer':
        tiles=b*math.ceil(q/4)*math.ceil(end/(4*128))
    else:
        tiles=b*roof.config(m)['linear_num_value_heads']/tp*(1 if d else math.ceil(q/64))
    waves=max(1,math.ceil(tiles/cores))

    def pipe(which):
        # The profiler exports no A3 MTE2. Do not replace scattered reads
        # by a dense streaming bandwidth. Retain elapsed per byte on GBSA
        # and recurrent state. Top-k P uses vector + tiled score throughput.
        if ref['mte'] is not None:
            mte=ref['mte']
        elif op=='QSA' or (op=='Indexer' and d):
            mte=1.
        elif op=='GDN':
            mte=1.
        else:
            mte=0.
        fraction=w['traffic'][which]/w['traffic'][0]
        mem=max(w['io'][which],span*service*mte*fraction)
        bound=max(mac,vector,mem)
        # At least one fill/drain wave. More independent tiles allow
        # overlap. Fast assumes perfect scheduling of the same work.
        return bound if which==2 else bound+(base-bound)/waves

    target=pipe(1)
    fast=pipe(2)
    return dict(name=('draft_' if draft else '')+op,family='Draft' if draft else op,
                calls=calls,flops=w['flops']*calls,hbm_bytes=w['traffic'][1]*calls,
                floor_ms=w['floor']*calls,slow_ms=(base+dispatch)*calls,
                target_ms=(target+dispatch)*calls,fast_ms=(fast+dispatch)*calls,
                tile_flops=w['issued']*calls,dispatch_ms=dispatch*calls,
                active_mac_ms=mac*calls,active_vector_ms=vector*calls,
                fast_bytes=w['traffic'][2]*calls,slow_bytes=w['traffic'][0]*calls,
                waves=waves,ref_model=ref['ref_model'],ref_case=ref['ref_case'],
                draft_ratio=ratio,core_query=q,
                **w['metadata'])


def parts(row,i):
    cfg=roof.config(row['model'])
    first,end=row['stage_layers'][i]
    layers=cfg['layer_types'][first:end]
    repeats=layers.count('full_attention')
    linear=layers.count('linear_attention')
    result=[]
    if repeats:
        result.extend(estimate(row,k,repeats) for k in ('QSA','Indexer'))
    if linear:
        result.append(estimate(row,'GDN',linear))
    if end==cfg['num_hidden_layers']:
        # A5 has separate unquantized LightningIndexerV2 calls for MTP.
        # Account for revalidation in pass one, then one-row draft calls.
        repeats=row['mtp'] or 1
        first_q=row.get('first_draft_q',1) if row['mtp'] else 1
        if first_q>1:
            for op in ('QSA','Indexer'):
                v=estimate(row,op,1,True,first_q)
                result.append(dict(v,name='first_'+v['name']))
            repeats-=1
        if repeats:
            result.extend(estimate(row,op,repeats,True) for op in ('QSA','Indexer'))
    return result
