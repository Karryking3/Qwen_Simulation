"""Integrated offline checks, independent of any previously generated CSV."""
import math
from collections import defaultdict
import unittest
import run49
from common49 import CASES,HERE,OLD,engine,dataset as ds
from path49 import wire
from service49 import best


class WholeModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tabs=run49.run()
        cls.rows={(r['model'],r['hw'],r['case']):r for r in cls.tabs['summary']}

    def test_replay(self):
        self.assertEqual(set(CASES),set(self.rows))
        self.assertEqual(len(self.tabs['calibration']),20)
        for v in self.tabs['calibration']:
            self.assertAlmostEqual(v['observed'],v['replayed'],places=4)
            self.assertAlmostEqual(v['observed_ms'],v['replayed_ms'],places=4)
        self.assertEqual([k for k,v in self.rows.items() if not v['observed_pass']],[('Q38','A5','D1')])
        self.assertIsNone(best([dict(stable=1,tpot=20.-1e-14)],20))

    def test_all_stages(self):
        for r in self.tabs['stage_costs']:
            self.assertTrue(0<r['floor']<=r['fast']+1e-6)
            self.assertTrue(r['fast']<=r['target']+.00001<=r['slow']+.00002)
            self.assertAlmostEqual(r['target'],r['matrix_ms']+r['aux_ms']+r['attention_ms']+
                                   r['unpriced_ms']+r['exposed_ms']+r['gap_ms'])
            self.assertAlmostEqual(r['serial_net'],r['target']+r['hidden_ms'])
            self.assertLessEqual(r['hidden_ms'],r['ep_ms']+1e-6)
            self.assertEqual(r['tp']*r['dp']*r['pp'],r['cards']*(2 if r['hw']=='A3' else 1))
            self.assertTrue(r['other_ms']>0 and r['core_ms']>0)
        for v in self.tabs['matched_layout']:
            self.assertAlmostEqual(v['core_before']+v['other_before'],v['calibrated'])
            self.assertAlmostEqual(v['core_rebuilt']+v['other_rebuilt'],v['target'])
            self.assertAlmostEqual(sum(x for k,x in v.items() if k.startswith('part_'))+
                                   v['net']+v['gap']+v['unpriced'],v['other_rebuilt'])

    def test_operators(self):
        # Check summation from exported per-op times, including 1:4:1 D weights.
        total=defaultdict(float)
        draft=defaultdict(lambda:defaultdict(int))
        for op in self.tabs['operators']:
            key=op['model'],op['hw'],op['case'],op['topology'],op['chunk'],op['stage'],op['b']
            total[key]+=op['weight']*op['target_ms']
            if op['case'].startswith('D') and op['family']=='Draft':
                draft[key,op['history']][op['name']]+=op['calls']
        for k,v in draft.items():
            self.assertEqual(v['first_draft_QSA'],1)
            self.assertEqual(v['first_draft_Indexer'],1)
            self.assertEqual(v['draft_Indexer'],ds.MTPS[k[0][1]]-1)
            self.assertEqual(v['first_draft_GMM1'],1)
            self.assertEqual(v['draft_GMM1'],v['draft_Indexer'])
        self.assertTrue(draft)
        for r in self.tabs['time_breakdown']:
            key=r['model'],r['hw'],r['case'],r['topology']
            chunk=int(r['layout'].split('@')[1]) if '@' in r['layout'] else 0
            self.assertAlmostEqual(total[key+(chunk,r['stage'],r['b'] or 1)],r['kernel_ms'])

    def test_search(self):
        opt=defaultdict(float)
        for r in self.tabs['stable_curve']:
            self.assertLessEqual(r['peak'] or r['active'],r['cap']+1e-7)
            self.assertAlmostEqual(r['stable'],r['selected']*1024*1000/r['window_ms']/r['cards'])
            if r['tpot']<20-1e-8:
                key=r['model'],r['hw'],r['case']
                opt[key]=max(opt[key],r['stable'])
        for r in self.tabs['prefill']:
            if r['scenario']=='target' and r['passed']:
                key=r['model'],r['hw'],r['case']
                opt[key]=max(opt[key],r['finite'])
        self.assertEqual(set(opt),set(CASES))
        for k,r in self.rows.items():
            self.assertAlmostEqual(opt[k],r['target'])
            self.assertGreaterEqual(r['margin_gib'],0)
            self.assertLess(r['target_ms'],r['gate'])
            self.assertLessEqual(r['same_layout'],r['target']+.00001)
            self.assertTrue(0<r['slow']<=r['target']<=r['fast'])
            if k[2][0]=='D':
                self.assertEqual(r['target_rate'],.75)
                self.assertLessEqual(r['charged'],r['cap_dp'])
                self.assertGreaterEqual(r['at50'],r['target'])
                if r['next_ms']:
                    self.assertGreaterEqual(r['next_ms'],20.-1e-8)
                if k[0]=='Q4':
                    self.assertLess(max(r['joint_tpot'],r['joint_full_tpot']),20)
            else:
                self.assertEqual(r['hit']+r['new'],ds.model.LENGTH[k[2]])
                self.assertLessEqual(r['target'],r['steady']+.0001)
                self.assertLessEqual(r['smooth'],r['target']+.0001)
        self.assertEqual(len(self.tabs['capacity']),18)
        self.assertEqual(len(self.tabs['device_curve']),1731)
        for v in self.tabs['device_curve']:
            self.assertGreaterEqual(v['margin_gib'],0)
            self.assertAlmostEqual(v['active']*1000/v['cards']/v['tpot'],v['device'])

    def test_rr_replay(self):
        for r in self.tabs['prefill']:
            if not r['passed']:
                continue
            arrivals,finish=[],[]
            period=r['period_ms']
            dp=r['dp']
            for j in range(r['n']):
                arrival=max(j*1000/r['rr'] if r['rr'] else 0.,
                            finish[j-r['clients']] if j>=r['clients'] else 0.)
                arrivals.append(arrival)
                finish.append(max(arrival+r['smooth_ttft'],finish[j-dp]+period if j>=dp else 0.))
            self.assertAlmostEqual(r['mean_ttft'],sum(x-y for x,y in zip(finish,arrivals))/r['n'],places=5)
            self.assertAlmostEqual(r['finite'],r['n']*r['nominal']*1e3/max(finish)/r['cards'],places=5)

    def test_coverage(self):
        self.assertEqual(len(self.tabs['coverage']),20)
        for r in self.tabs['coverage']:
            durations=[v for k,v in r.items() if k.endswith('_ms') and k!='mean_ms']
            self.assertAlmostEqual(sum(durations),r['mean_ms'])
            self.assertAlmostEqual(r['unpriced_ms']/r['mean_ms'],r['fraction'])
        other=[r for r in self.tabs['other_runs'] if r['scope']=='other clients']
        self.assertEqual(sum(r['match'] for r in other),7)
        self.assertEqual(len(other),8)
