"""Checks that catch transcription, row-selection, and source-integrity failures."""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from ai_pharma.literature import (
    build_pilot, load_pack, pilot_csv_bytes, pilot_rows, project_path,
    snapshot_status, verify_xml_value,
)


class LiteratureTests(unittest.TestCase):
    def setUp(self):
        self.workspace = Path(__file__).resolve().parents[1]
        scratch = (self.workspace / ".test_tmp").resolve()
        self.assertTrue(scratch.is_relative_to(self.workspace))
        scratch.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="literature_test_", dir=scratch)
        self.root = Path(self.temp.name).resolve()
        self.assertTrue(self.root.is_relative_to(scratch))
        self.addCleanup(self.temp.cleanup)

    def test_reviewed_pack_preserves_original_values_units_and_separate_media(self):
        rows = pilot_rows(load_pack(self.workspace))
        self.assertEqual(len(rows), 15)
        self.assertEqual(len({row["compound_id"] for row in rows}), 10)
        by_id = {row["measurement_id"]: row for row in rows}
        self.assertEqual(by_id["ACACETIN2021_WATER"]["unit"], "ng/mL")
        self.assertEqual(by_id["ACACETIN2021_WATER"]["value"], "40.1")
        self.assertEqual(by_id["JANGID2018_TRIS"]["value"], "505.09")
        self.assertEqual(by_id["JANGID2018_TRIS"]["temperature_C"], "unknown")
        self.assertTrue(all(row["review_status"] == "pending" for row in rows))
        self.assertTrue(all(row["structure_status"] == "pending" for row in rows))

    def test_duplicate_transcription_ids_rejected(self):
        pack = copy.deepcopy(load_pack(self.workspace))
        study = pack["studies"][0]
        study["records"].append(copy.deepcopy(study["records"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            pilot_rows(pack)

    def test_check_detects_manual_value_change_without_overwriting_it(self):
        (self.root / "data/literature").mkdir(parents=True)
        (self.root / "data/curation").mkdir()
        pack = load_pack(self.workspace)
        (self.root / "data/literature/pilot_extraction.json").write_text(json.dumps(pack), encoding="utf-8")
        path = self.root / "data/curation/measurements.csv"
        path.write_bytes(pilot_csv_bytes(pack))
        build_pilot(self.root, check=True)
        changed = path.read_bytes().replace(b",3.27,", b",32.7,", 1)
        path.write_bytes(changed)
        with self.assertRaisesRegex(ValueError, "differs"):
            build_pilot(self.root, check=True)
        self.assertEqual(path.read_bytes(), changed)

    def xml(self, rows):
        path = self.root / "synthetic.xml"
        path.write_text('<article><table-wrap id="T"><table>' + rows + '</table></table-wrap></article>', encoding="utf-8")
        return path

    def test_xml_check_selects_untreated_column_and_checks_reported_value(self):
        path = self.xml("<tr><td>Rutin</td><td>110</td><td>400</td></tr>")
        check = {"table_id": "T", "row_label": "Rutin", "value_column": 1, "display_value": "110"}
        verify_xml_value(path, check, "110")
        with self.assertRaisesRegex(ValueError, "mean differs"):
            verify_xml_value(path, check, "400")
        check["value_column"] = 2
        with self.assertRaisesRegex(ValueError, "cell differs"):
            verify_xml_value(path, check, "110")

    def test_xml_check_rejects_ambiguous_row_and_changed_uncertainty(self):
        path = self.xml("<tr><td>Water</td><td>40.1 ± 7.3</td></tr>")
        check = {"table_id": "T", "row_label": "Water", "value_column": 1, "display_value": "40.1 ± 7.3"}
        verify_xml_value(path, check, "40.1")
        check["display_value"] = "40.1 ± 7.1"
        with self.assertRaisesRegex(ValueError, "cell differs"):
            verify_xml_value(path, check, "40.1")
        path = self.xml("<tr><td>Water</td><td>1</td></tr><tr><td>Water</td><td>2</td></tr>")
        with self.assertRaisesRegex(ValueError, "not uniquely"):
            verify_xml_value(path, check, "1")

    def test_snapshot_path_cannot_escape_project(self):
        with self.assertRaisesRegex(ValueError, "within project"):
            project_path(self.root, "../outside.xml")

    def test_snapshot_checks_distinguish_missing_and_changed_bytes(self):
        (self.root / "data/raw").mkdir(parents=True)
        manifest = {"files": [{"source_id": "SYNTHETIC", "path": "sample.txt", "sha256": "0" * 64}]}
        (self.root / "data/raw/source_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        self.assertEqual(snapshot_status(self.root)[0]["status"], "missing")
        (self.root / "sample.txt").write_text("changed bytes", encoding="utf-8")
        self.assertEqual(snapshot_status(self.root)[0]["status"], "checksum_mismatch")

    def test_committed_csv_matches_reviewed_transcription(self):
        build_pilot(self.workspace, check=True)


if __name__ == "__main__":
    unittest.main()
