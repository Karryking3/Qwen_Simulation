"""Matrix geometry, scenario ordering and profile counter checks."""
import json
import math
import unittest

from common49 import dataset,roof,HERE
import kernels
import matrices49 as mat


class MatrixChecks(unittest.TestCase):
    def test_counter_inputs(self):
        raw=json.loads((HERE/'matrix_a5.json').read_text())
        self.assertEqual(raw['sha256'], {k:x[1] for k,x in kernels.ARCHIVES.items()})
        a=mat.samples()
        self.assertEqual(len([r for r in a if r['hw']=='A3']),198)
        self.assertEqual(len([r for r in a if r['hw']=='A5']),437)
        for t in kernels.profile_evidence():
            matched=[x for x in a if x['hw']=='A5' and x['op']=='GDN_in' and
                     (x['model'],x['rank'],x['case'])==(t['model'],t['rank'],t['case'])]
            self.assertEqual(sum(x['cycles'] for x in matched),t['cycles'])
        self.assertEqual(len(mat.evidence()),12)
        for e in mat.evidence():
            for f in ['cube8','cube16','mbu']:
                self.assertTrue(0<e[f]<=1)
            self.assertGreater(e['launch_us'],0)
        # One cold-weight estimate can exceed measured wall-time bandwidth.
        # It remains visible in the inputs and is capped for projections.
        self.assertEqual(len([x for x in a if x['byte_share']>1]),1)

    def test_expert_roundup(self):
        for m in ['Q4','Q38']:
            conf=roof.config(m)
            p=conf['num_experts_per_tok']/conf['num_experts']
            for tokens,dp,tp in [(1,1,1),(4,4,1),(17,2,2),(57,8,1),(120,2,4)]:
                rows,touched,aligned=mat._expert(tokens,m,tp,dp)
                assert tp*dp<=8
                trials=tokens*dp
                expected=sum(math.ceil(j/16)*16*math.comb(trials,j)*(p**j)*(1-p)**(trials-j)
                             for j in range(trials+1))*conf['num_experts']/(dp*tp)
                self.assertAlmostEqual(aligned,expected,places=6)
                self.assertAlmostEqual(rows,tokens*conf['num_experts_per_tok']/tp)
                self.assertGreaterEqual(aligned+.00001,max(rows,touched*16))

    def test_no_second_tp_division(self):
        for m in ['Q4','Q38']:
            for h in ['A3','A5']:
                for tp,dp in [(1,1),(2,2),(4,1)]:
                    n=8192
                    g=mat._matrix(m,h,tp,dp,n,'GMM1')
                    y=mat._matrix(m,h,tp,dp,n,'GMM2')
                    c=roof.config(m)
                    self.assertEqual((g['flops']+y['flops'])*tp,
                        6*n*c['num_experts_per_tok']*c['hidden_size']*c['moe_intermediate_size'])
                    hc=mat._matrix(m,h,tp,dp,n,'HC')
                    self.assertEqual(hc['rows'],n//tp if (m,h)==('Q38','A5') else n)
                    self.assertAlmostEqual(hc['flops'],4*hc['rows']*hc['k']*hc['n'])

    def test_geometry_and_order(self):
        cases=set()
        for k,g in dataset.graphs().items():
            cases.add(k[:3])
            for r in g:
                for i in range(r['pp']):
                    part=mat.parts(r,i)
                    d={x['name']:x for x in part}
                    self.assertEqual(len(d),len(part))
                    first,end=r['stage_layers'][i]
                    last=i==r['pp']-1
                    self.assertEqual(d['GMM1']['calls'],end-first)
                    self.assertEqual(d['HC']['calls'],(end-first)*2+int(last))
                    self.assertEqual('draft_HC' in d,last)
                    if last:
                        self.assertEqual(d['draft_HC']['calls'],3*max(1,r['mtp']))
                        self.assertEqual('draft_Head' in d,bool(r['mtp']))
                        self.assertEqual(d['draft_fc_hidden']['rows'],4*d['draft_fc_embedding']['rows'])
                        if r['mtp']:
                            self.assertEqual(d['Head']['rows'],r['query']*r['b'])
                            self.assertEqual(d['draft_Head']['rows'],r['b'])
                    for p in part:
                        self.assertAlmostEqual(p['weights_bytes']+p['activation_bytes'],p['hbm_bytes'],places=4)
                        self.assertGreaterEqual(p['padded_flops'],p['flops'])
                        self.assertTrue(0<p['floor_ms']<=p['fast_ms']<=p['target_ms']<=p['slow_ms'])
        self.assertEqual(len(cases),20)


if __name__=='__main__':
    unittest.main()
