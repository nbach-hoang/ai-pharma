"""Synthetic tests for structure standardisation, concentration conversion, and stereoisomer tracking."""

import copy
import importlib.util
import json
import unittest
from pathlib import Path

HAS_RDKIT = importlib.util.find_spec("rdkit") is not None
if HAS_RDKIT:
    from rdkit import Chem
    from ai_pharma.curation import (
        classify_replicate,
        convert_concentrations,
        process_candidates,
        standardize_molecule,
        summarize_curation,
    )


@unittest.skipUnless(HAS_RDKIT, "install requirements-chemistry.txt for curation tests")
class CurationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.policy = json.loads((self.root / "config/standardisation_policy.json").read_text(encoding="utf-8"))

    def test_standardize_molecule_valid_neutral_organic(self):
        smiles = "CCO"
        std_dict, err_reason, err_details = standardize_molecule(smiles, self.policy)
        self.assertIsNone(err_reason)
        self.assertEqual(std_dict["standard_smiles"], "CCO")
        self.assertEqual(std_dict["formula"], "C2H6O")
        self.assertEqual(std_dict["heavy_atom_count"], "3")
        self.assertAlmostEqual(float(std_dict["molecular_weight_g_mol"]), 46.0419, places=2)
        self.assertEqual(len(std_dict["connectivity_inchikey_14"]), 14)

    def test_standardize_molecule_normalizes_zwitterion_to_neutral(self):
        # 6-hydroxyquinoline zwitterion as seen in B-1228
        zwitterion = "[O-]c1ccc2ccc[nH+]c2c1"
        std_dict, err_reason, _ = standardize_molecule(zwitterion, self.policy)
        self.assertIsNone(err_reason)
        self.assertEqual(std_dict["standard_inchikey"], "QUUFTOGCVYWGNK-UHFFFAOYSA-N")
        self.assertEqual(std_dict["standard_smiles"], "O=c1ccc2ccc[nH]c-2c1")

    def test_standardize_invalid_smiles_rejected(self):
        for bad in ("", "invalid-smiles-string", "CCC("):
            with self.subTest(bad=bad):
                std_dict, err_reason, _ = standardize_molecule(bad, self.policy)
                self.assertIsNone(std_dict)
                self.assertEqual(err_reason, "invalid_smiles")

    def test_standardize_charged_molecule_rejected(self):
        charged = "C[N+](C)(C)C"
        std_dict, err_reason, _ = standardize_molecule(charged, self.policy)
        self.assertIsNone(std_dict)
        self.assertEqual(err_reason, "charged_molecule")

    def test_standardize_multiple_components_rejected(self):
        multi = "CC(=O)O.CCN"
        std_dict, err_reason, _ = standardize_molecule(multi, self.policy)
        self.assertIsNone(std_dict)
        self.assertEqual(err_reason, "multiple_components")

    def test_standardize_no_carbon_rejected(self):
        no_c = "O=P(O)(O)O"
        std_dict, err_reason, _ = standardize_molecule(no_c, self.policy)
        self.assertIsNone(std_dict)
        self.assertEqual(err_reason, "no_carbon")

    def test_standardize_outside_element_scope_rejected(self):
        silicon = "C[Si](C)(C)C"
        std_dict, err_reason, _ = standardize_molecule(silicon, self.policy)
        self.assertIsNone(std_dict)
        self.assertEqual(err_reason, "outside_element_scope")

    def test_convert_concentrations_arithmetic(self):
        # logS = -2.0, MW = 100.0 g/mol
        # mol/L = 10^-2 = 0.01 mol/L
        # g/L = 0.01 * 100.0 = 1.0 g/L
        log_s, mol_l, g_l = convert_concentrations("-2.0", 100.0)
        self.assertEqual(log_s, -2.0)
        self.assertAlmostEqual(mol_l, 0.01)
        self.assertAlmostEqual(g_l, 1.0)

    def test_convert_concentrations_invalid_values(self):
        for bad in ("nan", "inf", "-inf", "not-a-number"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    convert_concentrations(bad, 100.0)

    def test_classify_replicate_types(self):
        self.assertEqual(classify_replicate("G1", 1), "G1_single_source")
        self.assertEqual(classify_replicate("G1", 0), "G1_single_source")
        self.assertEqual(classify_replicate("G1", 2), "G1_collapsed_multi_source")
        self.assertEqual(classify_replicate("G1", 5), "G1_collapsed_multi_source")
        self.assertEqual(classify_replicate("G5", 3), "G5_consistent_averaged")
        self.assertEqual(classify_replicate("G2", 2), "other")

    def test_stereoisomer_grouping_in_process_candidates(self):
        # D-alanine and L-alanine share connectivity InChIKey but differ in stereochemistry
        d_ala_smi = "N[C@@H](C)C(=O)O"
        l_ala_smi = "N[C@H](C)C(=O)O"
        curated = {
            "SYN-D": {"ID": "SYN-D", "SMILES": d_ala_smi, "InChIKey": Chem.MolToInchiKey(Chem.MolFromSmiles(d_ala_smi)),
                      "Solubility": "-1.5", "Group": "G1", "Occurrences": "1", "SD": "0.0"},
            "SYN-L": {"ID": "SYN-L", "SMILES": l_ala_smi, "InChIKey": Chem.MolToInchiKey(Chem.MolFromSmiles(l_ala_smi)),
                      "Solubility": "-1.6", "Group": "G1", "Occurrences": "1", "SD": "0.0"},
            "SYN-ACHIRAL": {"ID": "SYN-ACHIRAL", "SMILES": "CCO", "InChIKey": Chem.MolToInchiKey(Chem.MolFromSmiles("CCO")),
                            "Solubility": "0.5", "Group": "G1", "Occurrences": "1", "SD": "0.0"},
        }
        audit = {
            "SYN-D": {"selected_source": "A", "raw_membership_count": "1", "source_memberships": "SYN-D"},
            "SYN-L": {"selected_source": "B", "raw_membership_count": "1", "source_memberships": "SYN-L"},
            "SYN-ACHIRAL": {"selected_source": "A", "raw_membership_count": "1", "source_memberships": "SYN-ACHIRAL"},
        }
        cand_ids = {"SYN-D", "SYN-L", "SYN-ACHIRAL"}

        std_rows, exclusions, stereo_group_map = process_candidates(cand_ids, curated, audit, self.policy)
        self.assertEqual(len(exclusions), 0)
        self.assertEqual(len(std_rows), 3)
        self.assertEqual(len(stereo_group_map), 1)

        row_map = {r["ID"]: r for r in std_rows}
        self.assertTrue(row_map["SYN-D"]["stereoisomer_group_id"].startswith("STEREO_GROUP_"))
        self.assertEqual(row_map["SYN-D"]["stereoisomer_group_id"], row_map["SYN-L"]["stereoisomer_group_id"])
        self.assertEqual(row_map["SYN-ACHIRAL"]["stereoisomer_group_id"], "")

        # Verify experimental conditions remain unknown
        for col in ("endpoint", "solvent", "pH", "temperature_C", "method", "solid_form"):
            self.assertEqual(row_map["SYN-D"][col], "unknown")

    def test_curation_summary_records_zero_model_ready_rows(self):
        row = {
            "ID": "SYN-1", "standard_smiles": "CCO", "standard_inchikey": "KEY-1",
            "connectivity_inchikey_14": "CONN-1", "stereoisomer_group_id": "",
            "original_smiles": "CCO", "original_inchikey": "KEY-1", "original_logS": "-2.0",
            "solubility_mol_L": "1.00000000e-02", "solubility_g_L": "4.60419000e-01",
            "replicate_type": "G1_single_source", "endpoint": "unknown", "solvent": "unknown",
            "pH": "unknown", "temperature_C": "unknown", "method": "unknown", "solid_form": "unknown",
        }
        details = summarize_curation([row], [], {}, self.policy)
        self.assertEqual(details["standardised_records"], 1)
        self.assertEqual(details["model_ready_rows"], 0)
        self.assertFalse(details["modelling_authorised"])
        self.assertTrue(details["condition_columns_all_unknown"])


if __name__ == "__main__":
    unittest.main()
