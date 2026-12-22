"""Aggregate auxiliary kernels for 4.9 without extracting any raw files.

Inputs are the three A5 HC archives verified for 4.8. Keep durations, shapes
and exclusive shares only, no identifiers or timestamps. Readout is by physical
rank and workload. A marker pair delimits one cycle exactly as in 4.8.
"""
import csv
import hashlib
import json
import re
import runpy
import sys
import tarfile
from collections import defaultdict, Counter
from decimal import Decimal
from pathlib import Path
from statistics import median, quantiles

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'rerun4_8'
ARCHIVES=runpy.run_path(str(PRIOR/'kernels.py'))['ARCHIVES']
REF=json.loads((PRIOR/'kernel_profiles.json').read_text())
TYPES={
    '_hc_combine_final_rowpair_kernel':'HCCombine',
    'CausalConv1d':'Conv',
    '_layer_norm_fwd_1pass_kernel_npu':'GateNorm',
    'fused_gdn_projection_prepare_kernel':'GdnPrep',
    'fused_gdn_gating_kernel':'AB',
    'DynamicMxQuant':'Quant',
    'MoeGatingTopK':'Topk',
    'MoeInitRoutingV3':'Dispatch',
    'MoeFinalizeRoutingV2':'Combine',
    '_shared_expert_gate_add_kernel':'Merge',
    'split_qkv_rmsnorm_mrope_kernel':'QKV',
    '_qsa_rmsnorm_mrope_kernel':'IndexNorm',
    '_compress_qsa_groups_kernel':'Compress',
    '_quantize_qsa_indexer_kernel':'IndexQuant',
    '_store_qsa_key_position_rows_kernel':'Position',
    '_store_qsa_rows_kernel':'IndexStore',
    '_pack_qsa_group_indices_kernel':'Pack',
    'UnionSparseGen':'Union',
    '_prepare_qsa_gbsa_rows_kernel':'DecodeRows',
    '_restore_pages':'Restore',
    '_store_qsa_mxfp8_kv_kernel':'Store',
    '_scatter_current':'Scatter',
    'Sigmoid':'Sigmoid',
    '_lookup_quantized':'Lookup',
    '_ple_gate_kernel':'PleGate',
    '_ple_conv_kernel':'PleConv',
    '_ple_conv_spec_kernel':'PleConv',
    '_ple_conv_spec_writeback_kernel':'PleCommit',
    '_ple_ngram_ids_kernel':'Ngram',
    '_resample_kernel':'Sample',
    'ArgMaxV2':'Argmax',
    '_compute_local_logits_stats_kernel':'LogitStats',
    '_probabilistic_rejection_kernel':'Reject',
    'RmsNorm':'RMS',
    'Fill':'Launch',
}


