"""Offline, conservative evidence intake; no chemical or model validation."""

import argparse
import csv
import hashlib
import json
import math
import platform
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlparse


SOURCE_FIELDS = (
    "source_id", "title", "url", "source_type", "access_status", "checked_on",
    "license", "snapshot_path", "sha256", "notes",
)
MEASUREMENT_FIELDS = (
    "measurement_id", "compound_id", "compound_name", "structure_smiles",
    "structure_status", "source_id", "source_locator", "endpoint", "relation",
    "value", "unit", "molecular_weight_g_mol", "solvent", "pH", "temperature_C",
    "method", "solid_form", "review_status", "review_notes",
)
MOLAR_FACTORS = {"mol/L": 1, "mmol/L": 1e-3, "umol/L": 1e-6, "nmol/L": 1e-9}
MASS_FACTORS = {"g/L": 1, "mg/L": 1e-3, "mg/mL": 1, "ug/mL": 1e-3, "ng/mL": 1e-6}
LOG_UNIT = "log10(mol/L)"
UNITS = set(MOLAR_FACTORS) | set(MASS_FACTORS) | {LOG_UNIT}
ENDPOINTS = {"intrinsic_equilibrium", "total_equilibrium", "kinetic", "unspecified"}
CONDITIONS = ("solvent", "pH", "temperature_C", "method", "solid_form")


def missing(value):
    return str(value).strip().lower() in {"", "unknown"}


def finite_number(value, name):
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if not math.isfinite(number):
        raise ValueError(f"{name} must be finite")
    return number


def to_log_molar(value, unit, molecular_weight=None):
    """Convert exact point values; mass units require the corresponding molar mass."""
    number = finite_number(value, "value")
    if unit == LOG_UNIT:
        return number
    if unit not in UNITS:
        raise ValueError(f"unsupported unit: {unit}")
    if number <= 0:
        raise ValueError("concentration must be positive")
    if unit in MOLAR_FACTORS:
        return math.log10(number) + math.log10(MOLAR_FACTORS[unit])
    mw = finite_number(molecular_weight, "molecular_weight_g_mol")
    if mw <= 0:
        raise ValueError("molecular_weight_g_mol must be positive")
    # Logs avoid underflow/overflow while preserving original-unit traceability.
    return math.log10(number) + math.log10(MASS_FACTORS[unit]) - math.log10(mw)


