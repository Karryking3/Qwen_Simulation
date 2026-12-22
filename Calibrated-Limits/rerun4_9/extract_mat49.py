"""Regenerate an anonymized, main-layer-only set of A5 matrix measurements.

python3 -B extract_mat49.py /path/to/profiling > matrix_a5.json
Uses the same raw tar SHA and cycle guards as rerun4_8/kernels.py.
"""
import csv
import hashlib
import json
import sys
import tarfile
from collections import defaultdict
from pathlib import Path
from statistics import median

import common49
import kernels


def measure(stream, model, case):
    d = case.startswith('D')
    marker = '_expand_idx_mapping_kernel' if d else '_prepare_pos_seq_lens_kernel'
    reader = csv.reader(x.decode() for x in stream)
    head = next(reader)
    assert [head[j] for j in (5, 9, 14, 23, 38)] == [
        'Type', 'Duration(us)', 'Input Shapes', 'aic_mac_time(us)', 'aiv_vec_time(us)']
    h, e, f, layers = (2048, 256, 512, 40) if model == 'Q4' else (2560, 512, 640, 48)
    tp = 1 if model == 'Q4' else 2
    gdn = 12288 if model == 'Q4' else 8192
    qkv = 9216 if model == 'Q4' else 6656
    batches = []
    for r in reader:
        kind, shape = r[5], r[14].strip('"').split(';')
        if kind == marker:
            batches.append(defaultdict(list))
        if not batches:
            continue
        op = None
        if kind == 'TextGatedResidual' and len(shape) == 5:
            op = 'HC'
        elif kind == 'MatMulV3':
            if len(shape[1].split(',')) != 2:
                continue
            n, k = map(int, shape[1].split(','))
            op = {e: 'Router', 1: 'shared_gate', h: 'GDN_out', 64 if model=='Q4' else 48: 'GDN_gate',
                  5*h: 'PLE', 248320//tp: 'Head'}.get(n)
        elif kind == 'QuantBatchMatmulV3':
            n = int(shape[2].split(',')[1])
            op = {gdn:'GDN_in', qkv:'QKV', 2*f:'Shared_up', h:'QSA_out', 640:'Index_proj'}.get(n)
            if op == 'QSA_out' and int(shape[0].split(',')[1]) == f:
                op = 'Shared_down'
        elif kind == 'GroupedMatmul':
            op = {h:'GMM1', f:'GMM2'}[int(shape[0].split(',')[1])]
        elif kind == 'SwigluGroupQuant':
            op = 'swiglu' if shape[-1] else 'shared_swiglu'
        if op:
            t, cube, vec = (float(r[j]) if r[j] not in ('N/A','') else 0. for j in (9,23,38))
            batches[-1][op].append((int(shape[0].split(',')[-2]), t, cube, vec))

    groups = defaultdict(list)
    for batch in batches[1:-1]:
        n = batch['GDN_in'][0][0]
        for op, group in batch.items():
            count = (layers*2 if op=='HC' else 1 if op in ('Head','PLE') else
                     layers//4 if op in ('QKV','QSA_out','Index_proj') else
                     layers*3//4 if op.startswith('GDN') else layers)
            if len(group) < count:
                raise ValueError((model,case,op,len(group),count))
            # One cycle, use only backbone calls. GMM shapes are often
            # dispatch capacities. The matrix model uses balanced real rows.
            terms = group[:count]
            if op not in ('GMM1','GMM2','swiglu','Head'):
                local = op in ('HC','Router','shared_gate','shared_swiglu','Shared_up','Shared_down','PLE')
                expected = (n+tp-1)//tp if local else n
                assert all(abs(g[0]-expected)<tp for g in terms), (case,op,n,terms[0])
            groups[op,n,terms[0][0]].append([median(x[j] for x in terms) for j in range(1,4)])
    stats = [[op,n,s,len(samp),*[round(median(x),6) for x in zip(*samp)]]
             for (op,n,s),samp in sorted(groups.items())]
    return len(batches)-2,stats


def extract(folder):
    data=[]
    for name,(model,sha) in kernels.ARCHIVES.items():
        path=folder/name
        dig=hashlib.sha256()
        with path.open('rb') as f:
            for block in iter(lambda:f.read(1<<20),b''):
                dig.update(block)
        assert dig.hexdigest()==sha
        with tarfile.open(path,'r|gz') as z:
            for entry in z:
                p=Path(entry.name)
                if p.name != 'kernel_details.csv' or not entry.isfile():
                    continue
                phase,length,ident=p.parts[:3]
                case=phase+{'16384':'1','131072':'2'}[length]
                rank='_'.join(ident.split('_')[:3])
                count,rows=measure(z.extractfile(entry),model,case)
                expected,=[t for t in kernels.profile_evidence()
                           if (t['model'],t['case'],t['rank'])==(model,case,rank)]
                assert count==expected['cycles']
                data.extend([[model,case,rank,*r] for r in rows])
    return dict(sha256={k:v[1] for k,v in kernels.ARCHIVES.items()},columns=[
        'model','case','rank','op','verify_or_prompt','rows_or_capacity','cycles','us','mac_us','vec_us'],
        samples=sorted(data))


if __name__=='__main__':
    print(json.dumps(extract(Path(sys.argv[1]))))
