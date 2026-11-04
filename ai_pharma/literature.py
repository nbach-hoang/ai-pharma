"""Rebuild reviewed transcriptions and verify/retrieve original source snapshots."""

import argparse
import csv
import io
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from .evidence import MEASUREMENT_FIELDS, checksum


PACK = "data/literature/pilot_extraction.json"
MANIFEST = "data/raw/source_manifest.json"


def project_path(root, relative):
    path = (root / relative).resolve()
    if Path(relative).is_absolute() or not path.is_relative_to(root):
        raise ValueError(f"path must stay within project: {relative}")
    return path


def load_pack(root):
    return json.loads((root / PACK).read_text(encoding="utf-8"))


def pilot_rows(pack):
    rows = []
    ids = set()
    for study in pack["studies"]:
        for entry in study["records"]:
            row = {**pack["defaults"], **study["defaults"], **entry["measurement"],
                   "source_id": study["source_id"]}
            if set(row) != set(MEASUREMENT_FIELDS):
                raise ValueError("pilot record fields do not match measurement schema")
            if row["measurement_id"] in ids:
                raise ValueError("duplicate pilot measurement_id")
            ids.add(row["measurement_id"])
            if any(not isinstance(value, str) for value in row.values()):
                raise ValueError("transcribed CSV values must be strings to preserve reported precision")
            rows.append(row)
    return rows


def pilot_csv_bytes(pack):
    return rows_csv_bytes(pilot_rows(pack))