def read_table(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)) or set(headers) != set(fields):
            raise ValueError(f"{path.name}: headers must match {', '.join(fields)}")
        rows = []
        for row_number, row in enumerate(reader, start=2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{path.name}: row {row_number} has the wrong number of cells")
            rows.append({key: value.strip() for key, value in row.items()})
        return rows


def checksum(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit_project(root):
    root = Path(root).resolve()
    inputs = {
        "protocol": root / "config/study_protocol.json",
        "sources": root / "data/curation/sources.csv",
        "measurements": root / "data/curation/measurements.csv",
    }
    for name in ("data/literature/pilot_extraction.json", "data/raw/source_manifest.json",
                 "data/structures/pubchem_manifest.json", "data/structures/identity_review.json",
                 "data/structures/verified_structures.json", "data/curation/measurement_reviews.json",
                 "data/curation/pair_review.json", "data/curation/cp1_decision.json",
                 "data/curation/comparison_review.csv", "data/curation/case_study_holdout.csv",
                 "config/dataset_audit_policy.json", "data/raw/aqsoldb_manifest.json",
                 "data/curation/aqsoldb_candidate_ids.csv"):
        if (root / name).exists():
            inputs[name] = root / name
    # Hash the actual input bytes, then ensure they did not change during the audit.
    input_hashes = {path.relative_to(root).as_posix(): checksum(path) for path in inputs.values()}
    protocol = json.loads(inputs["protocol"].read_text(encoding="utf-8-sig"))
    if not isinstance(protocol, dict) or not all(
        protocol.get(key) for key in ("study_id", "version", "date", "status")
    ):
        raise ValueError("protocol must contain study_id, version, date and status")
    if protocol.get("target_representation") != LOG_UNIT:
        raise ValueError(f"protocol target_representation must be {LOG_UNIT}")
    if protocol.get("unknown_marker") != "unknown":
        raise ValueError("this intake version requires unknown_marker = unknown")
    primary_endpoints = protocol.get("primary_endpoints")
    if (not isinstance(primary_endpoints, list) or not primary_endpoints
            or not set(primary_endpoints) <= {"intrinsic_equilibrium", "total_equilibrium"}):
        raise ValueError("protocol primary_endpoints must list supported equilibrium endpoints")
    sources = read_table(inputs["sources"], SOURCE_FIELDS)
    measurements = read_table(inputs["measurements"], MEASUREMENT_FIELDS)
    issues = []

    def issue(level, table, record_id, message):
        issues.append({"level": level, "table": table, "record_id": record_id, "message": message})

    def required(row, fields, table, record_id):
        for field in fields:
            if missing(row[field]):
                issue("error", table, record_id, f"{field} is required")

    source_map = {}
    for index, row in enumerate(sources, start=2):
        record_id = row["source_id"] or f"row-{index}"
        required(row, ("source_id", "title", "url", "source_type", "access_status", "notes"),
                 "sources", record_id)
        if row["source_id"] in source_map:
            issue("error", "sources", record_id, "duplicate source_id")
        source_map[row["source_id"]] = row
        if row["source_type"] not in {"primary_study", "dataset_paper", "dataset"}:
            issue("error", "sources", record_id, "invalid source_type")
        if row["access_status"] not in {"full_text", "search_preview", "access_limited", "not_checked"}:
            issue("error", "sources", record_id, "invalid access_status")
        parsed_url = urlparse(row["url"])
        if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
            issue("error", "sources", record_id, "url must be an HTTP(S) source link")
        if row["checked_on"] == "unknown" and row["access_status"] == "not_checked":
            pass
        else:
            try:
                checked = date.fromisoformat(row["checked_on"])
                if checked.isoformat() != row["checked_on"]:
                    raise ValueError("date format")
            except ValueError:
                issue("error", "sources", record_id, "checked_on must be YYYY-MM-DD")
        if missing(row["license"]):
            issue("warning", "sources", record_id, "licence unverified; check before reuse or redistribution")
        snapshot, expected = row["snapshot_path"], row["sha256"]
        if bool(snapshot) != bool(expected):
            issue("error", "sources", record_id, "snapshot_path and sha256 must be supplied together")
        elif snapshot:
            local = (root / snapshot).resolve()
            if Path(snapshot).is_absolute() or not local.is_relative_to(root):
                issue("error", "sources", record_id, "snapshot_path must stay within the project")
            elif not local.is_file():
                issue("error", "sources", record_id, "snapshot file is missing")
            elif checksum(local).lower() != expected.lower():
                issue("error", "sources", record_id, "snapshot SHA-256 mismatch")

    source_errors = {item["record_id"] for item in issues if item["level"] == "error"}
    records = []
    seen_ids = set()
    for index, row in enumerate(measurements, start=2):
        record_id = row["measurement_id"] or f"row-{index}"
        start = len(issues)
        required(row, ("measurement_id", "compound_id", "compound_name", "source_id", "source_locator"),
                 "measurements", record_id)
        if row["measurement_id"] in seen_ids:
            issue("error", "measurements", record_id, "duplicate measurement_id")
        seen_ids.add(row["measurement_id"])
        source = source_map.get(row["source_id"])
        if source is None:
            issue("error", "measurements", record_id, "source_id is not in the source registry")
        if row["endpoint"] not in ENDPOINTS:
            issue("error", "measurements", record_id, "invalid endpoint")
        elif row["endpoint"] not in primary_endpoints:
            issue("warning", "measurements", record_id, "endpoint outside primary equilibrium comparisons")
        if row["review_status"] not in {"pending", "verified", "excluded"}:
            issue("error", "measurements", record_id, "invalid review_status")
        elif row["review_status"] == "pending":
            issue("warning", "measurements", record_id, "measurement review pending")
        if row["structure_status"] not in {"pending", "verified"}:
            issue("error", "measurements", record_id, "invalid structure_status")
        if row["structure_status"] == "verified" and missing(row["structure_smiles"]):
            issue("error", "measurements", record_id, "verified structure requires original SMILES")
        elif row["structure_status"] != "verified":
            issue("warning", "measurements", record_id, "structure review pending; SMILES not parsed by this checker")
        if row["review_status"] in {"verified", "excluded"} and missing(row["review_notes"]):
            issue("error", "measurements", record_id, "review_notes required for verified or excluded records")
        if row["review_status"] == "verified" and (source is None or source["access_status"] != "full_text"):
            issue("error", "measurements", record_id, "verified measurement requires an accessible full source")
        unknown_conditions = []
        for field in CONDITIONS:
            if not row[field]:
                issue("error", "measurements", record_id, f"{field} must be stated or explicitly unknown")
            if missing(row[field]):
                unknown_conditions.append(field)
        if unknown_conditions:
            issue("warning", "measurements", record_id, "unknown conditions: " + ", ".join(unknown_conditions))
        for field in ("pH", "temperature_C"):
            if not missing(row[field]):
                try:
                    number = finite_number(row[field], field)
                    if field == "temperature_C" and number <= -273.15:
                        raise ValueError("temperature_C must exceed absolute zero")
                except ValueError as exc:
                    issue("error", "measurements", record_id, str(exc))
        if not missing(row["molecular_weight_g_mol"]):
            try:
                if finite_number(row["molecular_weight_g_mol"], "molecular_weight_g_mol") <= 0:
                    raise ValueError("molecular_weight_g_mol must be positive")
            except ValueError as exc:
                issue("error", "measurements", record_id, str(exc))
        log_s = None
        try:
            if row["relation"] not in {"=", "<", "<=", ">", ">=", "~"}:
                raise ValueError("invalid relation")
            # Missing mass basis is an evidence limitation, not permission to guess
            # an anhydrous molar mass for a hydrate or unspecified batch.
            value = finite_number(row["value"], "value")
            if row["unit"] not in UNITS:
                raise ValueError(f"unsupported unit: {row['unit']}")
            if row["unit"] != LOG_UNIT and value <= 0:
                raise ValueError("concentration must be positive")
            if row["unit"] in MASS_FACTORS and missing(row["molecular_weight_g_mol"]):
                issue("warning", "measurements", record_id,
                      "mass concentration retained; molar conversion deferred until molecular mass/basis is verified")
            else:
                converted = to_log_molar(value, row["unit"], row["molecular_weight_g_mol"])
                if row["relation"] == "=":
                    log_s = converted
            if row["relation"] != "=":
                issue("warning", "measurements", record_id, "censored/approximate value; no exact point label produced")
        except ValueError as exc:
            issue("error", "measurements", record_id, str(exc))
        row_has_error = any(item["level"] == "error" for item in issues[start:])
        ready = (
            not row_has_error and row["source_id"] not in source_errors
            and row["review_status"] == "verified" and row["structure_status"] == "verified"
            and row["endpoint"] in primary_endpoints and log_s is not None
            and not unknown_conditions
        )
        records.append({"measurement_id": record_id, "compound_id": row["compound_id"],
                        "log_s_mol_l": log_s, "ready_for_pair_review": ready})

    # Duplicate IDs invalidate all rows bearing that ID, including the first.
    duplicate_ids = {key for key, count in Counter(row["measurement_id"] for row in measurements).items() if count > 1}
    for record in records:
        if record["measurement_id"] in duplicate_ids:
            record["ready_for_pair_review"] = False
    if not measurements:
        issue("warning", "measurements", "table", "No experimental measurements entered; this is an intake setup, not a dataset.")
    for path in inputs.values():
        if checksum(path) != input_hashes[path.relative_to(root).as_posix()]:
            raise ValueError("inputs changed during the audit; rerun on a stable snapshot")
    counts = {
        "registered_sources": len(sources),
        "sources_by_access": dict(sorted(Counter(row["access_status"] for row in sources).items())),
        "measurement_rows": len(measurements),
        "provisional_compound_ids": len({row["compound_id"] for row in measurements if not missing(row["compound_id"])}),
        "ready_for_pair_review": sum(record["ready_for_pair_review"] for record in records),
        "molar_point_conversions": sum(record["log_s_mol_l"] is not None for record in records),
        "errors": sum(item["level"] == "error" for item in issues),
        "warnings": sum(item["level"] == "warning" for item in issues),
    }
    return {"study_id": protocol["study_id"], "protocol_version": protocol["version"],
            "protocol_status": protocol["status"], "protocol_date": protocol["date"],
            "python_version": platform.python_version(), "input_sha256": input_hashes,
            "counts": counts, "records": records, "issues": issues}


def markdown_report(result):
    counts = result["counts"]
    lines = ["# Evidence intake audit", "",
             f"Study: {result['study_id']}; protocol v{result['protocol_version']} ({result['protocol_status']}).",
             f"Protocol date: {result['protocol_date']}. Python: {result['python_version']}.", "",
             f"Registered sources: **{counts['registered_sources']}**. Experimental measurement rows: **{counts['measurement_rows']}**.",
             f"Provisional compound IDs: {counts['provisional_compound_ids']}. Records ready for manual pair review: **{counts['ready_for_pair_review']}**.",
             f"Input errors: **{counts['errors']}**. Warnings: **{counts['warnings']}**.", "",
             "A passing input audit does not establish chemical comparability, model readiness, or checkpoint completion.", ""]
    if not counts["measurement_rows"]:
        lines += ["**No experimental evidence has been entered. No scientific result can be inferred from this audit.**", ""]
    lines += ["## Source access", ""]
    lines += [f"- {status}: {count}" for status, count in counts["sources_by_access"].items()]
    lines += ["", "## Issues", ""]
    lines += [f"- {item['level'].upper()} — {item['table']}/{item['record_id']}: {item['message']}" for item in result["issues"]] or ["None."]
    lines += ["", "## Input SHA-256", ""]
    lines += [f"- `{path}`: `{digest}`" for path, digest in result["input_sha256"].items()]
    lines += ["", "Row conversions and review flags are in the accompanying JSON report. Original evidence tables were not modified.", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["audit"])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--require-reviewed", action="store_true",
                        help="fail if no measurements are ready for manual pair review")
    args = parser.parse_args(argv)
    try:
        result = audit_project(args.root)
        if args.require_reviewed and result["counts"]["ready_for_pair_review"] == 0:
            result["issues"].append({"level": "error", "table": "measurements", "record_id": "table",
                                     "message": "--require-reviewed: no records ready for manual pair review"})
            result["counts"]["errors"] += 1
        output = args.root / "reports"
        output.mkdir(parents=True, exist_ok=True)
        (output / "evidence_audit.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
        (output / "evidence_audit.md").write_text(markdown_report(result), encoding="utf-8", newline="\n")
    except (OSError, ValueError, csv.Error) as exc:
        print(f"Audit could not run: {exc}")
        return 2
    print(json.dumps(result["counts"], indent=2))
    print(f"Reports: {output.resolve()}")
    return 1 if result["counts"]["errors"] else 0
