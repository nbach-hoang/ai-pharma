"""CP3/CP4 regression checks (synthetic; never contaminate research data)."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

HAS_DEPS = all(importlib.util.find_spec(m) for m in ("rdkit","sklearn","numpy"))
if HAS_DEPS:
    import numpy as np
    from ai_pharma import benchmark as b


@unittest.skipUnless(HAS_DEPS, "Optional model dependencies missing")
class BenchmarkTests(unittest.TestCase):
    def test_median_only_training_values(self):
        policy={"seed":42,"models":{"ridge":{"alpha":1},"random_forest":{"n_estimators":2,"n_jobs":1}}}
        p=b.fit_predict(policy,np.array([[0.],[1.],[2.]]),[0.,2.,100.],np.array([[20.]]))
        self.assertEqual(p["training_median"][0],2.)

    def test_range(self):
        self.assertEqual(list(b.range_flags(np.array([[0,2],[1,3]]),np.array([[1,3],[0,4],[.5,2.5]]))),[True,False,True])

    def test_eligibility(self):
        self.assertTrue(b.eligible({"tanimoto":".5","in_feature_range":"True"},.5))
        self.assertFalse(b.eligible({"tanimoto":".49","in_feature_range":"True"},.5))
        self.assertFalse(b.eligible({"tanimoto":".9","in_feature_range":"False"},.5))

    def test_metric_group_weight(self):
        rows=[{"actual_logS":0,"ridge":x,"split_group_id":g} for x,g in [(0,"a"),(0,"a"),(3,"b")]]
        m=b.metrics(rows,"ridge")
        self.assertEqual(m["mae"],1)
        self.assertEqual(m["group_macro_mae"],1.5)

    def test_metrics_empty(self):
        self.assertIsNone(b.metrics([],"ridge")["mae"])

    def test_duplicate_ID(self):
        with self.assertRaises(ValueError):
            b.indexed([{"ID":"x"},{"ID":"x"}])

    def test_freeze_no_post_test(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]/".test_tmp") as d:
            root=Path(d)
            (root/b.TEST_JSON).parent.mkdir(parents=True)
            (root/b.TEST_JSON).write_text("{}")
            with self.assertRaisesRegex(ValueError,"Test opened"):
                b.freeze(root)

    def test_labels_only_selected(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]/".test_tmp") as d:
            root=Path(d)
            (root/b.INPUT).parent.mkdir(parents=True)
            (root/b.INPUT).write_text("ID,original_logS\na,1.2\nb,INVALID\n")
            self.assertEqual(b.labels(root,["a"]),{"a":1.2})
            with self.assertRaises(ValueError):
                b.labels(root,["b"])

    def test_frozen_write_protection(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]/".test_tmp") as d:
            root=Path(d)
            b.write_frozen(root,{"x.txt":b"old"})
            with self.assertRaises(ValueError):
                b.write_frozen(root,{"x.txt":b"new"})
            self.assertEqual((root/"x.txt").read_bytes(),b"old")

    def test_bad_hash(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]/".test_tmp") as d:
            root=Path(d)
            (root/"x.txt").write_text("x")
            with self.assertRaises(ValueError):
                b.verify_hashes(root,{"x.txt":"incorrect"})

    def test_test_requires_criteria(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]/".test_tmp") as d:
            with self.assertRaises(FileNotFoundError):
                b.evaluate(Path(d))

    def test_improvement(self):
        self.assertAlmostEqual(b.relative_improvement({"ridge":{"mae":.8},"training_median":{"mae":2}},"ridge"),.6)
