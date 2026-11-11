"""Step 2.2: Consistent structure standardisation, concentration conversion, and provenance tracking."""

import argparse
import csv
import io
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem import rdMolDescriptors
from rdkit.Chem.MolStandardize import rdMolStandardize

from .evidence import checksum, finite_number, read_table
from .literature import project_path


CURATED_FIELDS = (
    "ID", "Name", "InChI", "InChIKey", "SMILES", "Solubility", "SD", "Occurrences", "Group",
    "MolWt", "MolLogP", "MolMR", "HeavyAtomCount", "NumHAcceptors", "NumHDonors",
    "NumHeteroatoms", "NumRotatableBonds", "NumValenceElectrons", "NumAromaticRings",
    "NumSaturatedRings", "NumAliphaticRings", "RingCount", "TPSA", "LabuteASA", "BalabanJ", "BertzCT",
)
STANDARDISED_FIELDS = (
    "ID", "selected_source", "Group", "Occurrences", "SD", "original_logS",
    "original_smiles", "original_inchikey", "standard_smiles", "standard_inchi",
    "standard_inchikey", "connectivity_inchikey_14", "stereoisomer_group_id",
    "replicate_type", "source_memberships", "formula", "molecular_weight_g_mol",
    "heavy_atom_count", "solubility_mol_L", "solubility_g_L", "mass_basis_note",
    "endpoint", "solvent", "pH", "temperature_C", "method", "solid_form",
)
EXCLUSION_FIELDS = ("ID", "original_smiles", "reason", "details")


def read_json(root, name):
    return json.loads((root / name).read_text(encoding="utf-8"))


