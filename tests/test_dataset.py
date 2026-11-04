"""Synthetic data for provenance, label-selection bias and case exclusion checks."""

import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

HAS_RDKIT = importlib.util.find_spec("rdkit") is not None
if HAS_RDKIT:
    from rdkit import Chem
    from ai_pharma.dataset import audit_rows, group_consistent, summary, verify_snapshot


@unittest.skipUnless(HAS_RDKIT, "install requirements-chemistry.txt for dataset graph diagnostics")
class DatasetAuditTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.policy = json.loads((self.root / "config/dataset_audit_policy.json").read_text(encoding="utf-8"))
        self.row = self.molecule()

    def molecule(self, smiles="CCO", identifier="A-1"):
        mol = Chem.MolFromSmiles(smiles)
        return {"ID": identifier, "Name": "SYNTHETIC fixture, not a measured result",
                "SMILES": smiles, "InChI": Chem.MolToInchi(mol), "InChIKey": Chem.MolToInchiKey(mol),
                "Solubility": "-3", "SD": "0", "Occurrences": "1", "Group": "G1", "Prediction": "-5"}

    def audit(self, row=None, source=None, reserved=None):
        row = self.row if row is None else row
        source = copy.deepcopy(row) if source is None else source
        return audit_rows([row], {"A": [source]}, reserved or {}, self.policy)[0]

    def test_intake_is_not_a_condition_verified_modelling_dataset(self):
        row = self.audit()
        self.assertTrue(row["candidate_for_step_2_2"])
        self.assertFalse(row["primary_conditions_verified"])
        self.assertEqual(row["original_logS"], "-3")

    def test_prediction_assisted_groups_are_excluded_even_with_small_disagreement(self):
        for group, sd in (("G2", "0.7"), ("G3", "0.1")):
            with self.subTest(group=group):
                self.row.update(Group=group, SD=sd, Occurrences="2")
                row = self.audit()
                self.assertFalse(row["candidate_for_step_2_2"])
                self.assertIn("model_assisted_selection", row["all_flags"])

    def test_discordant_multiple_occurrences_are_excluded(self):
        self.row.update(Group="G4", SD="0.6", Occurrences="3")
        self.assertIn("discordant_repeats", self.audit()["all_flags"])

    def test_consistent_repeat_group_is_provisional_only(self):
        self.row.update(Group="G5", SD="0.1", Occurrences="3")
        row = self.audit()
        self.assertTrue(row["candidate_for_step_2_2"])
        self.assertFalse(row["primary_conditions_verified"])

    def test_group_boundary_follows_upstream_code_not_an_invented_error_bar(self):
        self.row.update(Group="G3", SD="0.5", Occurrences="2")
        self.assertTrue(group_consistent(self.row))
        self.row["Group"] = "G2"
        self.assertFalse(group_consistent(self.row))
        self.row.update(Group="G5", Occurrences="3")
        self.assertTrue(group_consistent(self.row))

    def test_inconsistent_occurrence_metadata_is_quarantined(self):
        self.row.update(Group="G5", SD="0.1", Occurrences="1")
        self.assertIn("inconsistent_group_metadata", self.audit()["all_flags"])

    def test_finite_positive_log_values_are_not_treated_as_invalid_concentrations(self):
        for value in ("-3", "0", "1.2"):
            with self.subTest(value=value):
                self.row["Solubility"] = value
                self.assertTrue(self.audit()["candidate_for_step_2_2"])

    def test_nonfinite_labels_cannot_become_candidates(self):
        for value in ("nan", "inf", "-inf"):
            with self.subTest(value=value):
                self.row["Solubility"] = value
                row = self.audit()
                self.assertFalse(row["candidate_for_step_2_2"])
                self.assertIn("nonfinite_label", row["all_flags"])

    def test_bad_or_empty_smiles_are_reported_without_repair(self):
        for smiles in ("not-a-SMILES", ""):
            with self.subTest(smiles=smiles):
                self.row["SMILES"] = smiles
                row = self.audit()
                self.assertIn("invalid_smiles", row["all_flags"])
                self.assertEqual(self.row["SMILES"], smiles)

    def test_charged_and_disconnected_species_stay_out_of_neutral_scope(self):
        charged = self.audit(self.molecule("C[N+](C)(C)C"))
        self.assertIn("charged_molecule", charged["all_flags"])
        salt = self.audit(self.molecule("CC(=O)[O-].[Na+]"))
        self.assertIn("multiple_components", salt["all_flags"])
        self.assertIn("outside_element_scope", salt["all_flags"])
        self.assertFalse(salt["candidate_for_step_2_2"])

    def test_scope_exclusions_do_not_silently_drop_unsupported_elements(self):
        row = self.audit(self.molecule("C[SiH3]"))
        self.assertIn("outside_element_scope", row["all_flags"])
        self.assertIn("Si", row["elements"])

    def test_case_study_is_excluded_by_connectivity_even_if_supplied_key_is_wrong(self):
        correct_key = self.row["InChIKey"]
        reserved = {correct_key.split("-")[0]: "SYNTHETIC_RESERVED_CASE"}
        self.row["InChIKey"] = "INCORRECT-SUPPLIED-KEY"
        row = self.audit(reserved=reserved)
        self.assertIn("reserved_case_study", row["all_flags"])
        self.assertIn("identifier_disagreement", row["all_flags"])
        self.assertFalse(row["candidate_for_step_2_2"])

    def test_provenance_requires_original_value_and_structure_to_match(self):
        source = copy.deepcopy(self.row)
        source["Solubility"] = "-4"
        self.assertIn("provenance_unresolved", self.audit(source=source)["all_flags"])
        source = copy.deepcopy(self.row)
        source["SMILES"] = "CCN"
        self.assertIn("provenance_unresolved", self.audit(source=source)["all_flags"])

    def test_missing_and_duplicate_source_ids_are_not_guessed(self):
        source = copy.deepcopy(self.row)
        source["ID"] = "A-2"
        self.assertIn("provenance_unresolved", self.audit(source=source)["all_flags"])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            audit_rows([self.row], {"A": [self.row, self.row]}, {}, self.policy)

    def test_duplicate_curated_ids_are_not_aggregated(self):
        with self.assertRaisesRegex(ValueError, "duplicate curated"):
            audit_rows([self.row, self.row], {"A": [self.row]}, {}, self.policy)

    def test_prediction_column_is_never_used_as_the_observed_label(self):
        source = copy.deepcopy(self.row)
        source["Prediction"] = "200"
        row = self.audit(source=source)
        self.assertTrue(row["candidate_for_step_2_2"])
        self.assertEqual(row["original_logS"], "-3")

    def test_source_memberships_do_not_become_independent_replicate_counts(self):
        second = copy.deepcopy(self.row)
        second["ID"] = "B-1"
        row = audit_rows([self.row], {"A": [self.row], "B": [second]}, {}, self.policy)[0]
        self.assertEqual(row["raw_membership_count"], 2)
        self.assertEqual(row["source_family_count"], 2)
        self.assertEqual(row["Occurrences"], "1")

    def test_audit_does_not_modify_original_rows(self):
        before = copy.deepcopy(self.row)
        self.audit()
        self.assertEqual(self.row, before)

    def test_step_2_1_cannot_authorise_fitting(self):
        self.policy["modelling_authorised"] = True
        with self.assertRaisesRegex(ValueError, "must not authorise"):
            self.audit()

    def test_summary_records_version_discrepancy_and_zero_model_ready_rows(self):
        self.policy["publication_filtered_source_sizes"] = {"A": 2}
        sources = {"A": [self.row]}
        rows = audit_rows([self.row], sources, {}, self.policy)
        result = summary([self.row], sources, rows, self.policy)
        self.assertEqual(result["publication_size_discrepancies"]["A"]["snapshot_prepared_rows"], 1)
        self.assertEqual(result["model_ready_rows"], 0)
        self.assertFalse(result["modelling_authorised"])

    def test_changed_snapshot_bytes_fail_before_data_are_accepted(self):
        scratch = (self.root / ".test_tmp").resolve()
        self.assertTrue(scratch.is_relative_to(self.root))
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="dataset_snapshot_", dir=scratch) as name:
            root = Path(name).resolve()
            self.assertTrue(root.is_relative_to(scratch))
            base = root / "data/raw/aqsoldb"
            (base / "data").mkdir(parents=True)
            payload = b"SYNTHETIC dataset bytes\n"
            (base / "sample.csv").write_bytes(payload)
            blob = hashlib.sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload).hexdigest()
            tree = {"sha": "SYNTHETIC_REVISION", "tree": [{"path": "sample.csv", "sha": blob}]}
            (base / "author_tree.json").write_text(json.dumps(tree), encoding="utf-8")
            (base / "data/LICENSE").write_text("CC0 1.0 Universal\n", encoding="utf-8")
            (base / "datacite_metadata.json").write_text(json.dumps({"data": {"attributes": {"rightsList": [{"rightsIdentifier": "cc0-1.0"}]}}}), encoding="utf-8")
            manifest = {"dataverse_file_equivalence_verified": False, "source_commit": "SYNTHETIC_REVISION", "files": [{"path": "data/raw/aqsoldb/sample.csv", "upstream_path": "sample.csv", "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(), "upstream_git_blob_sha1": blob}]}
            self.assertEqual(verify_snapshot(root, manifest), 1)
            (base / "sample.csv").write_bytes(b"Changed source bytes\n")
            with self.assertRaisesRegex(ValueError, "changed dataset source bytes"):
                verify_snapshot(root, manifest)


if __name__ == "__main__":
    unittest.main()
