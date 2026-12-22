"""Shape-dependent 4.9 main and draft linear costs per rank, in milliseconds.

Dequantization uses the hardware's 8-bit matrix path. Per-invocation rates
come from large compute-limited projections and streaming large matrices
at decode. The service time of a narrow projection is a proxy for a kernel
floor, already included in the cost. No global speedup is applied.

HC and grouped kernels have additional vector work; scale AIV work from
matching measured activations, keeping it off the pure matrix denominator.
Times assume no extra HBM scratch traffic beyond the explicit boundaries.
"""
from collections import defaultdict
from functools import lru_cache
import json
import math
from statistics import median,quantiles

from common49 import HERE,ROOT,dataset,roof

# Rank-local hardware. A3 die profiler, 32-core C486T archive.
CORES={'A3':24,'A5':32}
TILES=((16,128),(32,128),(64,64),(64,128),(128,128),(128,256))
OPS8={'QKV','QSA_out','Index_proj','GDN_in','Shared_up','Shared_down','GMM1','GMM2'}
SPECIAL={'HC','GMM1','GMM2','Shared_up','Shared_down'}


@lru_cache(None)
def _expert(tokens,model,tp,dp):
    """Exact expected touched experts and padded M rows after independent top-k.

    A particular expert receives binomial(tokens*dp, k/E) rows. Use the
    distribution of its residue mod 16 to compute padding without padding
    the *mean* load. Active groups use the real count, not dispatch capacity.
    """
    m=roof.config(model)
    e,top=m['num_experts'],m['num_experts_per_tok']
    p=top/e
    local=e//(tp*dp)
    trials=tokens*dp
    touched=local*(-math.expm1(trials*math.log1p(-p)))
    rows=trials*p*local
    def fold(a,b):
        v=[0.]*16
        for i,x in enumerate(a):
            if x:
                for j,y in enumerate(b):
                    v[(i+j)%16]+=x*y
        return v
    a=[1.]+[0.]*15
    b=[1-p,p]+[0.]*14
    while trials:
        if trials%2:
            a=fold(a,b)
        trials//=2
        if trials:
            b=fold(b,b)
    padding=local*sum((16-j)*a[j] for j in range(1,16))
    return rows,touched,rows+padding


@lru_cache(None)
def _tile(hw,rows,k,n,is8,grouped):
    """Schedule a full last wave per core. GMM rows already include tails.

    A 16-row grouped work unit can pack tiles from distinct experts onto one
    core, never into one MMA. K and N tails are included as executed work.
    """
    cores=CORES[hw]
    kw=32 if is8 else 16
    kp=math.ceil(k/kw)*kw
    candidates=[]
    for tm,tn in TILES:
        if grouped and tm!=16:
            continue
        tiles_m=rows/tm if grouped else math.ceil(rows/tm)
        per_wave=cores*tm*tn
        waves=math.ceil(tiles_m*math.ceil(n/tn)/cores-1.e-10)
        work=waves*per_wave*kp*2
        candidates.append((work,-tm*tn,tm,tn,waves))
    work,_,tm,tn,waves=min(candidates)
    return work,tm,tn,waves