def measure(stream,model,case,rank):
    ref,=[x for x in REF['ranks'] if (x['model'],x['case'],x['rank'])==(model,case,rank)]
    reader=csv.reader(line.decode('utf-8') for line in stream)
    header=next(reader)
    assert [header[j] for j in (5,8,9,14)]==['Type','Start Time(us)','Duration(us)','Input Shapes']
    marker='_expand_idx_mapping_kernel' if case[0]=='D' else '_prepare_pos_seq_lens_kernel'
    seq=[]
    times=defaultdict(list)
    exclusive=Counter()
    total=Counter()
    repeats=Counter()
    cycle=0
    calls=Counter()

    def close(end):
        nonlocal cycle
        begin=seq[0][0]
        cycle+=end-begin
        n=next(int(shape.split(',')[0]) for _,_,k,shape in seq if k=='QuantLightningIndexerV2')
        ep=next(shape for _,_,k,shape in seq if k=='_prepare_pos_seq_lens_kernel')
        active,slots,_=map(int,ep.split(';'))
        assert case[0]=='P' or n==3*(slots-1)
        # Explicitly exclude matrix, attention, HCCL and framework work.
        events=[]
        for a,d,k,shape in seq:
            op=TYPES.get(k)
            if d<=0 or a>=end:
                continue
            b=min(a+d,end)
            if op:
                tok=n
                if op=='Restore':
                    tok=128*int(shape.split(';')[1])
                elif op=='Quant':
                    tok=int(shape.split(',')[0])
                    if int(shape.split(';')[0].split(',')[1])!={'Q4':2048,'Q38':2560}[model]:
                        # Exclude differing widths from the calibration bin.
                        tok=0
                if op=='Launch':
                    tok=1
                if tok>0:
                    times[op,tok].append(d)
                if op=='Launch':
                    op=None
            if op:
                total[op]+=b-a
                calls[op]+=1
            events.append((a,1,op or 'other'))
            events.append((b,-1,op or 'other'))
        depth=0
        prev=begin
        running=Counter()
        for stamp,delta,op in sorted(events):
            if depth==1 and prev<stamp:
                exclusive[next(iter(running))]+=stamp-prev
            depth+=delta
            running[op]+=delta
            if not running[op]:
                del running[op]
            prev=stamp
        assert not running
        history=next((128*int(shape.split(';')[1]) for _,_,k,shape in seq
                      if k=='_restore_pages'),0)
        repeats[n,history]+=1

    seen=0
    for r in reader:
        kind=r[5]
        if kind==marker:
            seen+=1
            if seen>=3:
                close(int(Decimal(r[8].strip())*1000))
            seq=[]
        if seen>=2:
            seq.append((int(Decimal(r[8].strip())*1000),int(Decimal(r[9].strip())*1000),kind,r[14].strip('"')))
    count=sum(repeats.values())
    assert count==ref['cycles'] and abs(cycle/count/1e6-ref['mean_ms'])<1e-6
    exclusive.pop('other',None)
    assert 0<sum(exclusive.values())<=cycle
    # Keep enough information to re-fit individual shape anchors.
    bins=[]
    for (op,n),v in sorted(times.items()):
        lo,mid,hi=quantiles(v,n=4,method='inclusive') if len(v)>1 else (v[0],v[0],v[0])
        bins.append([op,n,len(v),lo/1e3,mid/1e3,hi/1e3])
    return dict(model=model,case=case,rank=rank,cycles=count,mean_ms=round(cycle/count/1e6,8),
                exclusive_share=round(sum(exclusive.values())/cycle,9),bins=bins,
                cycle_shapes=[[n,h,c] for (n,h),c in sorted(repeats.items())],
                occupancy=[[op,calls[op],round(total[op]/count/1e6,8),round(exclusive[op]/count/1e6,8)]
                           for op in sorted(total)])


def extract(root):
    ranks=[]
    for fn,(model,sha) in ARCHIVES.items():
        digest=hashlib.sha256()
        path=root/fn
        with path.open('rb') as stream:
            for block in iter(lambda:stream.read(1<<20),b''):
                digest.update(block)
        assert digest.hexdigest()==sha==REF['sha256'][fn]
        with tarfile.open(path,'r|gz') as archive:
            for item in archive:
                x=Path(item.name)
                if x.name!='kernel_details.csv' or not item.isfile():
                    continue
                stage,length,identity=x.parts[:3]
                case=stage+{'131072':'2','16384':'1'}[length]
                rank=re.match(r'dp[01]_pp0_tp[01]_',identity).group(0)[:-1]
                ranks.append(measure(archive.extractfile(item),model,case,rank))
    assert len(ranks)==len({(r['model'],r['case'],r['rank']) for r in ranks})==20
    return dict(sha256=REF['sha256'],bin_fields=['kernel','rows','calls','p25_us','median_us','p75_us'],
                occupancy_fields=['kernel','calls','raw_ms_per_cycle','exclusive_ms_per_cycle'],
                ranks=sorted(ranks,key=lambda r:(r['model'],r['case'],r['rank'])))


if __name__=='__main__':
    root=Path(sys.argv[1])
    dest=Path(sys.argv[2])
    data=extract(root)
    with dest.open('x',encoding='utf8') as f:
        ranks=data.pop('ranks')
        f.write(json.dumps(data,indent=2)[:-2]+',\n  "ranks":[\n')
        f.write(',\n'.join('    '+json.dumps(r) for r in ranks))
        f.write('\n  ]\n}\n')
