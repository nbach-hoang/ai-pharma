"""Synthetic tests for Bemis-Murcko scaffolding, stereoisomer grouping, and case-study exposure audit."""

import importlib.util
import json
import unittest
from pathlib import Path

HAS_RDKIT = importlib.util.find_spec("rdkit") is not None
if HAS_RDKIT:
    from rdkit import Chem
    from ai_pharma.grouping import (
        audit_exposure,
        build_groups,
        extract_murcko_scaffold,
    )


@unittest.skipUnless(HAS_RDKIT, "install requirements-chemistry.txt for grouping tests")
class GroupingTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.policy = json.loads((self.root / "config/grouping_policy.json").read_text(encoding="utf-8"))

    def test_extract_murcko_scaffold_cyclic_and_acyclic(self):
        toluene = Chem.MolFromSmiles("Cc1ccccc1")
        self.assertEqual(extract_murcko_scaffold(toluene), "c1ccccc1")

        ethanol = Chem.MolFromSmiles("CCO")
        self.assertEqual(extract_murcko_scaffold(ethanol), "acyclic")

        butane = Chem.MolFromSmiles("CCCC")
        self.assertEqual(extract_murcko_scaffold(butane), "acyclic")

        naphthalene_deriv = Chem.MolFromSmiles("CCc1ccc2ccccc2c1")
        self.assertEqual(extract_murcko_scaffold(naphthalene_deriv), "c1ccc2ccccc2c1")

    def test_build_groups_scaffold_and_stereoisomer_deltas(self):
        # Synthetic rows: 2 stereoisomers of alanine (acyclic) with different labels, and 1 toluene (cyclic)
        rows = [
            {
                "ID": "SYN-D", "standard_smiles": "N[C@@H](C)C(=O)O", "standard_inchikey": "KEY-D-1",
                "connectivity_inchikey_14": "CONN-ALA", "stereoisomer_group_id": "STEREO_001",
                "original_logS": "-1.5",
            },
            {
                "ID": "SYN-L", "standard_smiles": "N[C@H](C)C(=O)O", "standard_inchikey": "KEY-L-1",
                "connectivity_inchikey_14": "CONN-ALA", "stereoisomer_group_id": "STEREO_001",
                "original_logS": "-1.8",
            },
            {
                "ID": "SYN-TOL", "standard_smiles": "Cc1ccccc1", "standard_inchikey": "KEY-TOL-1",
                "connectivity_inchikey_14": "CONN-TOL", "stereoisomer_group_id": "",
                "original_logS": "-2.2",
            },
        ]
        grouped_rows, stats, scaffold_counter = build_groups(rows)
        self.assertEqual(len(grouped_rows), 3)

        row_map = {r["ID"]: r for r in grouped_rows}
        # Alanine rows should be acyclic with delta 0.3000
        self.assertEqual(row_map["SYN-D"]["bemis_murcko_scaffold_smiles"], "acyclic")
        self.assertEqual(row_map["SYN-D"]["scaffold_group_id"], "SCAFFOLD_ACYCLIC")
        self.assertEqual(row_map["SYN-D"]["is_stereoisomer_collision"], "True")
        self.assertEqual(row_map["SYN-D"]["intra_group_logS_range"], "0.3000")

        self.assertEqual(row_map["SYN-L"]["scaffold_group_id"], "SCAFFOLD_ACYCLIC")
        self.assertEqual(row_map["SYN-L"]["intra_group_logS_range"], "0.3000")

        # Toluene should be cyclic with delta 0.0000
        self.assertEqual(row_map["SYN-TOL"]["bemis_murcko_scaffold_smiles"], "c1ccccc1")
        self.assertTrue(row_map["SYN-TOL"]["scaffold_group_id"].startswith("SCAFFOLD_"))
        self.assertNotEqual(row_map["SYN-TOL"]["scaffold_group_id"], "SCAFFOLD_ACYCLIC")
        self.assertEqual(row_map["SYN-TOL"]["is_stereoisomer_collision"], "False")
        self.assertEqual(row_map["SYN-TOL"]["intra_group_logS_range"], "0.0000")

        self.assertEqual(stats["stereoisomer_groups_count"], 1)
        self.assertAlmostEqual(stats["stereoisomer_delta_max"], 0.3000)
        self.assertEqual(stats["unique_bemis_murcko_scaffolds"], 1)
        self.assertEqual(stats["acyclic_molecules_count"], 2)

    def test_audit_exposure_detects_leakage_and_independence(self):
        registry = [
            {"compound_id": "holdout_safe", "reference_cid": "101", "reference_formula": "C10H10O",
             "reference_inchikey": "SAFEKEY-UHFFFAOYSA-N", "has_pilot_measurement": "True"},
            {"compound_id": "holdout_leaked", "reference_cid": "102", "reference_formula": "C10H10O2",
             "reference_inchikey": "LEAKKEY-UHFFFAOYSA-N", "has_pilot_measurement": "True"},
            {"compound_id": "contextual_present", "reference_cid": "103", "reference_formula": "C15H15O3",
             "reference_inchikey": "CONTKEY-UHFFFAOYSA-N", "has_pilot_measurement": "True"},
        ]
        holdouts = [
            {"compound_id": "holdout_safe"},
            {"compound_id": "holdout_leaked"},
        ]
        candidates = [
            {"ID": "CAND-1", "standard_inchikey": "LEAKKEY-UHFFFAOYSA-N", "connectivity_inchikey_14": "LEAKKEY"},
            {"ID": "CAND-2", "standard_inchikey": "CONTKEY-UHFFFAOYSA-N", "connectivity_inchikey_14": "CONTKEY"},
        ]
        all_curated = [
            {"ID": "CAND-1", "InChIKey": "LEAKKEY-UHFFFAOYSA-N"},
            {"ID": "CAND-2", "InChIKey": "CONTKEY-UHFFFAOYSA-N"},
        ]
        sources = {"A": all_curated}

        records = audit_exposure(registry, holdouts, candidates, all_curated, sources)
        rec_map = {r["compound_id"]: r for r in records}

        # Safe holdout
        self.assertEqual(rec_map["holdout_safe"]["exposure_status"], "unexposed_held_out")
        self.assertEqual(rec_map["holdout_safe"]["independence_verified"], "true")

        # Leaked holdout
        self.assertEqual(rec_map["holdout_leaked"]["exposure_status"], "exposed_in_candidate_pool")
        self.assertEqual(rec_map["holdout_leaked"]["independence_verified"], "false")

        # Contextual present
        self.assertEqual(rec_map["contextual_present"]["exposure_status"], "candidate_member")
        self.assertEqual(rec_map["contextual_present"]["independence_verified"], "false")


if __name__ == "__main__":
    unittest.main()