def rows_csv_bytes(rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=MEASUREMENT_FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def reviewed_pilot_rows(root, structures=None):
    """Apply scientific review separately from the frozen source transcription."""
    rows = pilot_rows(load_pack(root))
    path = root / "data/curation/measurement_reviews.json"
    if not path.exists():
        return rows
    reviews = json.loads(path.read_text(encoding="utf-8"))["reviews"]
    if structures is None:
        structures = json.loads((root / "data/structures/verified_structures.json").read_text(encoding="utf-8"))
    registry = {item["compound_id"]: item for item in structures["compounds"]}
    by_id = {item["measurement_id"]: item for item in reviews}
    if len(by_id) != len(reviews) or set(by_id) != {row["measurement_id"] for row in rows}:
        raise ValueError("measurement review must cover every source row exactly once")
    for row in rows:
        review = by_id[row["measurement_id"]]
        if set(review) != {"measurement_id", "compound_id", "review_status", "disposition", "review_note"}:
            raise ValueError("review overlay may not change original values, units or conditions")
        if review["compound_id"] != row["compound_id"]:
            raise ValueError("review compound does not match the original source record")
        if (review["review_status"], review["disposition"]) not in {
            ("verified", "restricted_descriptive"), ("excluded", "excluded_primary")
        }:
            raise ValueError("completed scientific review requires a conservative explicit disposition")
        reference = registry[row["compound_id"]]
        if not reference["has_pilot_measurement"]:
            raise ValueError("unmeasured reference cannot be used as a pilot measurement")
        row["structure_smiles"] = reference["reference_smiles"]
        row["structure_status"] = "verified"
        row["review_status"] = review["review_status"]
        row["review_notes"] += (" " + review["review_note"] +
                                f" Reference structure: PubChem CID {reference['reference_cid']}; "
                                f"scope {reference['structure_scope']}. Original source supplied no SMILES; "
                                "reference molecular mass is not substituted for experimental mass basis.")
    return rows


def build_pilot(root, check=False):
    expected = rows_csv_bytes(reviewed_pilot_rows(root))
    target = root / "data/curation/measurements.csv"
    if check:
        if target.read_bytes() != expected:
            raise ValueError("measurements.csv differs from the reviewed transcription; rebuild or review the change")
    else:
        target.write_bytes(expected)


def snapshot_status(root, fetch=False):
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    results = []
    for item in manifest["files"]:
        target = project_path(root, item["path"])
        if not target.exists() and fetch:
            request = urllib.request.Request(item["url"], headers={"User-Agent": "ai-pharma-literature-audit/0.1"})
            # Validate bytes before writing; a changed release needs manual review.
            import hashlib
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = response.read()
            if hashlib.sha256(payload).hexdigest() != item["sha256"]:
                raise ValueError(f"source bytes changed: {item['path']}; review rather than accepting a new checksum")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
        status = "missing"
        if target.is_file():
            status = "verified" if checksum(target) == item["sha256"] else "checksum_mismatch"
        results.append({"source_id": item["source_id"], "path": item["path"], "status": status})
    return results


def text(element):
    return " ".join("".join(element.itertext()).split())


def verify_xml_value(snapshot, source_check, value):
    document = ET.parse(snapshot)
    table = document.find(f".//table-wrap[@id='{source_check['table_id']}']")
    if table is None:
        raise ValueError("source table not found")
    candidates = []
    for tr in table.findall(".//tr"):
        cells = [text(cell) for cell in tr if cell.tag in {"td", "th"}]
        if cells and cells[0] == source_check["row_label"]:
            candidates.append(cells)
        elif source_check.get("label_column") is not None:
            column = source_check["label_column"]
            if len(cells) > column and cells[column] == source_check["row_label"]:
                candidates.append(cells)
    if len(candidates) != 1:
        raise ValueError("source row not uniquely identified")
    display = candidates[0][source_check["value_column"]]
    expected = source_check["display_value"]
    if display != expected:
        raise ValueError(f"source cell differs from transcription: {display!r} != {expected!r}")
    match = re.fullmatch(r"([0-9.eE+-]+)(?:\s*±\s*([0-9.eE+-]+))?", display)
    if not match or float(match.group(1)) != float(value):
        raise ValueError("source mean differs from measurement value")


def verify_transcriptions(root, require_snapshots=False):
    pack = load_pack(root)
    rows = pilot_rows(pack)
    build_pilot(root, check=True)
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    hashes = {entry["path"]: entry["sha256"] for entry in manifest["files"]}
    xml_checked = 0
    manual = 0
    unavailable = 0
    for study in pack["studies"]:
        for entry in study["records"]:
            check = entry.get("source_check")
            if not check:
                if entry.get("verification") != "visual_PDF_review":
                    raise ValueError("record requires either XML verification or documented visual PDF review")
                manual += 1
                continue
            relative = check["snapshot_path"]
            snapshot = project_path(root, relative)
            if relative not in hashes:
                raise ValueError("transcription source not in snapshot manifest")
            if not snapshot.exists():
                unavailable += 1
                if require_snapshots:
                    raise ValueError(f"source snapshot missing: {relative}; run snapshots --fetch")
                continue
            if checksum(snapshot) != hashes[relative]:
                raise ValueError(f"source checksum mismatch: {relative}")
            verify_xml_value(snapshot, check, entry["measurement"]["value"])
            xml_checked += 1
    return {"measurement_rows": len(rows), "compound_ids": len({row["compound_id"] for row in rows}),
            "CSV_matches_transcription": True, "XML_source_cells_verified": xml_checked,
            "visually_reviewed_PDF_records": manual, "XML_checks_unavailable": unavailable,
            "scientific_pair_review": ("completed_with_narrowed_scope"
                                       if (root / "data/curation/cp1_decision.json").exists()
                                       else "pending_step_1.3")}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "verify", "snapshots"])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--check", action="store_true", help="build: compare without rewriting CSV")
    parser.add_argument("--fetch", action="store_true", help="snapshots: retrieve missing original files")
    parser.add_argument("--require-snapshots", action="store_true", help="verify: require original files")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if args.command == "build":
            build_pilot(root, check=args.check)
            result = {"pilot_csv": "matches" if args.check else "rebuilt"}
        elif args.command == "snapshots":
            result = snapshot_status(root, fetch=args.fetch)
            print(json.dumps(result, indent=2))
            return 0 if all(item["status"] == "verified" for item in result) else 1
        else:
            if args.require_snapshots:
                if any(item["status"] != "verified" for item in snapshot_status(root)):
                    raise ValueError("missing or changed source snapshot; run snapshots --fetch and review failures")
            result = verify_transcriptions(root, args.require_snapshots)
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, KeyError, IndexError, ET.ParseError) as exc:
        print(f"Literature check failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
