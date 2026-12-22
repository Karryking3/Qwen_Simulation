"""Explicit vector, data movement and launch costs, per-rank milliseconds.

The three hash-checked A5 profiles provide exclusive shares for diagnostics and
per-call timings for pricing new layouts. A3 separately anchors HC, union and
plan launch, and borrows the other A5 *per-op* efficiencies. These are useful
tensor bytes, not counter traffic. See auxiliary49.md for boundaries.
"""
import csv
from functools import lru_cache
import json
from math import ceil
from statistics import median,quantiles
from pathlib import Path
from common49 import roof

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
A3=ROOT/'a3_752t'/'auxiliary.csv'


@lru_cache(None)
def _data():
    data=json.loads((HERE/'aux49_samples.json').read_text())
    old=json.loads((ROOT/'rerun4_8/kernel_profiles.json').read_text())
    assert data['sha256']==old['sha256']
    for x,y in zip(data['ranks'],old['ranks']):
        assert all(x[key]==y[key] for key in ('model','case','rank','cycles'))
        assert abs(x['mean_ms']-y['mean_ms'])<1e-6
    assert len(data['ranks'])==20
    return data


def occupancy():
    data=_data()
    return [dict(model=x['model'],hw='A5',case=x['case'],rank=x['rank'],cycles=x['cycles'],
                 cycle_ms=x['mean_ms'],all_aux_exclusive_share=x['exclusive_share'],
                 **dict(zip(data['occupancy_fields'],vals))) for x in data['ranks'] for vals in x['occupancy']]


