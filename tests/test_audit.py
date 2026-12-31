"""Artificial vertex data only. Maya installation not required."""
import copy
import subprocess
import sys
import unittest
from pathlib import Path
from skin_audit import audit, load, _object
from maya_reader import split_rows

ROOT=Path(__file__).resolve().parents[1]
class AuditTests(unittest.TestCase):
    def setUp(self):
        self.data=load(ROOT/'samples/before.json')

    def test_before(self):
        r=audit(self.data)
        self.assertEqual((r['checked'], r['flagged']), (4,2))
        self.assertEqual(r['rows'][0]['codes'],['OUTSIDE_REGION'])
        self.assertEqual(r['rows'][0]['outside'],['foot_L'])
        self.assertEqual(r['rows'][3]['codes'],['OVER_LIMIT'])

    def test_after(self):
        self.assertEqual(audit(load(ROOT/'samples/after.json'))['flagged'],0)

    def test_auxiliary(self):
        self.assertEqual(audit(self.data)['rows'][1]['codes'],[])
        self.data['allowed'].remove('twist_R')
        self.assertEqual(audit(self.data)['rows'][1]['outside'],['twist_R'])

    def test_read_only(self):
        original=copy.deepcopy(self.data)
        audit(self.data)
        self.assertEqual(self.data,original)

    def test_config(self):
        self.data['max_influences']=5
        self.assertEqual(audit(self.data)['flagged'],1)

    def test_threshold_and_sum(self):
        self.data['vertices'][0]['weights']={'foot_L':.01,'palm_R':.99}
        self.data['epsilon']=.01
        self.assertEqual(audit(self.data)['rows'][0]['codes'],[])

    def test_partial_sum(self):
        self.data['vertices'][0]['weights']={'palm_R':.7}
        self.assertEqual(audit(self.data)['rows'][0]['codes'],['WEIGHT_SUM'])

    def test_unweighted(self):
        self.data['vertices'][0]['weights']={}
        self.assertIn('NO_ACTIVE_WEIGHT',audit(self.data)['rows'][0]['codes'])

    def test_reject_corrupt_weight(self):
        for n in [True,-.01,1.5,float('nan'),float('inf'),'x']:
            self.data['vertices'][0]['weights']={'palm_R':n}
            with self.assertRaises(ValueError):
                audit(self.data)

    def test_bad_config(self):
        for k,v in [('epsilon',-1),('allowed',[]),('vertices',[]),('max_influences',False),
                    ('max_influences',0),('region',''),('sum_tolerance',1)]:
            with self.assertRaises(ValueError):
                audit(dict(self.data,**{k:v}))

    def test_duplicate_id(self):
        self.data['vertices'][1]['id']=12
        with self.assertRaises(ValueError):
            audit(self.data)

    def test_reject_duplicate_key(self):
        with self.assertRaises(ValueError):
            _object([('a',1),('a',0)])

    def test_unpack_nonconsecutive(self):
        r=split_rows([15,8],['|arm|a','|leg|a'],[1,0,.25,.75],2)
        self.assertEqual(r[1],dict(id=8,weights={'|arm|a':.25,'|leg|a':.75}))
        self.assertEqual(r[0]['weights'],{'|arm|a':1})

    def test_bad_dimensions(self):
        with self.assertRaises(ValueError):
            split_rows([3],['a','b'],[1],2)

    def test_exit_status(self):
        for name,code in [('before',1), ('after',0), ('missing',2)]:
            p=subprocess.run([sys.executable,str(ROOT/'skin_audit.py'),str(ROOT/'samples'/f'{name}.json')],capture_output=True)
            self.assertEqual(p.returncode,code)
