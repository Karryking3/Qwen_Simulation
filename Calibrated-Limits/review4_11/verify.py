"""Reconcile every published value and test the two suspected counting issues."""
from itertools import permutations
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse,unquote
import re
import sys
from math import factorial
from bridge import (ds, HERE, RES, key, GROUPS, CASES, SUMMARY, gpu, check_io,
                    p_eval, close)
from common49 import comm,roof
from attention49 import sparse_tiles
from report import R, items, selected, report, COLUMNS, LABELS


def attribution():
    groups=defaultdict(dict)
    for row in ds.read(R/'coalitions.csv'):
        groups[key(row)][int(row['mask'])]=float(row['tps'])
    for x in items:
        c=key(x)
        values=groups[c]
        assert len(values)==64
        # Independent direct permutation average, without subset coefficients.
        a=[0.]*len(GROUPS)
        for seq in permutations(range(len(a))):
            prev=0
            for i in seq:
                nxt=prev|(1<<i)
                a[i]+=values[nxt]-values[prev]
                prev=nxt
        for g,v in zip(GROUPS,a):
            close(x[g],v/factorial(len(a)))
        for field in COLUMNS:
            close(float(x[field])*100/float(x['observed']),x[field+'_pp'])
        subtotal=sum(float(x[n]) for n in COLUMNS if n!='mtp')
        close(float(x['observed'])+subtotal,x['actual'])
        close(float(x['actual'])+float(x['mtp']),x['fixed75'])
        if x['observed_clients']!=x['common_clients']:
            assert c==('Q38','A5','D2') and x['common_clients']=='154'
        for mode in ('actual','fixed75'):
            v=selected(x,mode)
            close(v['target']['tps'],x[mode])
            for group in LABELS:
                assert 'slow_'+group in v
            for name in ('joint','no_ep_overlap','aux_unfused','no_extra_kv_reuse'):
                assert float(v[name]['loss_pct'])>=-1.e-6
            assert float(v['target']['ms'])<ds.GATES[c[2]]
    print('20 × 720 orders, 20 × 2 upstream endpoints, two closed sums per case')


def layouts():
    eligible=defaultdict(list)
    for row in ds.read(R/'stress_layouts.csv'):
        assert float(row['ms'])<ds.GATES[row['case']]
        eligible[key(row),row['mode'],row['test']].append(float(row['tps']))
    for row in ds.read(R/'stress.csv'):
        vals=eligible.pop((key(row),row['mode'],row['test']))
        close(max(vals),row['tps'])
        value=float(row['tps'])
        close(100*(1-value/float(row['reference_tps'])),row['loss_pct'])
        close(100*(value/float(row['observed'])-1),row['vs_obs_pct'])
    assert not eligible
    print('All sensitivity layout winners verified')


def geometry():
    for q,visible,billed in [(4,8198,8192),(3,6149,6144)]:
        v,_,k,*_=sparse_tiles(q,16896,True)
        assert (v,k)==(visible,billed)
    for c in CASES:
        if c[1]!='A3' or c[2][0]!='P':
            continue
        r=SUMMARY[c]
        k,=[k for k in ds.graphs() if k[:3]==c and gpu.layout(k)==r['layout']]
        width=roof.config(k[0])['hc_count']
        bw=comm._link(k[1],k[4]*k[6])[1]
        stages=gpu.prefill(k)[1]
        times=[z['target']+(width-1)*z['pp_bytes']/bw for z in stages]
        val=p_eval(k,times)['tps']
        if c==('Q38','A3','P1'):
            close(val,14915.16351,.01)
        print('PP width',c,round(val,3))


def publish_check(note):
    out=HERE/'tables'
    a=ds.read(out/'decomposition_4_11.csv')
    b=ds.read(out/'sensitivity_4_11.csv')
    assert (len(a),len(b))==(20,40)
    for i,r in enumerate(items):
        for j,mode in enumerate(('actual','fixed75')):
            entry=b[2*i+j]
            close(entry['目标TPS每卡'],r[mode])
            close(entry['同时取消三项TPS每卡'],selected(r,mode)['joint']['tps'])
            close(a[i]['同采信率TPS每卡' if not j else '固定75%TPS每卡'],r[mode])
    text=note.read_text()
    assert text==report(out.resolve())
    targets=re.findall(r'\]\((file://[^)]+)\)',text)
    for dest in targets:
        assert Path(unquote(urlparse(dest).path)).is_file(),dest
    for link in re.findall(r'\[\[([^|\]]+)',text):
        assert (note.parent/(link+'.md')).exists(),link
    blocks=[p.splitlines() for p in text.split('\n\n') if p.startswith('|')]
    assert [len(b)-2 for b in blocks]==[20,20,20,8,15,20]
    for block in blocks:
        assert len({s.count('|') for s in block})==1
    for idx in (0,1,2,5):
        assert sum('†' in row for row in blocks[idx])==1
    print('CSV 20 + 40, 6 Markdown tables,',len(targets),'file links, and Obsidian references verified')


if __name__=='__main__':
    attribution()
    layouts()
    geometry()
    if len(sys.argv)>1:
        publish_check(Path(sys.argv[1]))