@lru_cache(None)
def _work(m,h,tp,decode):
    """Per row: HBM bytes, scalar arithmetic, host byte payload.

    A handoff fused in the schedule removes the corresponding intermediate
    read+write. Matmul output writes are owned by the matrices module. A
    consumer still loads that output unless explicitly fused with its producer.
    """
    cfg=roof.config(m)
    d=cfg['hidden_size']
    hc=d*cfg['hc_count']
    H=cfg['num_attention_heads']//tp*cfg['head_dim']
    K=max(1,cfg['num_key_value_heads']//tp)*cfg['head_dim']
    heads=cfg['linear_num_value_heads']//tp
    v=heads*cfg['linear_value_head_dim']
    c=2*cfg['linear_num_key_heads']//tp*cfg['linear_key_head_dim']+v
    e,k=cfg['num_experts'],cfg['num_experts_per_tok']
    ix=cfg['indexer_n_heads']*cfg['indexer_head_dim']
    ik=cfg['indexer_kv_heads']*cfg['indexer_head_dim']
    bins=cfg['indexer_budget']//cfg['indexer_compress_ratio']
    w=33/32 if h=='A5' else 1
    conv=cfg['linear_conv_kernel_dim']
    ple=cfg['ple_embed_dim']
    phead=(cfg['ngram_size']-1)*cfg['heads_per_ngram']
    vocab=cfg['vocab_size']
    # TP gathers logits before verification/sampling. Projection work and the
    # wire are charged elsewhere. K here is the KV width on one rank.
    # Tuple quantities for Restore are per *historical* token. Most others
    # use new token count, SP rows, routed source rows, or verified rows.
    return dict(
        HCCombine=(2*(2*hc+d+cfg['hc_count']),2*hc,0),
        Topk=(8*e+8*k,4*e+e*k,0),
        Dispatch=(2*d+4*k+k*(d*w+4),k+2*d,0),
        Combine=(2*(k+1)*d+6*k,2*k*d,0),
        Merge=(6*d+2,2*d+4,0),
        Quant=((2+w)*d,3*d,0),
        Conv=(4*c + (4*c*(conv-1)/((3 if h=='A5' else 4)) if decode else 0),
              (2*conv+4)*c,0),
        GdnPrep=(4*(c+v)+4*heads,2*heads,0),
        AB=(8*heads,12*heads,0),
        GateNorm=(6*v+4*heads,9*v,0),
        QKV=(4*(2*H+2*K),5*(H+K)+3*(H+K)*cfg['partial_rotary_factor'],0),
        IndexNorm=(4*ix,8*ix,0),
        IndexQuant=((2+w)*ik,3*ik,0),
        Compress=(4*ik,3*ik,0),
        Position=(4*ik+24,0,0),
        IndexStore=(2*w*ik,0,0),
        Pack=(4*(2*bins+3)+8,bins,0),
        # A5 [1,ceil(q/8),4096] union plus [1,ceil(q/8),16384] int32 mask.
        Union=(4*bins+8+4*(8*bins+1+32*bins)/8,8*bins,0),
        DecodeRows=(4*(3*bins+3),4*bins,0),
        Restore=((2+w)*2*K,2*K,0),
        Scatter=(8*K+8,0,0),
        Store=(4*K,2*K,0), # only read current K,V, attention owns cache writes
        Sigmoid=(6*H,5*H,0),
        RMS=(4*d+4,5*d,0),
        Ngram=(8*phead+24,4*phead,0),
        # Non-owned rows can write zero. The scale table is device-resident.
        Lookup=(8*phead+2*ple+(1 if h=='A5' else 4)*ple/32/tp,ple/tp,ple/tp),
        PleGate=(2*(3*hc+d),9*hc,0),
        PleConv=(6*hc,(2*cfg['ple_conv_kernel_size']+4)*hc,0),
        PleCommit=(4*hc,0,0),
        Sample=(2*vocab+16*ceil(vocab/1024),4*vocab,0),
        LogitStats=(16*ceil(vocab/8192),4*ceil(vocab/8192),0),
        Reject=(48,6,0),
        Argmax=(2*vocab+8,vocab,0),
    )


def _floor(h,b,f):
    return max(b/(roof.PEAK[h][3]*2**40)*1e6,f/(roof.PEAK[h][2]*1e6))


def _reference(m,h,c,op,n):
    tp=2 if m=='Q38' else 1
    dec=c.startswith('D')
    if m=='Q38':
        if op in ('HCCombine','Merge','PleGate'):
            n=ceil(n/tp)
        if op in ('Topk','Dispatch','Combine'):
            n=ceil(n/tp) if dec else 2*n
    if op=='Argmax':
        n=n/3
    b,f,host=_work(m,h,tp,dec)[op]
    return n*host if host else _floor(h,n*b,n*f)


def _pct(x):
    return quantiles(x,n=4,method='inclusive') if len(x)>1 else [x[0]]*3


@lru_cache(None)
def _anchors():
    # A5 shape medians over complete steps. Each rank contributes one timing
    # per shape. Keep equal shape/rank weights, not one vote per layer call.
    groups={}
    for row in _data()['ranks']:
        m,c=row['model'],row['case']
        for op,n,count,p25,mid,p75 in row['bins']:
            if op=='Launch' or count<2:
                continue
            if op=='Restore' and not n:
                continue
            x=_reference(m,'A5',c,op,n)
            groups.setdefault((m,'A5',op),[]).append((x,mid,p25,p75,c,n,count,row['rank']))
    # P16 mixed fragments have distinct query lengths, so its HC median
    # cannot be assigned to an 8192-row tile. P128 has three full 7680s.
    with A3.open() as f:
        for r in csv.DictReader(f):
            op={'_hc_combine_final_rowpair_kernel':'HCCombine',
                'UnionSparseGen':'Union'}.get(r['kernel'])
            if not op or r['case']=='P16':
                continue
            n={'P128':7680,'D16':128,'D128':96}[r['case']]
            x=_reference('Q4','A3',r['case'],op,n)
            y=float(r['median_us'])
            groups.setdefault(('Q4','A3',op),[]).append(
                (x,y,y,y,r['case'],n,int(r['calls']),r['rank']))
    return groups


@lru_cache(None)
def _fit(m,h,op):
    """Affine launch + useful bottleneck time. The spread uses observed
    rank/shape quartiles. Shape-wise brackets stay above the byte/vector floor.
    """
    groups=_anchors()
    src=next(k for k in ((m,h,op),('Q4',h,op),(m,'A5',op),('Q4','A5',op)) if k in groups)
    pts=groups[src]
    # Conservative lower bound for small-kernel dispatch, estimated from
    # Fill (A5) or plan-preparation (A3). Both are device spans, not gaps.
    launch=_tiny(src[1])
    xa,ya=zip(*[(x,y) for x,y,*rest in pts])
    # Estimate intercept from smallest and largest shape bins. If only
    # fixed-shape points are available the short launch proxy is retained.
    lo,hi=min(xa),max(xa)
    if hi>lo*1.5:
        tlo=median(y for x,y,*rest in pts if x==lo)
        thi=median(y for x,y,*rest in pts if x==hi)
        launch=max(launch,tlo-lo*(thi-tlo)/(hi-lo))
    launch=min(launch,min(ya))
    # A5 -> A3: use dimensionless time / floor ratio after subtracting
    # startup. Scale startup by the measured HC-combine intercept ratio.
    factor=1.
    if h!=src[1]:
        factor=_fit('Q4','A3','HCCombine')[1]/_fit('Q4','A5','HCCombine')[1]
    def ratio(j,q):
        # Use large-bin slopes when an intercept dominates tiny shapes.
        sample=[(r[j]-launch)/r[0] for r in pts if r[0]>=hi/2]
        return max(0. if op=='Lookup' else 1.,_pct(sample)[q])
    slope=(ratio(2,0),ratio(1,1),ratio(3,2))
    assert 0<slope[0]<=slope[1]<=slope[2],(src,slope)
    return src,launch*factor,slope


@lru_cache(None)
def _tiny(h):
    if h=='A5':
        return median(r[4] for x in _data()['ranks'] for r in x['bins'] if r[0]=='Launch')
    with A3.open() as f:
        return min(float(r['median_us']) for r in csv.DictReader(f)
                   if r['kernel']=='_prepare_commit_plan_kernel')


def evidence():
    out=[]
    for (m,h,op),pts in sorted(_anchors().items()):
        src,launch,slopes=_fit(m,h,op)
        for x,y,q1,q3,c,n,count,rank in pts:
            out.append(dict(model=m,hw=h,case=c,op=op,rank=rank,rows=n,calls=count,
                            fitted_launch_us=launch,fast=slopes[0],target=slopes[1],slow=slopes[2],
                            x=x,x_unit='host bytes' if op=='Lookup' else 'peak us',
                            median_us=y,q25_us=q1 if h=='A5' else None,q75_us=q3 if h=='A5' else None,
                            model_us=launch+x*slopes[1],
                            source='aux49_samples.json' if h=='A5' else 'a3_752t/auxiliary.csv'))
    return out


def parts(row,i):
    """One stage of useful work. Durations include the kernel launch intercept.

    Lower = a fused group's HBM/vector floor. Fast/target assume producer and
    consumer fuse (one launch, no intermediate write/read). Slow retains
    all standalone kernels and intermediate tensors. The affine price of
    each constituent uses its own calibrated traffic and arithmetic.
    """
    model,hw,t=row['model'],row['hw'],row['case']
    tp=row['tp']
    cfg=roof.config(model)
    begin,end=row['stage_layers'][i]
    last=end==cfg['num_hidden_layers']
    dec=t.startswith('D')
    b,q=row['b'],row['query']
    n=b*q
    history=row['history']
    full=cfg['layer_types'][begin:end].count('full_attention')
    linear=end-begin-full
    hidden=cfg['hidden_size']
    width=cfg['num_attention_heads']//tp*cfg['head_dim']
    ls=cfg['linear_num_value_heads']//tp
    index=cfg['indexer_head_dim']
    work=_work(model,hw,tp,dec)
    rows=[]
    draft=False

    def add(name,family,count,terms):
        """Each term is (operation, rows[, eliminated bytes/row])."""
        if count<=0:
            return
        bytes_=flops=host=elided=0.
        fixed=[]
        prices=[0.,0.,0.]
        standalone=0.
        anchors=set()
        for op,r,*saved in terms:
            if not r:
                continue
            payload,vec,ddr=work[op]
            saved=saved[0] if saved else 0.
            assert 0<=saved<=payload,(op,payload,saved)
            f=(payload-saved)*r
            v=vec*r
            bytes_+=f
            elided+=saved*r
            flops+=v
            host+=ddr*r
            (m,h,_),latency,coef=_fit(model,hw,op)
            anchors.add(m+'/'+h)
            fixed.append(latency)
            base=_floor(hw,payload*r,v)
            standalone+=latency+(max(base,r*ddr*coef[1]) if ddr else base*coef[1])
            for j in range(3):
                floor=_floor(hw,f if j<2 else payload*r,v)
                price=max(floor,r*ddr*coef[j]) if ddr else floor*coef[j]
                prices[j]+=price
        if not fixed:
            return
        floor=_floor(hw,bytes_,flops)
        fast,target,slow=[(p+(sum(fixed) if j==2 else max(fixed)))*count/1000
                          for j,p in enumerate(prices)]
        assert 0<floor*count/1000<=fast+1e-9 and fast<=target<=slow
        rows.append(dict(name=('draft_aux_' if draft else 'aux_')+name,
                         family='Draft' if draft else family,calls=count,
                         flops=flops*count,hbm_bytes=bytes_*count,host_bytes=host*count,
                         floor_ms=floor*count/1e3,fast_ms=fast,target_ms=target,slow_ms=slow,
                         launch_ms=max(fixed)*count/1e3,elided_bytes=elided*count,
                         standalone_ms=standalone*count/1000,slow_calls=len(fixed)*count,
                         source=','.join(sorted(anchors)),
                         kernels='+'.join(x[0] for x in terms)))

    def stack(tokens,layers,attn):
        local=ceil(tokens/tp)
        sp=local if (model,hw)==('Q38','A5') else tokens
        # Two gated residual outputs per transformer layer. TextGatedResidual
        # (including its pre-mixer RMS) is included with the HC projections.
        # Producer-consumer fusion only on the second residual, after the MoE.
        add('hc_combine','AuxHC',layers,[('HCCombine',sp)])
        add('merge_hc','AuxHC',layers,[('Merge',sp,2*hidden),('HCCombine',sp,2*hidden)])
        # Reuse one quantized normalized activation for QKV+indexer or GDN,
        # another for the shared expert. Router weights are projected in BF16.
        add('attention_input','Quant',layers,[('Quant',tokens)])
        add('shared_input','Quant',layers,[('Quant',sp)])
        # Count local packing/unpacking of useful rows only. EP wires and
        # HCCL launch costs are external. The Q38 P slope uses gathered
        # source rows, then applies it to only local rows in this layout.
        add('gate_topk','Route',layers,[('Topk',local)])
        add('local_dispatch','Route',layers,[('Dispatch',local)])
        add('local_combine','Route',layers,[('Combine',local)])
        add('qkv_prepare','Norm',attn,[('QKV',tokens)])
        # Index projection, compression, position and store. Fusions remove
        # intermediate BF16 rows but preserve position metadata and writeback.
        compressed=tokens/cfg['indexer_compress_ratio']
        if draft and hw=='A5':
            # LightningIndexerV2 in A5 MTP consumes BF16 instead of quantized
            # rows. Adjust the store payload to 2 B per scalar, not 33/32 B.
            add('index_query','Cache',attn,[('IndexNorm',tokens)])
            add('index_key','Cache',attn,[('Position',tokens,2*index),('Compress',tokens,2*index),
                                          ('IndexStore',compressed*2/(33/32))])
        else:
            add('index_query','Cache',attn,[('IndexNorm',tokens,2*index*cfg['indexer_n_heads']),
                                            ('IndexQuant',tokens*cfg['indexer_n_heads'],2*index)])
            add('index_key','Cache',attn,[('Position',tokens,2*index),('Compress',tokens,2*index),
                                          ('IndexQuant',compressed,2*index),('IndexStore',compressed)])
        if dec:
            add('decode_rows','Cache',attn,[('Pack',tokens),('DecodeRows',tokens)])
        else:
            add('union','Cache',attn,[('Pack',tokens),('Union',tokens)])
        # One source read only. The core attention estimate includes the KV
        # cache writes. A5 restores prior MXFP8 KV to BF16 for P and scatters
        # the current BF16 tile, except Q38 draft KV that is kept in BF16.
        add('kv_source','Cache',attn,[('Store',tokens)])
        if not dec and hw=='A5' and not (model=='Q38' and draft):
            if history:
                add('kv_restore','Cache',attn,[('Restore',history*b)])
            add('kv_scatter','Cache',attn,[('Scatter',tokens)])
        # Sigmoid/output multiply -> dynamic quantization for QSA output proj.
        add('qsa_gate_quant','Activation',attn,[('Sigmoid',tokens,2*width),
                                               ('Quant',tokens*width/hidden,2*hidden)])
    stack(n,end-begin,full)
    if linear:
        add('gdn_prep','Activation',linear,[('GdnPrep',n,4*ls),('AB',n,4*ls)])
        add('causal_conv','Activation',linear,[('Conv',n)])
        add('gdn_gate_norm','Norm',linear,[('GateNorm',n)])
    ple=sum(begin<=j<end for j in cfg['ple_layer_ids'])
    if ple:
        local=ceil(n/tp) if (model,hw)==('Q38','A5') else n
        add('ple_lookup','AuxPLE',ple,[('Ngram',n),('Lookup',n)])
        add('ple_gate','AuxPLE',ple,[('PleGate',local)])
        add('ple_conv','AuxPLE',ple,[('PleConv',n)])
        if dec:
            add('ple_writeback','AuxPLE',ple,[('PleCommit',n)])
    if last:
        add('head_norm','Norm',1,[('RMS',n)])
        if dec:
            add('verify_logits','Sampling',1,[('LogitStats',n),('Sample',n)])
            add('reject','Sampling',1,[('Reject',n)])
        elif history+q==(16384 if t=='P1' else 131072):
            add('greedy','Sampling',1,[('Argmax',b)])
        draft=True
        passes=row['mtp'] if dec else 1
        dn=b if dec else n
        wide=dec and row.get('first_draft_q',1)>1
        if wide:
            offset=len(rows)
            stack(b*row['first_draft_q'],1,1)
            add('mtp_norm','Norm',3,[('RMS',b*row['first_draft_q'])])
            for x in rows[offset:]:
                x['name']='first_'+x['name']
        stack(dn,passes-int(wide),passes-int(wide))
        add('mtp_norm','Norm',3*(passes-int(wide)),[('RMS',dn)])
        if dec:
            add('greedy','Sampling',passes,[('Argmax',dn)])
    return rows




def agrs_extra_ms(row,i):
    """Additional local work under the Q38 A5 gathered-token sensitivity.

    Dispatch and combination use the shape of the source list in this
    empirical model. Each sender contributes n/tp rows to a group of size
    ep=tp*dp. Wire time and router projection are external to this delta.
    """
    if (row['model'],row['hw'],row['case'][0])!=('Q38','A5','P'):
        return 0.
    n=row['query']*row['b']
    tp=row['tp']
    additional=max(0,n*row['dp']-ceil(n/tp))
    if not additional:
        return 0.
    begin,end=row['stage_layers'][i]
    repeats=end-begin+int(i==row['pp']-1)
    work=_work('Q38','A5',tp,False)
    extra=0.
    for op in ('Topk','Dispatch','Combine'):
        byt,flops,_=work[op]
        extra+=_floor('A5',byt,flops)*_fit('Q38','A5',op)[2][1]
    return extra*repeats*additional/1000


def validation():
    """Same shape, same source, no claim of an independent holdout.

    The measured sum includes only the selected kernel names. Compare it with
    the standalone model. The exclusive sum omits all multi-stream overlaps.
    """
    result=[]
    for rank in _data()['ranks']:
        m,c=rank['model'],rank['case']
        tp=1 if m=='Q4' else 2
        dec=c[0]=='D'
        slow=goal=fast=agrs=standalone=0.
        count=0
        for n,h,mult in rank['cycle_shapes']:
            q=3 if dec else n
            row=dict(model=m,case=c,hw='A5',tp=tp,dp=tp,ep=tp*tp,pp=1,
                     b=n//q,query=q,history=h if not dec else (16384 if c=='D1' else 131072)+512-q,
                     mtp=2 if dec else 0,first_draft_q=3 if dec else 1,
                     stage_layers=[[0,roof.config(m)['num_hidden_layers']]])
            assert row['b']*row['query']==n
            ops=parts(row,0)
            slow+=mult*sum(t['slow_ms'] for t in ops)
            standalone+=mult*sum(t['standalone_ms'] for t in ops)
            goal+=mult*sum(t['target_ms'] for t in ops)
            fast+=mult*sum(t['fast_ms'] for t in ops)
            agrs+=mult*agrs_extra_ms(row,0)
            count+=mult
        assert count==rank['cycles']
        raw=sum(r[2] for r in rank['occupancy'])
        exclusive=sum(r[3] for r in rank['occupancy'])
        result.append(dict(model=m,hw='A5',case=c,rank=rank['rank'],cycles=count,
                           measured_raw_ms=raw,measured_exclusive_ms=exclusive,
                           exclusive_share=rank['exclusive_share'],target_ms=goal/count,
                           route_extra_ms=agrs/count,like_route_ms=(goal+agrs)/count,
                           standalone_like_route_ms=(standalone+agrs)/count,
                           standalone_raw_error_pct=100*((standalone+agrs)/count/raw-1),
                           slow_like_route_ms=(slow+agrs)/count,fast_ms=fast/count,
                           same_route_raw_error_pct=100*((goal+agrs)/count/raw-1)))
    return result
