"""Optional offline snapshot extraction. No archive contents beyond selected aggregates."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from statistics import median
import sys
import tarfile

import common49
import kernels


def extract(folder, replay):
    output = dict(sha256={}, counts=[], counters=[])
    for t in (16384, 131072):
        path=replay/('result-%d.json'%t)
        data=json.loads(path.read_text())
        assert data['target']==t and data['layer'].endswith('.11.self_attn.attn')
        assert data['counts']['A']['p50']==512
        output['sha256'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
        output['counts'].append(dict(length=t, **data['counts']['C']))
    ops={'GenericBlockSparseAttention':'QSA','QuantLightningIndexerV2':'Indexer',
         'RecurrentGatedDeltaRule':'GDN','ChunkGatedDeltaRuleFwd':'GDN'}
    counters=['aic_mac_time(us)','aiv_vec_time(us)','aic_mte2_time(us)','aiv_mte2_time(us)']
    groups=defaultdict(list)
    drafts=defaultdict(list)
    for file,(m,sha) in kernels.ARCHIVES.items():
        path=folder/file
        digest=hashlib.sha256()
        with path.open('rb') as f:
            for piece in iter(lambda:f.read(1<<20),b''):
                digest.update(piece)
        assert digest.hexdigest()==sha
        output['sha256'][file]=sha
        with tarfile.open(path,'r|gz') as archive:
            for entry in archive:
                if Path(entry.name).name!='kernel_details.csv' or not entry.isfile():
                    continue
                phase,length=Path(entry.name).parts[:2]
                d=phase=='D'
                case=phase+{'16384':'1','131072':'2'}[length]
                marker='_expand_idx_mapping_kernel' if d else '_prepare_pos_seq_lens_kernel'
                steps=[]
                reader=csv.DictReader(line.decode() for line in archive.extractfile(entry))
                for r in reader:
                    if r['Type']==marker:
                        steps.append(defaultdict(list))
                    if steps and r['Type']=='LightningIndexerV2':
                        assert r['Input Data Types'].startswith('DT_BF16;DT_BF16;')
                        steps[-1]['BF16Indexer'].append(r)
                    elif r['Type'] in ops and steps:
                        steps[-1][ops[r['Type']]].append(r)
                for step in steps[1:-1]:
                    assert len(step['BF16Indexer'])==(2 if d else 1)
                    for j,r in enumerate(step['BF16Indexer']):
                        for op in ('QSA','Indexer'):
                            core=step[op][:10 if m=='Q4' else 12]
                            draft=r if op=='Indexer' else step[op][len(core)+j]
                            nq=lambda x:int(x['Input Shapes'].strip('"').split(',')[0])
                            assert nq(core[0])==nq(draft) or j==1
                            earlier=float(draft['Duration(us)'])
                            baseline=median(float(x['Duration(us)']) for x in core)
                            stats=[nq(core[0]),nq(draft),earlier/baseline,earlier,baseline]
                            drafts[m,case,op,j].append(stats)
                    for op in sorted(set(ops.values())):
                        n=(10 if m=='Q4' else 12)*(3 if op=='GDN' else 1)
                        assert len(step[op])==n+((2 if d else 1) if op=='QSA' else 0)
                        for i,r in enumerate(step[op]):
                            if i>=n and not d:
                                continue
                            duration=float(r['Duration(us)'])
                            ratios=[float(r[k])/duration for k in counters]
                            groups[m,case,op if i<n else 'draft_QSA'].append([duration,*ratios])
    for (m,c,op),samples in sorted(groups.items()):
        time,mac,vec,cube_mte,vec_mte=map(median,zip(*samples))
        output['counters'].append(dict(model=m,case=c,op=op,n=len(samples),observed_us=time,
                                       mac=mac,vec=vec,cube_mte=cube_mte,vec_mte=vec_mte))
    output['drafts']=[]
    for (m,c,op,j),samples in sorted(drafts.items()):
        main,draft,ratio,draft_us,main_us=map(median,zip(*samples))
        output['drafts'].append(dict(model=m,case=c,op=op,pass_no=j+1,n=len(samples),
                                     main_tokens=main,draft_tokens=draft,ratio=ratio,
                                     draft_us=draft_us,main_us=main_us))
    return output


if __name__=='__main__':
    print(json.dumps(extract(*map(Path,sys.argv[1:])),indent=2))
