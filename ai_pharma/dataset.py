"""Audit the pinned AqSolDB export; select an intake pool, never authorise fitting."""

import argparse
import csv
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem, rdBase

from .evidence import checksum, finite_number, read_table
from .literature import project_path


CURATED_FIELDS = (
    "ID", "Name", "InChI", "InChIKey", "SMILES", "Solubility", "SD", "Occurrences", "Group",
    "MolWt", "MolLogP", "MolMR", "HeavyAtomCount", "NumHAcceptors", "NumHDonors",
    "NumHeteroatoms", "NumRotatableBonds", "NumValenceElectrons", "NumAromaticRings",
    "NumSaturatedRings", "NumAliphaticRings", "RingCount", "TPSA", "LabuteASA", "BalabanJ", "BertzCT",
)
SOURCE_FIELDS = ("ID", "Name", "InChI", "InChIKey", "SMILES", "Solubility", "Prediction")
ROW_FIELDS = (
    "ID", "selected_source", "source_table_row", "Group", "Occurrences", "SD", "original_logS",
    "source_solubility", "source_row_match", "source_memberships", "raw_membership_count",
    "source_family_count", "diagnostic_canonical_smiles", "source_inchikey", "parsed_inchikey",
    "fragment_count", "formal_charge", "elements", "case_holdout_match",
    "candidate_for_step_2_2", "primary_conditions_verified", "primary_exclusion", "all_flags",
)


def read_json(root, name):
    return json.loads((root / name).read_text(encoding="utf-8"))


def csv_bytes(rows, fields):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def verify_snapshot(root, manifest):
    if manifest.get("dataverse_file_equivalence_verified") is not False:
        raise ValueError("author snapshot must not be relabelled as a verified Dataverse export")
    tree = read_json(root, "data/raw/aqsoldb/author_tree.json")
    upstream = {entry["path"]: entry for entry in tree["tree"]}
    if tree["sha"] != manifest["source_commit"]:
        raise ValueError("author tree is not the pinned source revision")
    paths = set()
    for entry in manifest["files"]:
        if entry["path"] in paths:
            raise ValueError("duplicate snapshot path")
        paths.add(entry["path"])
        path = project_path(root, entry["path"])
        if checksum(path) != entry["sha256"] or path.stat().st_size != entry["bytes"]:
            raise ValueError(f"changed dataset source bytes: {entry['path']}")
        if "upstream_path" in entry:
            data = path.read_bytes()
            blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
            if blob != entry["upstream_git_blob_sha1"] or blob != upstream[entry["upstream_path"]]["sha"]:
                raise ValueError("source file does not match the pinned author Git tree")
    licence = (root / "data/raw/aqsoldb/data/LICENSE").read_text(encoding="utf-8")
    metadata = read_json(root, "data/raw/aqsoldb/datacite_metadata.json")["data"]["attributes"]
    rights = {item.get("rightsIdentifier") for item in metadata["rightsList"]}
    if not licence.startswith("CC0 1.0 Universal") or "cc0-1.0" not in rights:
        raise ValueError("CC0 dataset licence evidence missing or inconsistent")
    return len(paths)


def group_consistent(row):
    try:
        sd = finite_number(row["SD"], "SD")
        occurrences = finite_number(row["Occurrences"], "Occurrences")
    except ValueError:
        return False
    if sd < 0 or occurrences < 1 or not occurrences.is_integer():
        return False
    group = row["Group"]
    if group == "G1":
        return occurrences == 1 and sd == 0
    if group in {"G2", "G3"}:
        return occurrences == 2 and ((sd > 0.5) if group == "G2" else (sd <= 0.5))
    if group in {"G4", "G5"}:
        return occurrences >= 3 and ((sd > 0.5) if group == "G4" else (sd <= 0.5))
    return False


def source_indexes(source_tables):
    index, memberships = {}, defaultdict(list)
    for family, rows in source_tables.items():
        for line, row in enumerate(rows, start=2):
            if row["ID"] in index:
                raise ValueError("source ID is ambiguous; duplicate in prepared source tables")
            if row["ID"].split("-")[0] != family:
                raise ValueError("source ID prefix does not match its source table")
            index[row["ID"]] = (family, line, row)
            memberships[row["InChI"]].append(row["ID"])
    return index, memberships