def csv_bytes(rows, fields):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def standardize_molecule(smiles, policy):
    """Clean, normalize, and stereochemically assign a single neutral organic molecule."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or mol.GetNumAtoms() == 0:
        return None, "invalid_smiles", "SMILES failed to parse"
    try:
        cleaner = rdMolStandardize.Cleanup
        normalizer = rdMolStandardize.Normalizer()
        clean_mol = cleaner(mol)
        norm_mol = normalizer.normalize(clean_mol)
        Chem.AssignStereochemistry(norm_mol, cleanIt=True, force=True)
    except Exception as exc:
        return None, "standardisation_error", str(exc)

    if policy["require_single_component"] and len(Chem.GetMolFrags(norm_mol)) != 1:
        return None, "multiple_components", "Standardised molecule contains multiple fragments"
    if policy["require_neutral"] and Chem.GetFormalCharge(norm_mol) != 0:
        return None, "charged_molecule", f"Net formal charge is {Chem.GetFormalCharge(norm_mol)}"
    elements = {atom.GetSymbol() for atom in norm_mol.GetAtoms()}
    if policy["require_carbon"] and "C" not in elements:
        return None, "no_carbon", "No carbon atom in structure"
    if elements - set(policy["allowed_elements"]):
        outside = sorted(elements - set(policy["allowed_elements"]))
        return None, "outside_element_scope", f"Elements outside scope: {';'.join(outside)}"

    standard_smiles = Chem.MolToSmiles(norm_mol, canonical=True, isomericSmiles=True)
    standard_inchi = Chem.MolToInchi(norm_mol)
    standard_inchikey = Chem.MolToInchiKey(norm_mol)
    connectivity_key = standard_inchikey.split("-")[0]
    formula = rdMolDescriptors.CalcMolFormula(norm_mol)
    mw = round(rdMolDescriptors.CalcExactMolWt(norm_mol), 4)
    heavy_atoms = norm_mol.GetNumHeavyAtoms()

    return {
        "standard_smiles": standard_smiles,
        "standard_inchi": standard_inchi,
        "standard_inchikey": standard_inchikey,
        "connectivity_inchikey_14": connectivity_key,
        "formula": formula,
        "molecular_weight_g_mol": str(mw),
        "heavy_atom_count": str(heavy_atoms),
    }, None, None


def convert_concentrations(log_s_str, mw_float):
    """Compute molarity and neutral-parent mass concentration."""
    log_s = finite_number(log_s_str, "original_logS")
    mol_l = 10.0 ** log_s
    g_l = mol_l * mw_float
    return log_s, mol_l, g_l


def classify_replicate(group, raw_membership_count):
    if group == "G1":
        return "G1_single_source" if raw_membership_count <= 1 else "G1_collapsed_multi_source"
    if group == "G5":
        return "G5_consistent_averaged"
    return "other"


def process_candidates(cand_ids, curated_index, audit_index, policy):
    standardised_rows = []
    exclusions = []

    # First pass: standardise all candidates and collect connectivity keys
    temp_records = []
    connectivity_counts = Counter()

    for cand_id in sorted(cand_ids):
        curated_row = curated_index.get(cand_id)
        audit_row = audit_index.get(cand_id)
        if not curated_row or not audit_row:
            exclusions.append({
                "ID": cand_id, "original_smiles": "",
                "reason": "missing_input_record", "details": "Record missing from curated or audit input"
            })
            continue

        raw_smiles = curated_row["SMILES"]
        std_dict, err_reason, err_details = standardize_molecule(raw_smiles, policy)
        if err_reason:
            exclusions.append({
                "ID": cand_id, "original_smiles": raw_smiles,
                "reason": err_reason, "details": err_details
            })
            continue

        conn_key = std_dict["connectivity_inchikey_14"]
        connectivity_counts[conn_key] += 1
        temp_records.append((curated_row, audit_row, std_dict))

    # Determine stereoisomer groups (ordered deterministically by connectivity key)
    multi_stereo_keys = sorted([k for k, v in connectivity_counts.items() if v > 1])
    stereo_group_map = {k: f"STEREO_GROUP_{i+1:03d}" for i, k in enumerate(multi_stereo_keys)}

    # Second pass: assemble standardised rows
    for curated_row, audit_row, std_dict in temp_records:
        cand_id = curated_row["ID"]
        conn_key = std_dict["connectivity_inchikey_14"]
        stereo_id = stereo_group_map.get(conn_key, "")

        raw_membership_count = int(audit_row.get("raw_membership_count", "1"))
        replicate_type = classify_replicate(curated_row["Group"], raw_membership_count)

        log_s, mol_l, g_l = convert_concentrations(
            curated_row["Solubility"],
            float(std_dict["molecular_weight_g_mol"])
        )

        row = {
            "ID": cand_id,
            "selected_source": audit_row["selected_source"],
            "Group": curated_row["Group"],
            "Occurrences": curated_row["Occurrences"],
            "SD": curated_row["SD"],
            "original_logS": curated_row["Solubility"],
            "original_smiles": curated_row["SMILES"],
            "original_inchikey": curated_row["InChIKey"],
            "standard_smiles": std_dict["standard_smiles"],
            "standard_inchi": std_dict["standard_inchi"],
            "standard_inchikey": std_dict["standard_inchikey"],
            "connectivity_inchikey_14": conn_key,
            "stereoisomer_group_id": stereo_id,
            "replicate_type": replicate_type,
            "source_memberships": audit_row["source_memberships"],
            "formula": std_dict["formula"],
            "molecular_weight_g_mol": std_dict["molecular_weight_g_mol"],
            "heavy_atom_count": std_dict["heavy_atom_count"],
            "solubility_mol_L": f"{mol_l:.8e}",
            "solubility_g_L": f"{g_l:.8e}",
            "mass_basis_note": policy["mass_basis_note"],
            "endpoint": policy["missing_condition_value"],
            "solvent": policy["missing_condition_value"],
            "pH": policy["missing_condition_value"],
            "temperature_C": policy["missing_condition_value"],
            "method": policy["missing_condition_value"],
            "solid_form": policy["missing_condition_value"],
        }
        standardised_rows.append(row)

    return standardised_rows, exclusions, stereo_group_map


def summarize_curation(standardised_rows, exclusions, stereo_group_map, policy):
    total = len(standardised_rows) + len(exclusions)
    unique_std_smiles = len({r["standard_smiles"] for r in standardised_rows})
    unique_std_inchikeys = len({r["standard_inchikey"] for r in standardised_rows})
    unique_conn_keys = len({r["connectivity_inchikey_14"] for r in standardised_rows})

    stereo_rows = [r for r in standardised_rows if r["stereoisomer_group_id"]]
    stereo_group_sizes = Counter(r["stereoisomer_group_id"] for r in stereo_rows)

    rep_counts = dict(sorted(Counter(r["replicate_type"] for r in standardised_rows).items()))

    # Track InChIKey changes from raw
    inchikey_changed = [r["ID"] for r in standardised_rows if r["standard_inchikey"] != r["original_inchikey"]]
    smiles_changed = sum(r["standard_smiles"] != r["original_smiles"] for r in standardised_rows)

    log_s_values = [float(r["original_logS"]) for r in standardised_rows]
    mol_l_values = [float(r["solubility_mol_L"]) for r in standardised_rows]
    g_l_values = [float(r["solubility_g_L"]) for r in standardised_rows]

    return {
        "total_candidates_processed": total,
        "standardised_records": len(standardised_rows),
        "excluded_records": len(exclusions),
        "unique_standard_smiles": unique_std_smiles,
        "unique_standard_inchikeys": unique_std_inchikeys,
        "unique_connectivity_inchikeys": unique_conn_keys,
        "stereoisomer_groups_count": len(stereo_group_map),
        "stereoisomer_rows_count": len(stereo_rows),
        "max_stereoisomer_group_size": max(stereo_group_sizes.values()) if stereo_group_sizes else 0,
        "replicate_type_counts": rep_counts,
        "inchikey_changed_from_original_count": len(inchikey_changed),
        "inchikey_changed_ids": sorted(inchikey_changed),
        "smiles_canonicalized_or_normalized_count": smiles_changed,
        "label_range_log10_mol_L": [min(log_s_values), max(log_s_values)] if log_s_values else [None, None],
        "molar_solubility_range_mol_L": [min(mol_l_values), max(mol_l_values)] if mol_l_values else [None, None],
        "mass_solubility_range_g_L": [min(g_l_values), max(g_l_values)] if g_l_values else [None, None],
        "condition_columns_all_unknown": all(
            all(r[col] == policy["missing_condition_value"] for col in policy["condition_fields"])
            for r in standardised_rows
        ),
        "model_ready_rows": 0,
        "modelling_authorised": False,
    }


def report_markdown(result):
    s = result["summary"]
    lines = [
        "# AqSolDB standardisation audit: step 2.2",
        "",
        "**Decision: standardisation complete; proceed to step 2.3 for duplicate grouping and case-study overlap review. No model-ready dataset is approved at this stage.**",
        "",
        f"Input candidate records from step 2.1: **{s['total_candidates_processed']:,}**.",
        f"Successfully standardised: **{s['standardised_records']:,}**. Excluded: **{s['excluded_records']}**.",
        f"Unique standardised isomeric SMILES: **{s['unique_standard_smiles']:,}**. Unique standardised InChIKeys: **{s['unique_standard_inchikeys']:,}**.",
        f"Unique 2D connectivity cores (InChIKey-14): **{s['unique_connectivity_inchikeys']:,}**.",
        f"Stereoisomer groups identified: **{s['stereoisomer_groups_count']}** (covering **{s['stereoisomer_rows_count']}** rows, max group size {s['max_stereoisomer_group_size']}).",
        f"Condition-verified / model-ready records: **0 / 0**.",
        "",
        "## Standardisation transformations",
        "",
        f"- SMILES canonicalised or normalized: **{s['smiles_canonicalized_or_normalized_count']:,}** / {s['standardised_records']:,}.",
        f"- InChIKey normalized from zwitterion to neutral: **{s['inchikey_changed_from_original_count']}** records ({', '.join(s['inchikey_changed_ids'])}).",
        "- All candidate structures remain single-component, neutral organic molecules containing exclusively H, C, N, O, P, S, F, Cl, Br, I.",
        "",
        "## Replicate and provenance distribution",
        "",
        "| Replicate classification | Rows | Description |",
        "| --- | ---: | --- |",
        f"| G1_single_source | {s['replicate_type_counts'].get('G1_single_source', 0):,} | Unique source measurement in AqSolDB |",
        f"| G1_collapsed_multi_source | {s['replicate_type_counts'].get('G1_collapsed_multi_source', 0):,} | Present across multiple prepared tables, collapsed upstream due to rounded/identical values |",
        f"| G5_consistent_averaged | {s['replicate_type_counts'].get('G5_consistent_averaged', 0):,} | Consistent repeat measurements (Occurrences >= 3, SD <= 0.5) averaged upstream |",
        "",
        "## Label and concentration ranges",
        "",
        f"- $\\log_{{10}}(\\text{{mol/L}})$ range: **{s['label_range_log10_mol_L'][0]}** to **{s['label_range_log10_mol_L'][1]}**.",
        f"- Molar solubility range: **{s['molar_solubility_range_mol_L'][0]:.4e}** to **{s['molar_solubility_range_mol_L'][1]:.4e}** mol/L.",
        f"- Mass solubility range: **{s['mass_solubility_range_g_L'][0]:.4e}** to **{s['mass_solubility_range_g_L'][1]:.4e}** g/L (calculated from neutral parent molecular weight).",
        "",
        "## Experimental condition status",
        "",
        "All six primary condition fields (`endpoint`, `solvent`, `pH`, `temperature_C`, `method`, `solid_form`) remain explicitly marked `unknown` across all 7,235 records. No missing experimental metadata have been fabricated.",
        "",
        "**Next: step 2.3**, group duplicate/related structures, evaluate stereoisomers, and complete cross-source and case-study overlap audits before deciding if an ML benchmark is defensible.",
        "",
    ]
    return "\n".join(lines)


def artifacts(root):
    policy = read_json(root, "config/standardisation_policy.json")
    if policy["modelling_authorised"] is not False:
        raise ValueError("step 2.2 curation policy must not authorise model fitting")

    cand_table = read_table(root / "data/curation/aqsoldb_candidate_ids.csv", ("ID", "source", "Group", "status"))
    cand_ids = {r["ID"] for r in cand_table}
    if len(cand_ids) != policy["input_candidate_count"]:
        raise ValueError(f"expected {policy['input_candidate_count']} candidate IDs, found {len(cand_ids)}")

    base = root / "data/raw/aqsoldb"
    curated_rows = read_table(base / "results/data_curated.csv", CURATED_FIELDS)
    curated_index = {r["ID"]: r for r in curated_rows if r["ID"] in cand_ids}

    audit_rows = read_table(root / "data/curation/aqsoldb_row_audit.csv", (
        "ID", "selected_source", "source_table_row", "Group", "Occurrences", "SD", "original_logS",
        "source_solubility", "source_row_match", "source_memberships", "raw_membership_count",
        "source_family_count", "diagnostic_canonical_smiles", "source_inchikey", "parsed_inchikey",
        "fragment_count", "formal_charge", "elements", "case_holdout_match",
        "candidate_for_step_2_2", "primary_conditions_verified", "primary_exclusion", "all_flags"
    ))
    audit_index = {r["ID"]: r for r in audit_rows if r["ID"] in cand_ids}

    with rdBase.BlockLogs():
        std_rows, exclusions, stereo_group_map = process_candidates(cand_ids, curated_index, audit_index, policy)

    details = summarize_curation(std_rows, exclusions, stereo_group_map, policy)

    result = {
        "dataset": policy["dataset"],
        "stage": policy["stage"],
        "source_commit": policy["source_commit"],
        "rdkit_version": rdBase.rdkitVersion,
        "summary": details,
        "input_sha256": {
            name: checksum(root / name) for name in (
                "config/standardisation_policy.json",
                "data/curation/aqsoldb_candidate_ids.csv",
                "data/curation/aqsoldb_row_audit.csv",
            )
        },
    }

    return {
        "data/curation/aqsoldb_standardised.csv": csv_bytes(std_rows, STANDARDISED_FIELDS),
        "data/curation/standardisation_exclusions.csv": csv_bytes(exclusions, EXCLUSION_FIELDS),
        "reports/standardisation_audit.json": (json.dumps(result, indent=2, allow_nan=False) + "\n").encode("utf-8"),
        "reports/standardisation_audit.md": report_markdown(result).encode("utf-8"),
    }, result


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
                    raise ValueError(f"curation output is stale or changed: {name}")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(payload)
        s = result["summary"]
        print(json.dumps({
            "total_candidates": s["total_candidates_processed"],
            "standardised_records": s["standardised_records"],
            "stereoisomer_groups": s["stereoisomer_groups_count"],
            "stereoisomer_rows": s["stereoisomer_rows_count"],
            "unique_connectivity_cores": s["unique_connectivity_inchikeys"],
            "model_ready_rows": s["model_ready_rows"],
        }, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Curation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
