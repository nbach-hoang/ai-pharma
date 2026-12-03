"""Synthetic regression checks for feature and split rules."""
import importlib.util
import unittest

HAS_RDKIT = importlib.util.find_spec("rdkit") is not None
if HAS_RDKIT:
    from rdkit import Chem
    from ai_pharma.model_split import (descriptors, connected_groups, assign_splits,
        assert_no_group_overlap, nearest, FP, FEATURES)


def row(i, key, scaffold):
    return {"ID": i, "connectivity_inchikey_14": key, "bemis_murcko_scaffold_smiles": scaffold}


@unittest.skipUnless(HAS_RDKIT, "RDKit required")
class ModelSplitTests(unittest.TestCase):
    def test_features(self):
        v = descriptors(Chem.MolFromSmiles("COc1ccc(O)cc1"))
        self.assertEqual(tuple(v), FEATURES)
        self.assertEqual(v["hydroxyl_count"], 1)
        self.assertEqual(v["methoxy_count"], 1)
        self.assertAlmostEqual(v["aromatic_fraction"], 6/9)
        self.assertEqual(v["hbd"], 1)

    def test_acyl_groups_excluded(self):
        self.assertEqual(descriptors(Chem.MolFromSmiles("CC(=O)O"))["hydroxyl_count"], 0)
        self.assertEqual(descriptors(Chem.MolFromSmiles("CC(=O)OC"))["methoxy_count"], 0)

    def test_ether_oxygen_counted_once(self):
        self.assertEqual(descriptors(Chem.MolFromSmiles("COC"))["methoxy_count"], 1)

    def test_invalid_structure_rejected(self):
        with self.assertRaises(ValueError):
            descriptors(None)

    def test_union_transitive(self):
        rows = [row("a", "key1", "s1"), row("b", "key1", "s2"), row("c", "key2", "s2")]
        self.assertEqual(list(connected_groups(rows).values()), [["a","b","c"]])

    def test_acyclic_distinct_unless_same_connectivity(self):
        rows = [row("a", "k1", "acyclic"), row("b", "k1", "acyclic"), row("c", "k2", "acyclic")]
        self.assertEqual(list(connected_groups(rows).values()), [["a","b"],["c"]])

    def test_duplicate_id_rejected(self):
        with self.assertRaises(ValueError):
            connected_groups([row("a","x","s"), row("a","y","t")])

    def test_all_partitions_and_label_blind_determinism(self):
        rows = [row(str(i), str(i), "acyclic") for i in range(30)]
        rows += [row("b"+str(i), "B"+str(i), "large") for i in range(8)]
        a = assign_splits(rows)
        self.assertEqual(a, assign_splits([{**r, "original_logS": "missing"} for r in reversed(rows)]))
        self.assertEqual(len(a), len(rows))
        self.assertEqual({bucket for _,bucket in a.values()}, {"test", *(f"dev_{i}" for i in range(5))})
        self.assertTrue(all(a["b"+str(i)][1] == "dev_0" for i in range(8)))
        assert_no_group_overlap(rows, a)

    def test_leakage_rejected(self):
        rows = [row("a", "X", "s1"), row("b", "X", "s2")]
        with self.assertRaises(ValueError):
            assert_no_group_overlap(rows, {"a": ("g", "test"), "b": ("g", "dev_0")})
        rows = [row("a", "X", "s1"), row("b", "Y", "s1")]
        with self.assertRaises(ValueError):
            assert_no_group_overlap(rows, {"a": ("g", "test"), "b": ("h", "dev_0")})

    def test_nearest_neighbor(self):
        fps = {i: FP.GetFingerprint(Chem.MolFromSmiles(s)) for i,s in (("a","CCO"),("b","CC"),("c","CCO"))}
        self.assertEqual(nearest(fps["a"], ["b","c"], fps), ("c",1.0))

    def test_insufficient_groups(self):
        with self.assertRaises(ValueError):
            assign_splits([row("a","X","acyclic")])
