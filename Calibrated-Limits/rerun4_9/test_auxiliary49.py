"""Offline conservation and source checks for the 4.9 auxiliary model."""
import unittest
from statistics import mean

from common49 import dataset,roof
import auxiliary49 as aux


class AuxiliaryModel(unittest.TestCase):
    def test_rank_evidence(self):
        stats=aux.validation()
        self.assertEqual(len(stats),20)
        for rank in stats:
            self.assertLessEqual(rank['measured_exclusive_ms'],rank['measured_raw_ms']+1e-6)
            self.assertTrue(0<rank['exclusive_share']<1)
            self.assertGreaterEqual(rank['standalone_like_route_ms'],rank['like_route_ms']-1e-6)
            self.assertGreaterEqual(rank['slow_like_route_ms'],rank['standalone_like_route_ms']-1e-6)
            alt=rank['model']=='Q38' and rank['case'].startswith('P')
            self.assertEqual(rank['route_extra_ms']>0,alt)
            recs=[v for v in aux.occupancy() if all(v[k]==rank[k] for k in ('model','rank','case'))]
            self.assertAlmostEqual(sum(v['exclusive_ms_per_cycle'] for v in recs)/recs[0]['cycle_ms'],
                                   rank['exclusive_share'],places=6)
        for model in ['Q4','Q38']:
            for case in ('P1','P2','D1','D2'):
                observed=[v for v in stats if v['model']==model and v['case']==case]
                self.assertEqual(len(observed),1 if model=='Q4' else 4)
                # Same-source sanity check. Does not test extrapolation accuracy.
                self.assertLess(abs(mean(x['standalone_raw_error_pct'] for x in observed)),10.)

    def test_launch_and_evidence(self):
        self.assertTrue(aux.evidence())
        for row in aux.evidence():
            self.assertGreater(row['fitted_launch_us'],0)
            self.assertTrue(0<row['fast']<=row['target']<=row['slow'])
            self.assertAlmostEqual(row['model_us'],row['fitted_launch_us']+row['target']*row['x'])
        a3=aux._fit('Q4','A3','HCCombine')
        a5=aux._fit('Q4','A5','HCCombine')
        self.assertEqual(a3[0],('Q4','A3','HCCombine'))
        self.assertEqual(a5[0],('Q4','A5','HCCombine'))
        self.assertAlmostEqual(a3[1],13.074199,places=5)
        self.assertAlmostEqual(a5[1],4.634505,places=5)

    def test_draft(self):
        for key,data in dataset.graphs().items():
            if key[2][0]!='D':
                continue
            row=data[-1]
            full=aux.parts(dict(row,first_draft_q=row['query']),0)
            compact=aux.parts(dict(row,first_draft_q=1),0)
            self.assertEqual(len(full),len({x['name'] for x in full}))
            self.assertGreater(sum(x['target_ms'] for x in full),sum(x['target_ms'] for x in compact))
            self.assertEqual(any('IndexQuant' in x['kernels'] for x in full if x['family']=='Draft'),
                             row['hw']=='A3')
            self.assertTrue(any('IndexQuant' in x['kernels'] for x in full if x['family']=='Cache'))

    def test_hbm_and_boundaries(self):
        seen=set()
        for key,data in dataset.graphs().items():
            seen.add(key[:3])
            for row in data:
                for i,(start,end) in enumerate(row['stage_layers']):
                    info=aux.parts(row,i)
                    self.assertEqual(len(info),len({x['name'] for x in info}))
                    for x in info:
                        self.assertTrue(0<x['floor_ms']<=x['fast_ms']+1e-7)
                        self.assertTrue(x['fast_ms']<=x['target_ms']+1e-7)
                        self.assertTrue(x['launch_ms']>0 and x['hbm_bytes']>0)
                        self.assertTrue(x['target_ms']<=x['standalone_ms']+1e-7)
                        self.assertLessEqual(x['standalone_ms'],x['slow_ms']+1e-7)
                        self.check_budget(x,row)
                    self.assertEqual(any(x['family']=='Draft' for x in info),i==row['pp']-1)
                    expected=any(start<=j<end for j in roof.config(row['model'])['ple_layer_ids'])
                    self.assertEqual(any(x['host_bytes']>0 for x in info),expected)
                    restore=row['hw']=='A5' and row['case'].startswith('P') and row['history']>0
                    self.assertEqual(any(x['name']=='aux_kv_restore' for x in info),restore)
        self.assertEqual(len(seen),20)

    def check_budget(self,x,row):
        t=x['hbm_bytes']/(roof.PEAK[row['hw']][3]*2**40)*1e3
        self.assertLessEqual(t,x['floor_ms']+1e-7)
        self.assertGreaterEqual(x['elided_bytes'],0)
        self.assertLessEqual(x['calls'],x['slow_calls'])


if __name__=='__main__':
    unittest.main()
