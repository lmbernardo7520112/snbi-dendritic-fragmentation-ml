"""Regression: the notebook must reproduce the original acceptance contract."""
from pathlib import Path
import unittest,json,ast
D=Path(__file__).resolve().parents[1]

def notebook_flags():
    notebook=json.loads((D/'Study5_Experimentacao_Trilha3_2_1_4_v2.ipynb').read_text())
    c=next(c for c in notebook['cells'] if c['id']=='G-fcs-recontagem')
    tree=ast.parse(''.join(c['source']));nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='fcs_flags']
    if len(nodes)!=1:raise AssertionError('Explicit original FCS flags function not implemented yet')
    ns={};exec(compile(ast.Module(body=nodes,type_ignores=[]),'notebook_fcs_contract','exec'),ns);return ns['fcs_flags']

class ContractTests(unittest.TestCase):
    def fixtures(self):
        return ({'raw':{'macro':.9,'blocks':[.9,.9],'negative_count':0},'selected':{'macro':.6,'negative_count':0}},
                {'raw':{'macro':.8,'blocks':[.8,.8],'negative_count':0},'selected':{'macro':.5,'negative_count':0}})
    def test_selected_contract_uses_macro_not_per_block_requirement(self):
        a,b=self.fixtures();f=notebook_flags()(a,b)
        self.assertTrue(f['selected_no_loss']);self.assertTrue(all(f.values()))
    def test_selected_negative_increase_fails_even_if_raw_negatives_equal(self):
        a,b=self.fixtures();a['selected']['negative_count']=1
        self.assertFalse(notebook_flags()(a,b)['negative_no_increase'])
    def test_original_tolerance_applies_to_gain_and_macro(self):
        a,b=self.fixtures();a['raw']['macro']=b['raw']['macro']+.05-1e-13
        self.assertTrue(notebook_flags()(a,b)['minimum_gain_5pp'])

if __name__=='__main__':unittest.main(verbosity=2)