def diagnose_row(row, index, memberships, reserved, policy):
    flags = set()
    try:
        finite_number(row["Solubility"], "Solubility")
    except ValueError:
        flags.add("nonfinite_label")
    if not group_consistent(row):
        flags.add("inconsistent_group_metadata")
    found = index.get(row["ID"])
    source_match, source_value, source_line = False, "", ""
    if found:
        family, source_line, source = found
        source_value = source["Solubility"]
        try:
            source_match = all(row[key] == source[key] for key in ("SMILES", "InChI", "InChIKey")) and abs(
                finite_number(row["Solubility"], "Solubility") - finite_number(source_value, "source Solubility")
            ) <= policy["source_value_roundtrip_tolerance"]
        except ValueError:
            pass
    if not source_match:
        flags.add("provenance_unresolved")
    group = row["Group"]
    if group in policy["exclude_model_assisted_groups"]:
        flags.add("model_assisted_selection")
    if group in policy["exclude_discordant_groups"]:
        flags.add("discordant_repeats")
    if group not in set(policy["preferred_groups"]) | set(policy["exclude_model_assisted_groups"]) | set(policy["exclude_discordant_groups"]):
        flags.add("inconsistent_group_metadata")
    mol = Chem.MolFromSmiles(row["SMILES"])
    parsed_key = canonical = ""
    fragments = charge = ""
    elements = set()
    if mol is None or mol.GetNumAtoms() == 0:
        flags.add("invalid_smiles")
    else:
        canonical = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
        parsed_key = Chem.MolToInchiKey(mol)
        if policy["require_structure_identifier_agreement"] and parsed_key != row["InChIKey"]:
            flags.add("identifier_disagreement")
        fragments = len(Chem.GetMolFrags(mol))
        charge = Chem.GetFormalCharge(mol)
        elements = {atom.GetSymbol() for atom in mol.GetAtoms()}
        if policy["require_single_component"] and fragments != 1:
            flags.add("multiple_components")
        if policy["require_neutral"] and charge != 0:
            flags.add("charged_molecule")
        if policy["require_carbon"] and "C" not in elements:
            flags.add("no_carbon")
        if elements - set(policy["allowed_elements"]):
            flags.add("outside_element_scope")
    cases = sorted({reserved[key.split("-")[0]] for key in (row["InChIKey"], parsed_key)
                    if key and key.split("-")[0] in reserved})
    if cases:
        flags.add("reserved_case_study")
    ordered = [name for name in policy["rule_order"] if name in flags]
    if flags - set(ordered):
        raise ValueError("unranked exclusion reason in audit policy")
    members = memberships.get(row["InChI"], [])
    return {"ID": row["ID"], "selected_source": row["ID"].split("-")[0],
            "source_table_row": source_line, "Group": group, "Occurrences": row["Occurrences"],
            "SD": row["SD"], "original_logS": row["Solubility"], "source_solubility": source_value,
            "source_row_match": source_match, "source_memberships": ";".join(members),
            "raw_membership_count": len(members), "source_family_count": len({name.split('-')[0] for name in members}),
            "diagnostic_canonical_smiles": canonical, "source_inchikey": row["InChIKey"],
            "parsed_inchikey": parsed_key, "fragment_count": fragments, "formal_charge": charge,
            "elements": ";".join(sorted(elements)), "case_holdout_match": ";".join(cases),
            "candidate_for_step_2_2": not flags, "primary_conditions_verified": False,
            "primary_exclusion": ordered[0] if ordered else "", "all_flags": ";".join(ordered)}


def audit_rows(curated, sources, reserved, policy):
    if policy["modelling_authorised"] is not False:
        raise ValueError("step 2.1 intake policy must not authorise model fitting")
    if len({row["ID"] for row in curated}) != len(curated):
        raise ValueError("duplicate curated IDs; do not silently choose one label")
    index, memberships = source_indexes(sources)
    with rdBase.BlockLogs():
        rows = [diagnose_row(row, index, memberships, reserved, policy) for row in curated]
    return rows


