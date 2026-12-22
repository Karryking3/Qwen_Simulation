"""Wall-time exposure of extra A5 kernel types, on the same marker windows."""
from collections import Counter
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile
from common49 import HERE
from extract_aux49 import TYPES
import kernels


def bucket(name):
    if name in ('_compress_qsa_groups_norm_mrope_store_segments_kernel',
                'press_qsa_groups_norm_mrope_store_segments_kernel',
                '_hc_combine_final_norm_segmented_kernel','_qsa_sigmoid_mul_kernel',
                '_pack_qsa_group_indices_and_store_kv_kernel','_ple_conv_writeback_kernel',
                '_grouped_gemma_rmsnorm_kernel'):
        return 'aux'
    if name in ('_hc_down_silu_inject_kernel','_hc_gate_mix_kernel','_hc_silu_kernel'):
        return 'matrix'
    if name in TYPES and name!='Fill':
        return 'aux'
    if name.startswith(('hcom','Hcom','HCCL','MoeDistribute')):
        return 'wire'
    if name in ('MatMulV3','QuantBatchMatmulV3','TextGatedResidual','GroupedMatmul','SwigluGroupQuant'):
        return 'matrix'
    if name in ('GenericBlockSparseAttention','QuantLightningIndexerV2','LightningIndexerV2',
                'ChunkGatedDeltaRuleFwd','RecurrentGatedDeltaRule'):
        return 'attention'
    return 'unpriced'


def measure(stream,model,case,rank):
    start='_expand_idx_mapping_kernel' if case[0]=='D' else '_prepare_pos_seq_lens_kernel'
    rows=csv.reader(x.decode() for x in stream)
    header=next(rows)
    assert header[8:10]==['Start Time(us)','Duration(us)']
    markers=[]
    ev=[]
    for r in rows:
        ts=int(Decimal(r[8].strip())*1000)
        dt=int(Decimal(r[9].strip())*1000)
        if r[5]==start:
            markers.append(ts)
        if dt>0 and len(markers)>1:
            ev.append((ts,1,r[5]))
            ev.append((ts+dt,-1,r[5]))
    left,right=markers[1],markers[-1]
    count=len(markers)-2
    clock=left
    live=Counter()
    assigned=Counter()
    names=Counter()
    for ts,sign,op in sorted(ev):
        if ts<left:
            continue
        until=min(right,ts)
        if until>clock:
            groups={bucket(n) for n in live}
            known=groups-{'unpriced'}
            label=('idle' if not groups else 'unpriced' if not known else
                   next(iter(known)) if len(known)==1 else 'overlap')
            assigned[label]+=until-clock
            if label=='unpriced':
                names[sorted(live)[0] if len(live)==1 else 'mixed']+=until-clock
        if ts>=right:
            break
        live[op]+=sign
        if live[op]==0:
            del live[op]
        clock=until
    ref,=[r for r in kernels.profile_evidence() if (r['model'],r['case'],r['rank'])==(model,case,rank)]
    assert count==ref['cycles'] and abs((right-left)/count/1e6-ref['mean_ms'])<1e-5
    assert sum(assigned.values())==right-left
    return dict(model=model,case=case,rank=rank,cycles=count,mean_ms=(right-left)/count/1e6,
                **{k+'_ms':v/count/1e6 for k,v in assigned.items()},
                fraction=assigned['unpriced']/(right-left),
                names={k:v/count/1e6 for k,v in names.most_common()})


def extract(folder):
    data=[]
    for name,(model,sha) in kernels.ARCHIVES.items():
        path=folder/name
        h=hashlib.sha256()
        with path.open('rb') as f:
            for b in iter(lambda:f.read(1<<20),b''):
                h.update(b)
        assert h.hexdigest()==sha
        with tarfile.open(path,'r|gz') as tar:
            for item in tar:
                p=Path(item.name)
                if p.name!='kernel_details.csv' or not item.isfile():
                    continue
                role,length,id_=p.parts[:3]
                rank=re.match(r'dp[01]_pp0_tp[01]',id_).group(0)
                data.append(measure(tar.extractfile(item),model,role+{'16384':'1','131072':'2'}[length],rank))
    assert len(data)==20
    return sorted(data,key=lambda v:(v['model'],v['case'],v['rank']))


def evidence():
    return json.loads((HERE/'coverage49.json').read_text())


if __name__=='__main__':
    rows=extract(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x') as f:
        json.dump(rows,f,indent=2)
        f.write('\n')
