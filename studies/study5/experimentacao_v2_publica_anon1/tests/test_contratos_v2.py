"""Meaningful v2 contracts. Fixtures are synthetic except stated audit counts."""
import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'apoio'))
import dominio as d

class V2Contracts(unittest.TestCase):
    def test_confusion_to_metrics_and_substitution_share_denominators(self):
        self.assertTrue(hasattr(d,'metrics_from_confusion'),'Canonical confusion metrics not implemented')
        r=d.metrics_from_confusion(2745,3094,2012,32185,include_terms=True)
        self.assertAlmostEqual(r['conditional_iou'],.3496369889186081)
        self.assertEqual(r['metric_terms']['conditional_iou']['numerator'],2745)
        self.assertEqual(r['metric_terms']['conditional_iou']['denominator'],7851)
        self.assertEqual(r['metric_terms']['conditional_iou']['value'],r['conditional_iou'])

    def test_absent_negatives_not_zero_and_unknown_not_false_positive(self):
        self.assertTrue(hasattr(d,'metrics_from_confusion'))
        r=d.metrics_from_confusion(3,0,2,0)
        self.assertIsNone(r['negative_fraction'])
        c=d.counts(np.array([1,1,1],bool),np.array([1,0,-1]),np.ones(3,bool))
        self.assertEqual(c['FP'],1);self.assertEqual(c['unknown_predicted'],1)

    def test_macro_is_occasions_then_identities_then_groups(self):
        self.assertTrue(hasattr(d,'grouped_macro'))
        rows=[{'group':'A','identity':'i','m':.2},{'group':'A','identity':'i','m':.4},
              {'group':'A','identity':'j','m':.9},{'group':'B','identity':'k','m':.1}]
        self.assertAlmostEqual(d.grouped_macro(rows,'m'),.35)
        self.assertNotAlmostEqual(d.grouped_macro(rows,'m'),.4)

    def test_loss_separates_terms_and_excludes_invalid_and_unknown(self):
        z=np.log(np.array([.8,.2,.999,.01])/(1-np.array([.8,.2,.999,.01])))
        self.assertTrue(hasattr(d,'loss_breakdown'))
        r=d.loss_breakdown(z,np.array([1,0,-1,1]),np.array([1,1,1,0],bool))
        self.assertAlmostEqual(r['bce_positive'],.2231435513142097)
        self.assertAlmostEqual(r['bce_negative'],.2231435513142097)
        self.assertAlmostEqual(r['soft_dice'],.80000009999995)
        self.assertAlmostEqual(r['total'],.4231434513142597)
        self.assertAlmostEqual(r['total'],r['bce']+r['one_minus_soft_dice'])
        self.assertEqual(r['unknown_ignored'],1);self.assertEqual(r['invalid_ignored'],1)

    def test_single_class_loss_does_not_invent_absent_class_term(self):
        self.assertTrue(hasattr(d,'loss_breakdown'))
        r=d.loss_breakdown(np.array([0.,900.]),np.array([1,-1]))
        self.assertIsNone(r['bce_negative']);self.assertEqual(r['present_classes'],[1])
        self.assertAlmostEqual(r['bce'],np.log(2))

    def test_default_mode_refuses_any_undocumented_checkpoint_load(self):
        self.assertTrue(hasattr(d,'validate_execution_mode'))
        c={'neural_forwards':0,'optimizer_updates':0,'checkpoint_loads':0,'new_flow_fields':0,'optional_io':None}
        self.assertEqual(d.validate_execution_mode(c,'standard')['status'],'PASS')
        c['checkpoint_loads']=2
        with self.assertRaisesRegex(ValueError,'carga|load'):d.validate_execution_mode(c,'standard')

    def test_optional_IO_allows_documented_loads_but_never_forward(self):
        self.assertTrue(hasattr(d,'validate_execution_mode'))
        c={'neural_forwards':0,'optimizer_updates':0,'checkpoint_loads':0,'new_flow_fields':0,'optional_io':{'safe_checkpoint_loads':2,'receipt_path':'resultados/explicit_io/RECIBO_IO_ESTRITO.json'}}
        io={'status':'PASS','strict_initial_load':True,'strict_reload':True,'source_unchanged':True,
            'key_names_shapes_dtypes_values_equal':True,'neural_forwards':0,'backwards':0,'optimizer_steps':0,
            'safe_deserializer':'torch.load(weights_only=True, map_location=cpu)',
            'source_sha256_before':'0859b6771f36977e16a60a9f5e63d7c23e702db4d51a187443824be2ac0b237b',
            'source_sha256_after':'0859b6771f36977e16a60a9f5e63d7c23e702db4d51a187443824be2ac0b237b'}
        self.assertEqual(d.validate_execution_mode(c,'optional-io',io)['optional_checkpoint_loads'],2)
        with self.assertRaises(ValueError):d.validate_execution_mode(c,'standard',io)
        io['neural_forwards']=1
        with self.assertRaisesRegex(ValueError,'forward|neural'):d.validate_execution_mode(c,'optional-io',io)

if __name__=='__main__':unittest.main(verbosity=2)