def summary(curated, sources, rows, policy):
    candidates = [row for row in rows if row["candidate_for_step_2_2"]]
    canonical = Counter(row["diagnostic_canonical_smiles"] for row in rows if row["diagnostic_canonical_smiles"])
    finite_values = []
    for row in curated:
        try:
            finite_values.append(finite_number(row["Solubility"], "Solubility"))
        except ValueError:
            pass
    actual_sizes = {key: len(value) for key, value in sources.items()}
    mismatches = {key: {"paper_filtered_rows": expected, "snapshot_prepared_rows": actual_sizes[key]}
                  for key, expected in policy["publication_filtered_source_sizes"].items()
                  if actual_sizes.get(key) != expected}
    return {"curated_rows": len(rows), "prepared_source_rows": sum(actual_sizes.values()),
            "prepared_source_sizes": actual_sizes, "publication_size_discrepancies": mismatches,
            "groups": dict(sorted(Counter(row["Group"] for row in rows).items())),
            "winning_source_counts": dict(sorted(Counter(row["selected_source"] for row in rows).items())),
            "provenance_matched_rows": sum(row["source_row_match"] for row in rows),
            "duplicate_declared_InChI_extra_rows": len(curated) - len({row["InChI"] for row in curated}),
            "duplicate_declared_InChIKey_extra_rows": len(curated) - len({row["InChIKey"] for row in curated}),
            "diagnostic_duplicate_graph_groups": sum(count > 1 for count in canonical.values()),
            "invalid_smiles_ids": [row["ID"] for row in rows if "invalid_smiles" in row["all_flags"].split(";")],
            "identifier_disagreement_ids": [row["ID"] for row in rows if "identifier_disagreement" in row["all_flags"].split(";")],
            "all_flag_counts_overlapping": dict(sorted(Counter(flag for row in rows for flag in row["all_flags"].split(";") if flag).items())),
            "primary_exclusion_counts_disjoint": dict(sorted(Counter(row["primary_exclusion"] for row in rows if row["primary_exclusion"]).items())),
            "label_range_log10_mol_L": [min(finite_values), max(finite_values)] if finite_values else [None, None],
            "provisional_candidate_rows": len(candidates),
            "candidate_groups": dict(sorted(Counter(row["Group"] for row in candidates).items())),
            "candidate_winning_sources": dict(sorted(Counter(row["selected_source"] for row in candidates).items())),
            "reserved_case_overlap_rows": sum(bool(row["case_holdout_match"]) for row in rows),
            "case_overlap": [{key: row[key] for key in ("ID", "Group", "original_logS", "case_holdout_match", "source_memberships")} for row in rows if row["case_holdout_match"]],
            "G1_rows_with_multiple_prepared_memberships": sum(row["Group"] == "G1" and row["raw_membership_count"] > 1 for row in rows),
            "strict_condition_verified_rows": 0, "model_ready_rows": 0, "modelling_authorised": False}


def report_markdown(result):
    s = result["summary"]
    lines = ["# AqSolDB audit: step 2.1", "", "**Decision: proceed to step 2.2 with a provisional intake pool. No model-ready dataset is approved at this stage.**", "",
             f"Source: authors' repository commit `{result['source_commit']}`; retrieved {result['retrieved_on']}. This is not a checksum-verified Dataverse file export.", "",
             f"Curated rows: **{s['curated_rows']:,}**. Prepared input rows across nine sources: **{s['prepared_source_rows']:,}**.",
             f"Selected-ID/value/structure provenance matches: **{s['provenance_matched_rows']:,}**.",
             f"Provisional intake for standardisation: **{s['provisional_candidate_rows']:,}**. Strict condition-verified / model-ready rows: **0 / 0**.", "",
             "The export has no record-level endpoint, solvent, pH, temperature, method or solid-form columns. The label is upstream curated log10(mol/L), not certified intrinsic equilibrium solubility.", "",
             "## Reliability groups", "", "| Group | Whole export | Provisional intake |", "| --- | ---: | ---: |"]
    for group, count in s["groups"].items():
        lines.append(f"| {group} | {count:,} | {s['candidate_groups'].get(group, 0):,} |")
    lines += ["", "G2/G3 labels were selected using prediction comparisons upstream; exclude them from this intake. G4 contains discordant repeats. G1 is not a guarantee of experimental quality, and Occurrences/SD are curation metadata, not independent replicate counts or per-experiment uncertainty.", "",
              "## Disjoint primary exclusions", "", "| Reason | Rows |", "| --- | ---: |"]
    lines += [f"| {reason} | {count:,} |" for reason, count in s["primary_exclusion_counts_disjoint"].items()]
    lines += ["", "Other row flags can overlap; complete diagnostics and provenance are in the row-audit CSV. No raw structures, values or descriptors were repaired/overwritten. Organic/neutral/single-component restrictions define this project's provisional scope, not chemical invalidity of every excluded molecule.", "",
              "## Specific checks", "", f"- Invalid SMILES: {', '.join(s['invalid_smiles_ids']) or 'none'}.",
              f"- Parsed-SMILES versus supplied InChIKey disagreements: {len(s['identifier_disagreement_ids'])}; require resolution before use.",
              f"- Diagnostic duplicate graph groups: {s['diagnostic_duplicate_graph_groups']}. This is not the later tautomer/salt/grouped-split audit.",
              f"- Reserved case overlaps: {s['reserved_case_overlap_rows']}; excluded before any development intake.",
              f"- Original logS range: {s['label_range_log10_mol_L'][0]} to {s['label_range_log10_mol_L'][1]}. Positive logS values are not rejected merely for being positive.", "",
              "Publication/snapshot prepared-row discrepancy: " + json.dumps(s["publication_size_discrepancies"], sort_keys=True) + ". The release difference is recorded; no missing row is invented.", "",
              "Data licence: upstream data/LICENSE and DOI metadata both identify CC0-1.0. Upstream code carries MIT; original notices are retained. Existing descriptors and the Prediction column are not adopted as modelling inputs.", "",
              "Next: standardisation/label handling (2.2), then duplicate and full case-study/source-overlap review (2.3). A CP2 decision is required before a modelling dataset is approved.", ""]
    return "\n".join(lines)


