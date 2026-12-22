import unittest
from common49 import CASES,dataset as ds,engine
import attention49 as a


class AttentionTests(unittest.TestCase):
    def test_anchors(self):
        evidence=a.evidence()
        self.assertEqual(len(evidence),60)
        for r in evidence:
            self.assertGreater(r['ref_ms'],r['dispatch_ms'])
            self.assertGreaterEqual(r['vec'],0)
            if r['hw']=='A5' and r['case'][0]=='D' and r['model']=='Q4':
                self.assertIn('1152',r['ref_source'])
            if r['model']!=r['ref_model']:
                continue
            row=dict(hw=r['hw'],case=r['case'],model=r['model'],b=r['ref_b'],
                     tp=r['ref_tp'],history=r['ref_end']-r['ref_q'],query=r['ref_q'])
            p=a.estimate(row,r['op'],1)
            self.assertAlmostEqual(p['slow_ms'],r['ref_ms'],places=8)

    def test_all_stages(self):
        cases=set()
        for k,rows in ds.graphs().items():
            cases.add(k[:3])
            for r in rows:
                for i in range(r['pp']):
                    groups=a.parts(r,i)
                    self.assertEqual(len(groups),len({v['name'] for v in groups}))
                    drafts=[v['calls'] for v in groups if v['family']=='Draft']
                    self.assertEqual(drafts,[r['mtp'] or 1]*2 if i==r['pp']-1 else [])
                    for p in groups:
                        self.assertLessEqual(p['fast_bytes'],p['hbm_bytes'])
                        self.assertLessEqual(p['hbm_bytes'],p['slow_bytes'])
                        ts=[p[z+'_ms'] for z in ('floor','fast','target','slow')]
                        self.assertGreater(ts[0],0.)
                        for x,y in zip(ts,ts[1:]):
                            self.assertLessEqual(x,y+1e-9)
                        self.assertGreater(p['dispatch_ms'],0.)
        self.assertEqual(cases,set(CASES))

    def test_cache_and_index(self):
        for end,blocks in [(16384,1195.5),(131072,1906.5)]:
            self.assertAlmostEqual(a.expansion(end)*512,blocks)
        for h in ('A3','A5'):
            for m in ('Q4','Q38'):
                for tp in (1,2,4):
                    q=ds.MTPS[h]+1
                    g=a.work(m,h,tp,q,131584,12,True,'QSA')
                    width=g['metadata']['kv_storage']
                    self.assertEqual(width,1 if h=='A3' else 33/32)
                    draft=a.work(m,h,tp,1,131584,12,True,'QSA',True)
                    self.assertEqual(draft['metadata']['kv_storage'],
                                     2 if (m,h)==('Q38','A5') else width)
                    self.assertEqual(len(set(draft['traffic'])),1)
                    idx=a.work(m,h,tp,q,131584,12,True,'Indexer')
                    workload=12*sum(s//4 for s in range(131584-q+1,131584+1))
                    self.assertEqual(idx['metadata']['candidates'],workload)
                    self.assertEqual(idx['flops'],workload*1024)

    def test_acceptance(self):
        for m,h,c in CASES:
            if not c.startswith('D'):
                continue
            key=engine.anchor((m,h,c))
            row=ds.graphs()[key][0]
            variants=[a.estimate(dict(row,acceptance=x),'GDN',1) for x in (0,.75,1)]
            self.assertEqual(variants[1],a.estimate(row,'GDN',1))
            low,mid,high=variants
            self.assertEqual(low['accepted_span'],1)
            self.assertEqual(high['accepted_span'],row['query'])
            self.assertGreater(high['vector_flops'],low['vector_flops'])
            self.assertGreaterEqual(high['target_ms'],low['target_ms'])
            if h=='A3':
                self.assertGreater(high['hbm_bytes'],low['hbm_bytes'])
            else:
                self.assertEqual(high['hbm_bytes'],low['hbm_bytes'])
            with self.assertRaises(ValueError):
                a.estimate(dict(row,acceptance=1.01),'GDN',1)

    def test_snapshot(self):
        rows=a.SNAP['counters']
        self.assertEqual(len(rows),28)
        gdn={(r['model'],r['case']):r['n'] for r in rows if r['op']=='GDN'}
        for m,c,n in [('Q4','D1',41),('Q4','D2',68),('Q38','D1',41),('Q38','D2',55)]:
            self.assertEqual(gdn[m,c],n*(30 if m=='Q4' else 36*4))
        self.assertEqual(len(a.SNAP['drafts']),24)
        for r in a.SNAP['drafts']:
            if r['pass_no']==1:
                self.assertEqual(r['main_tokens'],r['draft_tokens'])
            else:
                self.assertGreater(r['main_tokens'],r['draft_tokens'])

    def test_first_draft(self):
        for case in CASES:
            k=engine.anchor(case)
            row=ds.graphs()[k][0]
            full=dict(row,first_draft_q=row['query'])
            parts=a.parts(full,row['pp']-1)
            drafts=[p for p in parts if p['family']=='Draft']
            for op in ['Indexer','QSA']:
                ops=[r for r in drafts if r['name'].endswith(op)]
                self.assertEqual(sum(p['calls'] for p in ops),row['mtp'] or 1)
                self.assertEqual(ops[0]['core_query'],row['query'])
                if row['mtp']:
                    self.assertEqual(ops[0]['calls'],1)
                    self.assertEqual(ops[1]['core_query'],1)
                if op=='Indexer':
                    self.assertTrue(all(x['index_operand']=='BF16' for x in ops))
            if row['mtp']:
                unit=a.parts(row,row['pp']-1)
                self.assertGreater(sum(p['target_ms'] for p in parts),sum(p['target_ms'] for p in unit))


if __name__=='__main__':
    unittest.main()
