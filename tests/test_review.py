"""Scientific regression checks for identity, graph edits and conservative pair use."""

import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from ai_pharma.literature import load_pack, pilot_rows, reviewed_pilot_rows

HAS_RDKIT = importlib.util.find_spec("rdkit") is not None
if HAS_RDKIT:
    from rdkit import Chem
    from ai_pharma.review import assess_pairs, single_edit_matches, verify_references


@unittest.skipUnless(HAS_RDKIT, "install requirements-chemistry.txt for molecular-graph checks")
class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        cls.structures = verify_references(cls.root)
        cls.refs = {row["compound_id"]: row for row in cls.structures["compounds"]}
        cls.rows = reviewed_pilot_rows(cls.root)
        cls.pairs = json.loads((cls.root / "data/curation/pair_review.json").read_text(encoding="utf-8"))

    def mol(self, compound):
        return Chem.MolFromSmiles(self.refs[compound]["reference_smiles"])

    def test_exact_hydroxylation_changes(self):
        for a, b in (("chrysin", "apigenin"), ("chrysin", "baicalein"),
                     ("apigenin", "luteolin"), ("kaempferol", "quercetin")):
            with self.subTest(a=a, b=b):
                self.assertTrue(single_edit_matches(self.mol(a), self.mol(b), "hydroxylation"))

    def test_positional_isomers_are_not_mislabelled_as_oh_addition(self):
        self.assertEqual(self.refs["apigenin"]["reference_formula"], self.refs["baicalein"]["reference_formula"])
        self.assertFalse(single_edit_matches(self.mol("apigenin"), self.mol("baicalein"), "hydroxylation"))

    def test_o_methylation_requires_the_exact_one_step_product(self):
        self.assertTrue(single_edit_matches(self.mol("apigenin"), self.mol("acacetin"), "O-methylation"))
        self.assertFalse(single_edit_matches(self.mol("chrysin"), self.mol("acacetin"), "O-methylation"))

    def test_named_stereoisomer_is_not_replaced_by_unspecified_naringenin(self):
        self.assertEqual(self.refs["naringenin"]["reference_cid"], 439246)
        self.assertIn("@", self.refs["naringenin"]["reference_smiles"])
        self.assertIn("@", self.refs["catechin"]["reference_smiles"])

    def test_parent_graph_does_not_resolve_hydrate_or_molar_mass_basis(self):
        record = self.refs["morin_hydrate"]
        self.assertEqual(record["reference_formula"], "C15H10O7")
        self.assertEqual(record["structure_scope"], "parent_excluding_unknown_hydrate")
        self.assertTrue(all(row["molecular_weight_g_mol"] == "unknown" for row in self.rows))

    def test_review_overlay_preserves_every_reported_value_unit_and_condition(self):
        original = {row["measurement_id"]: row for row in pilot_rows(load_pack(self.root))}
        allowed = {"structure_smiles", "structure_status", "review_status", "review_notes"}
        for row in self.rows:
            for key in row.keys() - allowed:
                self.assertEqual(row[key], original[row["measurement_id"]][key], (row["measurement_id"], key))

    def test_descriptive_ratios_keep_direction_and_do_not_imply_primary_eligibility(self):
        output = assess_pairs(self.structures, self.rows, self.pairs)
        by_id = {row["pair_id"]: row for row in output}
        self.assertAlmostEqual(by_id["OH_4PRIME"]["reported_ratio_right_over_left"], 3.27 / 4.34)
        self.assertLess(by_id["OH_4PRIME"]["reported_delta_logS_right_minus_left"], 0)
        self.assertAlmostEqual(by_id["OH_6"]["reported_ratio_right_over_left"], 27.42 / 4.34)
        self.assertAlmostEqual(by_id["OH_3PRIME"]["reported_ratio_right_over_left"], 59.95 / 3.27)
        self.assertTrue(all(row["primary_equilibrium_eligible"] is False for row in output))

    def test_blocked_pairs_never_get_a_numerical_solubility_difference(self):
        output = assess_pairs(self.structures, self.rows, self.pairs)
        blocked = [row for row in output if row["status"].startswith("blocked_")]
        self.assertEqual(len(blocked), 2)
        self.assertTrue(all(row["reported_ratio_right_over_left"] is None for row in blocked))
        self.assertTrue(all(row["reported_delta_logS_right_minus_left"] is None for row in blocked))

    def test_cross_source_pair_cannot_be_promoted_to_descriptive_comparison(self):
        pairs = copy.deepcopy(self.pairs)
        pairs["pairs"][3]["status"] = "restricted_descriptive"
        with self.assertRaisesRegex(ValueError, "one source"):
            assess_pairs(self.structures, self.rows, pairs)

    def test_controlled_equilibrium_eligibility_cannot_be_asserted_in_cp1(self):
        pairs = copy.deepcopy(self.pairs)
        pairs["pairs"][0]["status"] = "primary_eligible"
        with self.assertRaisesRegex(ValueError, "not primary eligibility"):
            assess_pairs(self.structures, self.rows, pairs)

    def test_mislinked_measurement_is_rejected(self):
        pairs = copy.deepcopy(self.pairs)
        pairs["pairs"][0]["left_measurement"] = "NG2005_BAICALEIN"
        with self.assertRaisesRegex(ValueError, "wrong measurement"):
            assess_pairs(self.structures, self.rows, pairs)

    def test_missing_measurement_decision_becomes_stale_if_evidence_is_added(self):
        rows = copy.deepcopy(self.rows)
        added = copy.deepcopy(rows[0])
        added.update(compound_id="kaempferol", measurement_id="SYNTHETIC_KAEMPFEROL")
        rows.append(added)
        with self.assertRaisesRegex(ValueError, "missing-measurement decision"):
            assess_pairs(self.structures, rows, self.pairs)

    def test_new_condition_mismatch_blocks_descriptive_ratio(self):
        rows = copy.deepcopy(self.rows)
        next(row for row in rows if row["measurement_id"] == "NG2005_APIGENIN")["temperature_C"] = "25"
        with self.assertRaisesRegex(ValueError, "do not share"):
            assess_pairs(self.structures, rows, self.pairs)

    def test_unmeasured_references_do_not_increase_pilot_compound_count(self):
        self.assertEqual(len(self.refs), 12)
        self.assertEqual(sum(row["has_pilot_measurement"] for row in self.refs.values()), 10)
        self.assertNotIn("kaempferol", {row["compound_id"] for row in self.rows})
        self.assertNotIn("quercetin", {row["compound_id"] for row in self.rows})


if __name__ == "__main__":
    unittest.main()