def artifacts(root):
    manifest = read_json(root, "data/raw/aqsoldb_manifest.json")
    policy = read_json(root, "config/dataset_audit_policy.json")
    if policy["source_commit"] != manifest["source_commit"]:
        raise ValueError("policy uses a different source snapshot")
    verified_files = verify_snapshot(root, manifest)
    base = root / "data/raw/aqsoldb"
    curated = read_table(base / "results/data_curated.csv", CURATED_FIELDS)
    sources = {family: read_table(base / f"data/dataset-{family}.csv", SOURCE_FIELDS) for family in "ABCDEFGHI"}
    holdouts = read_table(root / "data/curation/case_study_holdout.csv",
                          ("compound_id", "reference_cid", "reference_inchikey", "exclude_from_model_development", "reason"))
    protocol = read_json(root, "config/study_protocol.json")
    if ({row["compound_id"] for row in holdouts} != set(protocol["case_study_holdout_compounds"])
            or any(row["exclude_from_model_development"] != "true" for row in holdouts)):
        raise ValueError("case-study exclusion policy has changed or is incomplete")
    reserved = {row["reference_inchikey"].split("-")[0]: row["compound_id"] for row in holdouts}
    rows = audit_rows(curated, sources, reserved, policy)
    details = summary(curated, sources, rows, policy)
    result = {"dataset": "AqSolDB", "retrieved_on": manifest["retrieved_on"],
              "source_commit": manifest["source_commit"], "rdkit_version": rdBase.rdkitVersion,
              "source_artifacts_verified": verified_files, "raw_schema_columns": list(CURATED_FIELDS),
              "condition_columns_absent": list(policy["primary_condition_fields"]),
              "summary": details, "selection_status": policy["selection_status"],
              "input_sha256": {name: checksum(root / name) for name in (
                  "data/raw/aqsoldb_manifest.json", "config/dataset_audit_policy.json",
                  "data/curation/case_study_holdout.csv", "config/study_protocol.json")}}
    candidate_ids = [{"ID": row["ID"], "source": row["selected_source"], "Group": row["Group"],
                      "status": "provisional_intake_for_step_2.2"} for row in rows if row["candidate_for_step_2_2"]]
    return {"reports/aqsoldb_audit.json": (json.dumps(result, indent=2, allow_nan=False) + "\n").encode(),
            "reports/aqsoldb_audit.md": report_markdown(result).encode("utf-8"),
            "data/curation/aqsoldb_row_audit.csv": csv_bytes(rows, ROW_FIELDS),
            "data/curation/aqsoldb_candidate_ids.csv": csv_bytes(candidate_ids, ("ID", "source", "Group", "status"))}, result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "check"])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        outputs, result = artifacts(root)
        for name, payload in outputs.items():
            path = root / name
            if args.command == "check":
                if not path.exists() or path.read_bytes() != payload:
                    raise ValueError(f"dataset audit output is stale or changed: {name}")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(payload)
        print(json.dumps({key: result["summary"][key] for key in (
            "curated_rows", "prepared_source_rows", "provenance_matched_rows", "provisional_candidate_rows",
            "strict_condition_verified_rows", "model_ready_rows", "reserved_case_overlap_rows")}, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Dataset audit failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