def _matrix(model,hw,tp,dp,tokens,op,raw=False):
    """Return per-call shape and traffic for a fused or profiled kernel."""
    m=roof.config(model)
    h,f,e=m['hidden_size'],m['moe_intermediate_size'],m['num_experts']
    shared=m['shared_expert_intermediate_size']
    count=m['hc_count']
    hc=h*count
    nr=m['hc_lowrank']
    proj=m['linear_num_value_heads']//tp*m['linear_value_head_dim']
    gdn_in=2*(m['linear_num_key_heads']//tp*m['linear_key_head_dim']+proj)
    q=m['num_attention_heads']//tp*m['head_dim']
    kv=max(1,m['num_key_value_heads']//tp)*m['head_dim']
    idx=(m['indexer_n_heads']+m['indexer_kv_heads'])*m['indexer_head_dim']
    # Preserve the measured Q38 A5 sequence-parallel HC and shared MLP.
    sp=model=='Q38' and hw=='A5'
    local=math.ceil(tokens/tp)
    attn_m=tokens
    dense=local if sp else tokens
    sh=shared if sp else shared//tp
    shapes={
        'GMM1':(tokens,h,2*f), 'GMM2':(tokens,f,h),
        'Shared_up':(dense,h,2*sh), 'Shared_down':(dense,sh,h),
        'shared_gate':(local,h,1),'Router':(local,h,e),
        'GDN_in':(tokens,h,gdn_in),'GDN_out':(tokens,proj,h),
        'GDN_gate':(tokens,h,2*m['linear_num_value_heads']//tp),
        'QKV':(attn_m,h,2*q+2*kv),'QSA_out':(attn_m,q,h),
        'Index_proj':(attn_m,h,idx),
        # Fused PLE key projection has hc columns; value has h.
        'PLE':(dense,m['ple_embed_dim'],hc+h),
        'HC':(dense,hc,nr),
        'Head':(tokens,h,m['vocab_size']//tp),
        # MTP consumes one embedding and all HC streams (mtp.py).
        'fc_hidden':(count*tokens,h,h//tp),'fc_embedding':(tokens,h,h//tp),
    }
    rows,k,n=shapes[op]
    w8,w4=(1.,.5) if hw=='A3' else (33/32,17/32)
    quant=op in OPS8
    width=w8 if quant else 2.
    grouped=op in ('GMM1','GMM2')
    touched=1.
    mpad=rows
    if grouped:
        rows,touched,mpad=_expert(tokens,model,tp,dp)
        weights=touched*(k*n*w4+(12*n if hw=='A3' else 0.))
    else:
        weights=width*k*n
    acts=rows*(k*width+n*(4 if op=='Router' or (raw and hw=='A3' and op=='Shared_up') else 2))
    if (op in ('GMM1','Shared_up') and not raw) or (raw and op=='GMM1' and hw=='A3'):
        # Fused gated activation directly writes the narrower quantized input.
        acts=rows*(k*width+n/2*w8)
    flops=2*rows*k*n
    tiled,tm,tn,waves=_tile(hw,mpad,k,n,quant,grouped)
    if op=='HC':
        # Down and up share an on-chip low-rank intermediate. The combined
        # output kernel is charged by aux49. No additional HC gate result here.
        flops*=2
        weights=2*width*k*n+width*count*k
        acts=width*rows*(hc+h+count)
        extra=_tile(hw,rows,n,k,False,False)
        tiled+=extra[0]
        waves+=extra[-1]
    # Tiny projection tail is modeled by matmul coverage and the measured
    # narrow-call floor, the latter includes dispatch and pipeline draining.
    tera=roof.PEAK[hw][0 if quant else 1]
    hbm=roof.PEAK[hw][3]*(2**40)
    assert rows>0 and flops<=tiled+1.e-5
    return dict(rows=rows,k=k,n=n,bits=8 if quant else 16,flops=flops,
                hbm_bytes=weights+acts,weights_bytes=weights,activation_bytes=acts,
                experts=touched if grouped else 0,padded_rows=mpad,
                tile_m=tm,tile_n=tn,waves=waves,padded_flops=tiled,
                compute_us=flops/(tera*1.e6),tiled_us=tiled/(tera*1.e6),
                memory_us=(weights+acts)*1.e6/hbm)


@lru_cache(None)
def _samples():
    data=[]
    def obs(model,hw,case,rank,op,tokens,us,mac,vec,cycles,capacity):
        tp=2 if hw=='A5' and model=='Q38' else 1
        dp=(2 if model=='Q38' or hw=='A3' and case.startswith('D') else 1)
        n=tokens if op!='Head' else capacity
        shape=_matrix(model,hw,tp,dp,n,op,True)
        compute=shape['compute_us']
        io=shape['memory_us']
        # These are service ratios, not counter-based FLOP/byte measurements.
        data.append(dict(model=model,hw=hw,case=case,rank=rank,op=op,tokens=tokens,
            capacity=capacity,actual_us=us,mac_us=mac,vec_us=vec,cycles=cycles,
            compute_share=compute/us,byte_share=io/us,**shape))
    name={'P16':'P1','P128':'P2','D16':'D1','D128':'D2'}
    for r in dataset.read(ROOT/'a3_752t/operators.csv'):
        if r['op'] in ('QSA','GDN','GDN_commit','Indexer'):
            continue
        n=int(r['q'])*int(r['graph_batch'])
        obs('Q4','A3',name[r['case']],r['rank'],r['op'],n,float(r['actual_us']),
            float(r['aic_mac_time(us)']),float(r['aiv_vec_time(us)']),int(r['rank_steps']),None)
    saved=json.loads((HERE/'matrix_a5.json').read_text())
    for m,case,rank,op,n,capacity,count,us,mac,vec in saved['samples']:
        if op in ('swiglu','shared_swiglu'):
            continue
        obs(m,'A5',case,rank,op,n,us,mac,vec,count,capacity)
    assert len(set(x['rank'] for x in data if x['hw']=='A5'))==4
    return data



def _range(v):
    a,b,c=quantiles(v,n=4,method='inclusive') if len(v)>1 else v*3
    return a,b,c


@lru_cache(None)
def _rates(model,hw):
    """Each op casts one vote, independent of number of repeats/ranks.

    A3 transfers Q4 attainable rates, A5 uses same model. For dominant large
    matrices use quartiles of measured useful compute utilization. Bandwidth
    uses similarly measured bytes/time for >=8 MiB bandwidth-dominant calls.
    Measured performance of an existing op is retained when it is higher
    than a peer rate. No switch to the old 1536-block A5 D captures.
    """
    who='Q4' if hw=='A3' else model
    values=defaultdict(lambda:defaultdict(list))
    for r in _samples():
        if r['hw']!=hw or r['model']!=who:
            continue
        op=r['op']
        if r['case'].startswith('P') and r['tokens']>=2048:
            if r['compute_us']>=r['memory_us'] and op in (
                    'GDN_out','GDN_in','QKV','QSA_out','Index_proj','Shared_up','PLE','Router'):
                values['cube'+str(r['bits'])][op].append(min(1.,r['compute_share']))
            if op in SPECIAL:
                values['vector'][op].append(r['vec_us']/r['rows']/r['n'])
        if r['case'].startswith('D'):
            if op in ('shared_gate','GDN_gate','Router','Index_proj','Shared_up','Shared_down'):
                values['launch'][op].append(r['actual_us'])
            if (r['hbm_bytes']>=8*2**20 and r['memory_us']>=r['compute_us'] and op!='HC'):
                values['hbm'][op].append(min(1.,r['byte_share']))
    if hw=='A5':
        # Includes vector part of the fused SwiGLU epilogue. For Q38 GMM
        # the row capacity can overstate actual work, use balanced routing.
        raw=json.loads((HERE/'matrix_a5.json').read_text())
        m=roof.config(model)
        tp=2 if who=='Q38' else 1
        for mod,case,rank,op,n,cap,count,us,mac,vec in raw['samples']:
            if mod==who and case.startswith('P') and n>=2048 and op in ('swiglu','shared_swiglu'):
                rows=n/tp*(m['num_experts_per_tok'] if op=='swiglu' else 1)
                values['gated']['GMM1' if op=='swiglu' else 'Shared_up'].append(
                    vec/(rows*2*m['moe_intermediate_size']))
    else:
        # No separate A3 shared SwiGLU counter: upper proxy the routed
        # fused kernel's per-output vector demand (includes dequantization).
        values['gated']['Shared_up']=values['vector']['GMM1']
    projected=[]
    for j in range(3):
        x={}
        for bucket in ['cube8','cube16','hbm']:
            own={k:_range(v)[j] for k,v in values[bucket].items()}
            x[bucket]=_range([median(v) for v in values[bucket].values()])[j]
            x[bucket+'_by_op']=own
        # Keep the quickest narrow dense projection as a single-call time
        # floor, not an additive host overhead.
        x['launch']=min(_range(v)[2-j] for v in values['launch'].values())
        x['vec']={op:sum(_range(values[key][op])[2-j] for key in ('vector','gated')
                       if op in values[key]) for op in SPECIAL}
        projected.append(x)
    return projected


def evidence():
    out=[]
    for model in ['Q4','Q38']:
        for hw in ['A3','A5']:
            for label,v in zip(('slow','target','fast'),_rates(model,hw)):
                data=dict(model=model,hw=hw,scenario=label,rates_from='Q4' if hw=='A3' else model,
                          cube8=v['cube8'],cube16=v['cube16'],mbu=v['hbm'],launch_us=v['launch'])
                for family in ('cube8_by_op','cube16_by_op','hbm_by_op','vec'):
                    for op,value in sorted(v[family].items()):
                        data[family+'_'+op]=value
                out.append(data)
    return out


def samples():
    return [dict(r) for r in _samples()]


@lru_cache(None)
def _one(m,hw,tp,dp,n,op):
    a=_matrix(m,hw,tp,dp,n,op)
    cube='cube'+str(a['bits'])
    floor=max(a['compute_us'],a['memory_us'])
    a['floor_us']=floor
    for i,(scenario,rates) in enumerate(zip(('slow','target','fast'),_rates(m,hw))):
        c=max(rates[cube],rates[cube+'_by_op'].get(op,0.))
        u=max(rates['hbm'],rates['hbm_by_op'].get(op,0.))
        tc=a['tiled_us']/c
        tm=a['memory_us']/u
        tv=rates['vec'].get(op,0.)*a['rows']*a['n']
        # Pessimistic path serializes specialized vector work. Target assumes
        # a pipelined tile stream, retaining one unhidden wave of the shorter
        # pipe at the boundary. Fast assumes a fully overlapped epilogue.
        tail=min(tc,tv)*(1 if i==0 else 1/a['waves'] if i==1 else 0.)
        t=max(rates['launch'],tm,max(tc,tv)+tail)
        a[scenario+'_us']=t
        if scenario=='target':
            a.update(achievable_cube=c,achievable_mbu=u,target_vec_us=tv,
                     launch_floor_us=rates['launch'],target_cube_us=tc,
                     target_hbm_us=tm,vector_tail_us=tail)
    assert 0<floor<=a['fast_us']+1.e-6 and a['fast_us']<=a['target_us']<=a['slow_us']
    return a


def parts(row,i):
    """Per-stage totals. Shape metadata and microseconds are per invocation."""
    model,hw,tp,dp=(row[k] for k in ('model','hw','tp','dp'))
    conf=roof.config(model)
    first,end=row['stage_layers'][i]
    layers=conf['layer_types'][first:end]
    linear=layers.count('linear_attention')
    full=layers.count('full_attention')
    last=end==conf['num_hidden_layers']
    decode=row['case'].startswith('D')
    q,b=row['query'],row['b']
    prompt=16384 if row['case']=='P1' else 131072
    result=[]
    def add(op,family,occ,n,scope=''):
        if not occ:
            return
        x=dict(_one(model,hw,tp,dp,n,op))
        for col in ('flops','padded_flops','hbm_bytes','weights_bytes','activation_bytes'):
            x[col]*=occ
        for scenario in ('floor','slow','target','fast'):
            x[scenario+'_ms']=x[scenario+'_us']*occ/1000
        result.append(dict(name=scope+op,family='Draft' if scope else family,calls=occ,**x))
    def body(count,attention,ntok,repeats,scope=''):
        for op,family in [('GMM1','GMM1'),('GMM2','GMM2'),('Router','Router'),
                          ('Shared_up','Shared'),('Shared_down','Shared'),('shared_gate','Shared')]:
            add(op,family,count*repeats,ntok,scope)
        for op in ('QKV','QSA_out','Index_proj'):
            add(op,'Projection',attention*repeats,ntok,scope)
        add('HC','HC',(2*count+int(last))*repeats,ntok,scope)
    n=b*q
    body(len(layers),full,n,1)
    for op in ('GDN_in','GDN_out','GDN_gate'):
        add(op,'Projection',linear,n)
    add('PLE','PLE',sum(first<=j<end for j in conf['ple_layer_ids']),n)
    if last:
        if decode or row['history']+q==prompt:
            add('Head','Head',1,n if decode else b)
        repeats=row['mtp'] if decode else 1
        d=b if decode else n
        wide=decode and row.get('first_draft_q',1)>1
        for prefix,tokens,num in [('first_draft_',b*row.get('first_draft_q',1),int(wide)),
                                  ('draft_',d,repeats-int(wide))]:
            if num:
                body(1,1,tokens,num,prefix)
                for op in ('fc_embedding','fc_hidden'):
                    add(op,'Draft',num,tokens,prefix)
        if decode:
            add('Head','Draft',repeats,b,'draft_')
    return result
