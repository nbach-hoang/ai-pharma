"""Synthetic fixtures only: these are not extracted experimental evidence."""

import contextlib
import csv
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from ai_pharma.evidence import (
    MEASUREMENT_FIELDS, SOURCE_FIELDS, audit_project, main, markdown_report,
    read_table, to_log_molar,
)


class ConversionTests(unittest.TestCase):
    def test_molar_prefixes(self):
        for unit, value in (("mol/L", 0.001), ("mmol/L", 1),
                            ("umol/L", 1000), ("nmol/L", 1000000)):
            with self.subTest(unit=unit):
                self.assertAlmostEqual(to_log_molar(value, unit), -3)

    def test_mass_units_use_molar_mass(self):
        for unit, value in (("g/L", 1), ("mg/L", 1000),
                            ("mg/mL", 1), ("ug/mL", 1000), ("ng/mL", 1000000)):
            with self.subTest(unit=unit):
                self.assertAlmostEqual(to_log_molar(value, unit, 1000), -3)

    def test_negative_and_zero_log_values_are_valid(self):
        self.assertEqual(to_log_molar(-6, "log10(mol/L)"), -6)
        self.assertEqual(to_log_molar(0, "log10(mol/L)"), 0)

    def test_invalid_values_do_not_become_labels(self):
        for value in ("nan", "inf", "-inf", "unknown", "", 0, -1):
            with self.subTest(value=value), self.assertRaises(ValueError):
                to_log_molar(value, "mol/L")

    def test_log_values_must_be_finite(self):
        for value in ("nan", "inf", "-inf"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                to_log_molar(value, "log10(mol/L)")

    def test_mass_units_require_positive_finite_molar_mass(self):
        for mw in (None, "unknown", 0, -1, "nan", "inf"):
            with self.subTest(mw=mw), self.assertRaises(ValueError):
                to_log_molar(1, "mg/L", mw)

    def test_ambiguous_units_rejected(self):
        for unit in ("%", "mole_fraction", "log(mg/L)", "M"):
            with self.subTest(unit=unit), self.assertRaises(ValueError):
                to_log_molar(1, unit)

    def test_extreme_positive_concentrations_avoid_underflow(self):
        self.assertAlmostEqual(to_log_molar(1e-300, "nmol/L"), -309)


class IntakeTests(unittest.TestCase):
    def setUp(self):
        workspace = Path(__file__).resolve().parents[1]
        scratch = (workspace / ".test_tmp").resolve()
        if not scratch.is_relative_to(workspace):
            raise ValueError("test scratch must stay inside the workspace")
        scratch.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="ai_pharma_test_", dir=scratch)
        self.root = Path(self.temp.name).resolve()
        if not self.root.is_relative_to(scratch):
            raise ValueError("test cleanup target must stay inside test scratch")
        self.addCleanup(self.temp.cleanup)
        (self.root / "config").mkdir()
        (self.root / "data/curation").mkdir(parents=True)
        self.protocol = {
            "study_id": "synthetic-test", "version": "0.1", "date": "2026-11-04",
            "status": "synthetic_fixture", "target_representation": "log10(mol/L)",
            "primary_endpoints": ["intrinsic_equilibrium", "total_equilibrium"],
            "unknown_marker": "unknown",
        }
        self.write_protocol()
        self.source = {
            "source_id": "SYNTHETIC", "title": "Synthetic source, not a paper",
            "url": "https://example.org/synthetic", "source_type": "primary_study",
            "access_status": "full_text", "checked_on": "2026-11-04", "license": "unknown",
            "snapshot_path": "", "sha256": "", "notes": "Test fixture only",
        }
        self.measurement = {
            "measurement_id": "SYNTHETIC-M1", "compound_id": "SYNTHETIC-C1",
            "compound_name": "Synthetic compound", "structure_smiles": "CCO",
            "structure_status": "verified", "source_id": "SYNTHETIC",
            "source_locator": "Synthetic table 1 row 1", "endpoint": "intrinsic_equilibrium",
            "relation": "=", "value": "1", "unit": "mmol/L",
            "molecular_weight_g_mol": "unknown", "solvent": "water",
            "pH": "7.0", "temperature_C": "25", "method": "synthetic equilibrium method",
            "solid_form": "synthetic stated form", "review_status": "verified",
            "review_notes": "Synthetic human-review flag; not actual evidence",
        }
        self.write_tables()

    def write_protocol(self):
        (self.root / "config/study_protocol.json").write_text(json.dumps(self.protocol), encoding="utf-8")

    def write_table(self, name, fields, rows):
        with (self.root / f"data/curation/{name}.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def write_tables(self, measurements=None, sources=None):
        self.write_table("sources", SOURCE_FIELDS, [self.source] if sources is None else sources)
        self.write_table("measurements", MEASUREMENT_FIELDS,
                         [self.measurement] if measurements is None else measurements)

    def run_audit(self):
        self.write_tables()
        return audit_project(self.root)

    def test_traceable_exact_record_converts_and_is_ready_only_for_pair_review(self):
        result = audit_project(self.root)
        self.assertEqual(result["counts"]["errors"], 0)
        self.assertEqual(result["counts"]["ready_for_pair_review"], 1)
        self.assertAlmostEqual(result["records"][0]["log_s_mol_l"], -3)

    def test_unknown_conditions_preserved_but_not_review_ready(self):
        for field in ("solvent", "pH", "temperature_C", "method", "solid_form"):
            with self.subTest(field=field):
                original = self.measurement[field]
                self.measurement[field] = "unknown"
                result = self.run_audit()
                self.assertEqual(result["counts"]["errors"], 0)
                self.assertEqual(result["counts"]["ready_for_pair_review"], 0)
                self.assertTrue(any("unknown conditions" in issue["message"] for issue in result["issues"]))
                self.measurement[field] = original

    def test_blank_conditions_require_explicit_unknown_marker(self):
        self.measurement["pH"] = ""
        self.assertGreater(self.run_audit()["counts"]["errors"], 0)

    def test_missing_mass_basis_retains_original_value_without_molar_label(self):
        self.measurement.update(value="40.1", unit="ng/mL", molecular_weight_g_mol="unknown")
        result = self.run_audit()
        self.assertEqual(result["counts"]["errors"], 0)
        self.assertIsNone(result["records"][0]["log_s_mol_l"])
        self.assertEqual(result["counts"]["ready_for_pair_review"], 0)
        self.assertTrue(any("conversion deferred" in x["message"] for x in result["issues"]))

    def test_unknown_mass_basis_does_not_hide_invalid_concentration(self):
        for value in ("0", "-1", "nan"):
            with self.subTest(value=value):
                self.measurement.update(value=value, unit="ng/mL", molecular_weight_g_mol="unknown")
                self.assertGreater(self.run_audit()["counts"]["errors"], 0)

    def test_censored_and_approximate_values_never_produce_point_labels(self):
        for relation in ("<", "<=", ">", ">=", "~"):
            with self.subTest(relation=relation):
                self.measurement["relation"] = relation
                result = self.run_audit()
                self.assertIsNone(result["records"][0]["log_s_mol_l"])
                self.assertEqual(result["counts"]["ready_for_pair_review"], 0)

    def test_kinetic_and_unspecified_endpoints_not_primary_evidence(self):
        for endpoint in ("kinetic", "unspecified"):
            with self.subTest(endpoint=endpoint):
                self.measurement["endpoint"] = endpoint
                result = self.run_audit()
                self.assertEqual(result["counts"]["errors"], 0)
                self.assertEqual(result["counts"]["ready_for_pair_review"], 0)

    def test_missing_source_is_an_error(self):
        self.measurement["source_id"] = "UNREGISTERED"
        self.assertGreater(self.run_audit()["counts"]["errors"], 0)

    def test_search_preview_cannot_support_verified_measurement(self):
        self.source["access_status"] = "search_preview"
        result = self.run_audit()
        self.assertGreater(result["counts"]["errors"], 0)
        self.assertEqual(result["counts"]["ready_for_pair_review"], 0)

    def test_duplicate_measurement_id_invalidates_both_rows(self):
        self.write_tables(measurements=[self.measurement, dict(self.measurement)])
        result = audit_project(self.root)
        self.assertGreater(result["counts"]["errors"], 0)
        self.assertEqual(result["counts"]["ready_for_pair_review"], 0)

    def test_duplicate_source_id_invalidates_linked_measurements(self):
        self.write_tables(sources=[self.source, dict(self.source)])
        result = audit_project(self.root)
        self.assertGreater(result["counts"]["errors"], 0)
        self.assertEqual(result["counts"]["ready_for_pair_review"], 0)

    def test_unknown_locator_cannot_pass(self):
        self.measurement["source_locator"] = "unknown"
        self.assertGreater(self.run_audit()["counts"]["errors"], 0)

    def test_pending_and_excluded_records_never_ready(self):
        for status in ("pending", "excluded"):
            with self.subTest(status=status):
                self.measurement["review_status"] = status
                self.assertEqual(self.run_audit()["counts"]["ready_for_pair_review"], 0)

    def test_pending_structure_never_ready(self):
        self.measurement["structure_status"] = "pending"
        self.assertEqual(self.run_audit()["counts"]["ready_for_pair_review"], 0)

    def test_verified_structure_requires_smiles(self):
        self.measurement["structure_smiles"] = "unknown"
        self.assertGreater(self.run_audit()["counts"]["errors"], 0)

    def test_verified_or_excluded_measurement_requires_review_notes(self):
        for status in ("verified", "excluded"):
            with self.subTest(status=status):
                self.measurement["review_status"] = status
                self.measurement["review_notes"] = "unknown"
                self.assertGreater(self.run_audit()["counts"]["errors"], 0)

    def test_impossible_temperature_and_nonfinite_ph_rejected(self):
        self.measurement["temperature_C"] = "-273.15"
        self.measurement["pH"] = "nan"
        self.assertGreaterEqual(self.run_audit()["counts"]["errors"], 2)

    def test_invalid_source_date_not_ready(self):
        self.source["checked_on"] = "2026-02-30"
        result = self.run_audit()
        self.assertGreater(result["counts"]["errors"], 0)
        self.assertEqual(result["counts"]["ready_for_pair_review"], 0)

    def test_no_source_check_allows_unknown_date(self):
        self.source.update(access_status="not_checked", checked_on="unknown")
        self.measurement["review_status"] = "pending"
        self.assertEqual(self.run_audit()["counts"]["errors"], 0)

    def test_snapshot_checksum_is_verified(self):
        snapshot = self.root / "synthetic_source.txt"
        snapshot.write_bytes(b"synthetic source snapshot")
        self.source.update(snapshot_path="synthetic_source.txt",
                           sha256=hashlib.sha256(snapshot.read_bytes()).hexdigest())
        self.assertEqual(self.run_audit()["counts"]["errors"], 0)
        snapshot.write_bytes(b"changed source snapshot")
        result = self.run_audit()
        self.assertGreater(result["counts"]["errors"], 0)
        self.assertEqual(result["counts"]["ready_for_pair_review"], 0)

    def test_snapshot_path_cannot_escape_project(self):
        self.source.update(snapshot_path="../outside.txt", sha256="0" * 64)
        result = self.run_audit()
        self.assertTrue(any("within the project" in item["message"] for item in result["issues"]))

    def test_partial_snapshot_metadata_is_error(self):
        self.source["snapshot_path"] = "missing.txt"
        self.assertGreater(self.run_audit()["counts"]["errors"], 0)

    def test_malformed_csv_header_or_row_fails(self):
        path = self.root / "data/curation/measurements.csv"
        for text in ("measurement_id,measurement_id\na,b\n",
                     ",".join(MEASUREMENT_FIELDS) + "\nshort,row\n",
                     ",".join(MEASUREMENT_FIELDS) + "\n" + ",".join(["x"] * 20) + "\n"):
            with self.subTest(text=text[:50]):
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_table(path, MEASUREMENT_FIELDS)

    def test_protocol_target_must_match_supported_representation(self):
        self.protocol["target_representation"] = "log(mg/L)"
        self.write_protocol()
        with self.assertRaises(ValueError):
            audit_project(self.root)

    def test_empty_intake_report_is_explicit_and_does_not_change_inputs(self):
        self.write_tables(measurements=[])
        path = self.root / "data/curation/measurements.csv"
        before = path.read_bytes()
        result = audit_project(self.root)
        self.assertEqual(result["counts"]["errors"], 0)
        self.assertEqual(result["counts"]["measurement_rows"], 0)
        self.assertIn("No experimental evidence has been entered", markdown_report(result))
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(result["input_sha256"]["data/curation/measurements.csv"],
                         hashlib.sha256(before).hexdigest())

    def test_cli_fails_when_reviewed_evidence_required_but_absent(self):
        self.write_tables(measurements=[])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["audit", "--root", str(self.root), "--require-reviewed"]), 1)
            self.assertEqual(main(["audit", "--root", str(self.root)]), 0)
        report = json.loads((self.root / "reports/evidence_audit.json").read_text(encoding="utf-8"))
        self.assertEqual(report["counts"]["measurement_rows"], 0)

    def test_cli_reports_input_failure_without_claiming_success(self):
        (self.root / "config/study_protocol.json").write_text("broken json", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["audit", "--root", str(self.root)]), 2)


if __name__ == "__main__":
    unittest.main()
