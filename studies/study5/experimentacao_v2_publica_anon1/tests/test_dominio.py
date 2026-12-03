"""Domain contracts for replay; all fixtures here are explicitly synthetic."""
import sys, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'apoio'))
try:
    import dominio as dom
except ModuleNotFoundError:
    dom = None

class DomainTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(dom, 'Replay domain has not been implemented yet')

    def test_unknown_is_not_negative_and_absent_negative_rate_is_null(self):
        y=np.array([[1,-1],[-1,-1]],np.int8);v=np.ones_like(y,bool);p=np.ones_like(v)
        r=dom.counts(p,y,v)
        self.assertEqual(r['positive_hit'],1);self.assertEqual(r['negative_total'],0)
        self.assertIsNone(r['negative_fraction']);self.assertEqual(r['unknown_predicted'],3)

    def test_invalid_is_separate_and_does_not_enter_unknown_denominator(self):
        y=np.array([[1,0],[-1,-1]],np.int8);v=np.array([[1,1],[1,0]],bool)
        r=dom.counts(np.ones_like(v),y,v)
        self.assertEqual(r['unknown_total'],1);self.assertEqual(r['invalid_pixels'],1)
        self.assertEqual(r['negative_included'],1)

    def test_loss_ignores_unknown_and_uses_present_class_means(self):
        z=np.array([0.,0.,999.]);y=np.array([1,0,-1])
        r=dom.balanced_loss_numpy(z,y)
        self.assertAlmostEqual(r['bce'],np.log(2),places=12)
        self.assertAlmostEqual(r['soft_dice'],(1+1e-6)/(2+1e-6),places=12)
        self.assertAlmostEqual(r['total'],dom.balanced_loss_numpy(z[:2],y[:2])['total'])
        with self.assertRaisesRegex(ValueError,'known'):
            dom.balanced_loss_numpy(np.array([2.]),np.array([-1]))

    def test_absent_class_is_not_in_bce_class_mean(self):
        r=dom.balanced_loss_numpy(np.zeros(3),np.array([1,1,-1]))
        self.assertEqual(r['present_classes'],[1]);self.assertAlmostEqual(r['bce'],np.log(2))

    def test_reflected_padding_never_creates_valid_native_observations(self):
        a=np.arange(12).reshape(3,4);cut,inside=dom.crop(a,[-1,-1,3,3],reflect=True)
        self.assertEqual(cut.shape,(4,4));self.assertEqual(int(inside.sum()),9)
        self.assertEqual(int(cut[0,0]),5)
        v,_=dom.crop(np.ones_like(a,bool),[-1,-1,3,3],fill=False)
        self.assertEqual(int(v.sum()),9)

    def test_signed_difference_preserves_negative_values(self):
        a=np.array([255,0],np.uint8);b=np.array([0,255],np.uint8)
        self.assertEqual(dom.signed_difference(b,a).tolist(),[-255,255])

    def test_channel_check_precedes_gray_extraction(self):
        a=np.zeros((2,2,3),np.uint8);self.assertEqual(dom.gray_equal_rgb(a).shape,(2,2))
        a[0,0,1]=1
        with self.assertRaisesRegex(ValueError,'RGB'):dom.gray_equal_rgb(a)

    def test_reference_union_exact_and_external_unknown_unchanged(self):
        a=np.array([1,-1,-1,0],np.int8);b=np.array([1,1,-1,0],np.int8)
        self.assertEqual(dom.reference_union_audit(a,b,np.ones(4,bool))['added_positive'],1)
        with self.assertRaisesRegex(ValueError,'positive'):
            dom.reference_union_audit(a,np.array([-1,1,-1,0],np.int8),np.ones(4,bool))

    def test_interval_conservative_difference_without_centres(self):
        t68=[1052,696,1066,710];t69=[1050,685,1069,706]
        b68=[1005,807,1022,825];b69=[1003,805,1023,828]
        t=dom.interval_difference(t69,t68);b=dom.interval_difference(b69,b68)
        self.assertEqual(t,[-16,-25,17,10]);self.assertEqual(b,[-19,-20,18,21])
        self.assertEqual(dom.interval_difference(t,b),[-34,-46,36,30])

    def test_micro_and_macro_have_explicit_different_blocks(self):
        rows=[{'hit':1,'total':1},{'hit':0,'total':9}]
        r=dom.aggregate_recovery(rows)
        self.assertEqual(r['micro'],.1);self.assertEqual(r['macro_blocks'],.5)
        self.assertIsNone(dom.aggregate_recovery([{'hit':0,'total':0}])['micro'])

    def test_metrics_on_directed_support_are_conditional_only(self):
        r=dom.counts(np.array([1,1,1],bool),np.array([1,0,-1]),np.ones(3,bool))
        self.assertAlmostEqual(r['conditional_iou'],.5)
        self.assertEqual(r['unknown_predicted'],1);self.assertFalse(r['global_metrics_eligible'])

    def test_missing_input_has_no_synthetic_fallback(self):
        with self.assertRaisesRegex(FileNotFoundError,'ausente'):
            dom.read_npz(Path('/tmp/study5_no_such_scientific_artifact_214.npz'))

if __name__ == '__main__':unittest.main(verbosity=2)
