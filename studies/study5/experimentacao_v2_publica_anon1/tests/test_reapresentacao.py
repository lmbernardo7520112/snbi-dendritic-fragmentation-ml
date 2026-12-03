import unittest,sys,subprocess,tempfile,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'apoio'))
import apresentacao as ap
from dominio import counts,reference_union_audit,interval_difference

class ReplayTests(unittest.TestCase):
    def test_runtime_guard_denies_neural_imports_and_checkpoint_opens(self):
        program="import sys;sys.path.insert(0,sys.argv[1]);import apresentacao as ap;ap.install_guard();\nfor operation in [lambda:__import__('torch'),lambda:open('/tmp/nonexistent_study5_checkpoint.pt','rb')]:\n try:operation()\n except RuntimeError:pass\n else:raise AssertionError('Guard failed')\nassert not any(n.split('.')[0]=='torch' for n in sys.modules)"
        r=subprocess.run([sys.executable,'-c',program,str(D/'apoio')],text=True,capture_output=True);self.assertEqual(r.returncode,0,r.stderr)

    def test_missing_and_corrupt_manifest_input_refused_without_fallback(self):
        previous=ap.ROOT
        try:
            with tempfile.TemporaryDirectory() as folder:
                q=Path(folder);ap.ROOT=q;(q/'MANIFESTO_DADOS.json').write_text(json.dumps({'files':{'required.npz':{'sha256':'x'}}}))
                with self.assertRaisesRegex(FileNotFoundError,'ausente'):ap.verify_inputs()
                (q/'required.npz').write_bytes(b'corrupt')
                with self.assertRaisesRegex(ValueError,'integridade'):ap.verify_inputs()
                self.assertEqual(sorted(p.name for p in q.iterdir()),['MANIFESTO_DADOS.json','required.npz'])
        finally:ap.ROOT=previous

    def test_all_48_FCS_recounts_match_direct_array_audit(self):
        a=ap.arrays('dados/arrays/fcs_masks_labels_portable.npz');expected=ap.js('auditoria/fcs/FCS_RECONTAGEM.json')['rows']
        self.assertEqual(len(expected),48)
        for row in expected:
            t=row['frame'];r=counts(a[f"{row['arm']}_{row['group']}_{t}_{row['product']}"],a[f'labels_{t}'],a[f'valid_{t}'])
            for current,old in [('positive_hit','positive_recovered'),('positive_total','positive_eligible'),('negative_included','predicted_on_directed_negative'),('negative_total','negative_eligible'),('unknown_predicted','unknown_predicted')]:self.assertEqual(r[current],row[old])
        result=ap.js('resultados/reapresentacao/FCS_RECONTADO.json')
        self.assertEqual(result['complete_criterion'],{'B1':False,'B2':False})
        for v in result['flags'].values():self.assertFalse(v['negative_no_increase'])

    def test_all_26_nominal_recounts_match_preserved_predictions(self):
        actual=ap.js('resultados/reapresentacao/NOMINAL_RECONTADO.json')['rows'];reference=ap.js('auditoria/fcs/HISTORICO_B1_B2_RECONTAGEM.json')['rows']
        self.assertEqual(len(actual),26)
        for a,b in zip(actual,reference):
            self.assertEqual(a['id'],b['id']);self.assertEqual(a['arm'],b['arm'])
            for k in ['TP','FP','FN','TN']:self.assertEqual(a[k],b[k])

    def test_reference_versions_and_exact_valid_union_preserved(self):
        a=ap.arrays('dados/base213/C01_68_referencia.npz');b=ap.arrays('dados/referencias/C01_68_V2.npz');u=ap.arrays('dados/referencias/C01_68_U1.npz')['added_positive']
        self.assertTrue(np.array_equal(a['valid'],b['valid']));r=reference_union_audit(a['labels'],b['labels'],b['valid'])
        self.assertEqual((r['original_positive'],r['added_positive'],r['successor_positive']),(607,690,1297));self.assertTrue(np.array_equal(u,(b['labels']==1)&(a['labels']==-1)))

    def test_experiments_and_denominators_not_merged(self):
        h=ap.js('dados/recibos/CONTADORES_HISTORICOS.json');self.assertEqual(h['FCS_separate_campaign']['updates'],80)
        self.assertEqual(h['FCS_separate_campaign']['training_forwards'],1040);self.assertEqual(h['FCS_separate_campaign']['evaluation_forwards'],16)
        self.assertEqual(h['didactic_213_separate_execution']['real_optimizer_updates'],10)
        s=ap.js('dados/recibos/SPLITS_AUDITADOS.json');self.assertFalse(set(s['B2_reserve_sources'])&set(s['B2_intervention_sources']))
        self.assertFalse(s['independent_test'])

    def test_interval_reproduction_uses_last_registered_human_bounds(self):
        p=ap.js('dados/temporal/RESPOSTA_HUMANA_FINAL.json');r=p['history'][-1]['response'];self.assertEqual(p['history'][-1]['id'],'e3069d16-a26d-4355-8011-c459feb3260f')
        self.assertIsNone(p['scientific_measurements']);d=[]
        for k in ['T','R_B']:d.append(interval_difference(r[k]['locations']['69']['bounds'],r[k]['locations']['68']['bounds']))
        self.assertEqual(interval_difference(*d),[-34,-46,36,30])
        self.assertEqual(ap.js('resultados/reapresentacao/INTERVALOS_REPRODUZIDOS.json')['relative'],[-34,-46,36,30])

    def test_standard_notebook_has_optional_IO_disabled_and_no_neural_imports(self):
        n=json.loads((D/'Study5_Experimentacao_Trilha3_2_1_4_v2.ipynb').read_text())
        code='\n'.join(''.join(c['source']) for c in n['cells'] if c['cell_type']=='code')
        self.assertIn('REPETIR_IO_ESTRITO=',code)
        import ast
        tree=ast.parse(code)
        for v in ast.walk(tree):
            if isinstance(v,ast.Import):self.assertFalse(any(a.name.split('.')[0] in {'torch','sam2','torchvision'} for a in v.names))
            if isinstance(v,ast.ImportFrom):self.assertNotIn((v.module or '').split('.')[0],{'torch','sam2','torchvision'})
        current=ap.js('resultados/reapresentacao/RECIBO_SESSAO_ATUAL.json')
        self.assertEqual(current['neural_forwards'],0);self.assertEqual(current['checkpoint_loads'],0);self.assertEqual(current['optimizer_updates'],0);self.assertEqual(current['loaded_neural_modules'],[])
        mode=current['execution_mode']
        self.assertIn('REPETIR_IO_ESTRITO='+str(mode=='optional-io'),code)
        from dominio import validate_execution_mode
        receipt=ap.js(current['optional_io']['receipt_path']) if mode=='optional-io' else None
        self.assertEqual(validate_execution_mode(current,mode,receipt)['status'],'PASS')

    def test_new_IO_receipt_is_bounded_and_tensor_equality_not_output_equivalence(self):
        r=ap.js('auditoria/io_v2/execucao_preparacao/RECIBO_IO_ESTRITO.json')
        self.assertEqual(r['status'],'PASS');self.assertTrue(r['strict_initial_load'] and r['strict_reload']);self.assertEqual(r['tensor_count'],64)
        self.assertTrue(r['key_names_shapes_dtypes_values_equal']);self.assertEqual(r['neural_forwards']+r['backwards']+r['optimizer_steps'],0)
        self.assertEqual(r['source_sha256_before'],r['source_sha256_after']);self.assertIn('does not prove output equivalence',r['limitation'])

if __name__=='__main__':unittest.main(verbosity=2)
