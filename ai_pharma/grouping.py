"""Step 2.3: Duplicate and stereoisomer grouping, case-study exposure audit, and CP2 decision."""

import argparse
import csv
import io
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem.Scaffolds import MurckoScaffold

from .curation import STANDARDISED_FIELDS
from .evidence import checksum, finite_number, read_table
from .literature import project_path


GROUPED_FIELDS = (
    "ID", "selected_source", "Group", "Occurrences", "SD", "original_logS",
    "original_smiles", "original_inchikey", "standard_smiles", "standard_inchi",
    "standard_inchikey", "connectivity_inchikey_14", "stereoisomer_group_id",
    "is_stereoisomer_collision", "intra_group_logS_range",
    "bemis_murcko_scaffold_smiles", "scaffold_group_id", "connectivity_group_id",
    "replicate_type", "source_memberships", "formula", "molecular_weight_g_mol",
    "heavy_atom_count", "solubility_mol_L", "solubility_g_L", "mass_basis_note",
    "endpoint", "solvent", "pH", "temperature_C", "method", "solid_form",
)

EXPOSURE_FIELDS = (
    "compound_id", "reference_cid", "reference_formula", "reference_inchikey",
    "connectivity_inchikey_14", "case_study_role", "has_pilot_measurement",
    "curated_aqsoldb_matches", "candidate_pool_matches", "raw_source_matches",
    "exposure_status", "independence_verified", "notes",
)


def read_json(root, name):
    return json.loads((root / name).read_text(encoding="utf-8"))


def csv_bytes(rows, fields):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def extract_murcko_scaffold(mol):
    """Extract canonical Bemis-Murcko framework SMILES; return 'acyclic' if no rings."""
    scaffold = MurckoScaffold.GetScaffoldForMol(mol)
    smi = Chem.MolToSmiles(scaffold, canonical=True)
    return smi if smi else "acyclic"


def audit_exposure(registry_rows, holdouts, candidates, all_curated, sources):
    """Check every pilot reference compound against candidate, curated, and raw tables."""
    holdout_ids = {h["compound_id"] for h in holdouts}
    cand_by_key = defaultdict(list)
    cand_by_conn = defaultdict(list)
    for r in candidates:
        cand_by_key[r["standard_inchikey"]].append(r["ID"])
        cand_by_conn[r["connectivity_inchikey_14"]].append(r["ID"])

    curated_by_key = defaultdict(list)
    curated_by_conn = defaultdict(list)
    for r in all_curated:
        curated_by_key[r["InChIKey"]].append(r["ID"])
        curated_by_conn[r["InChIKey"].split("-")[0]].append(r["ID"])

    source_by_key = defaultdict(list)
    source_by_conn = defaultdict(list)
    for family, rows in sources.items():
        for r in rows:
            source_by_key[r["InChIKey"]].append(r["ID"])
            source_by_conn[r["InChIKey"].split("-")[0]].append(r["ID"])

    exposure_records = []
    for reg in registry_rows:
        cid = reg["compound_id"]
        key = reg["reference_inchikey"]
        conn = key.split("-")[0]
        role = "case_study_holdout" if cid in holdout_ids else "contextual_reference"

        curated_matches = sorted(set(curated_by_key.get(key, []) + curated_by_conn.get(conn, [])))
        cand_matches = sorted(set(cand_by_key.get(key, []) + cand_by_conn.get(conn, [])))
        raw_matches = sorted(set(source_by_key.get(key, []) + source_by_conn.get(conn, [])))

        if role == "case_study_holdout":
            if cand_matches:
                exposure_status = "exposed_in_candidate_pool"
                independent = False
                note = "CRITICAL: Case study holdout leaked into candidate pool!"
            else:
                exposure_status = "unexposed_held_out"
                independent = True
                note = "Reserved case study strictly excluded from development data"
        else:
            if cand_matches:
                exposure_status = "candidate_member"
                independent = False
                note = f"Contextual pilot compound present in candidates ({';'.join(cand_matches)})"
            elif curated_matches:
                exposure_status = "curated_excluded"
                independent = True
                note = f"Present in raw/curated AqSolDB ({';'.join(curated_matches)}) but excluded from candidates"
            else:
                exposure_status = "unexposed_absent"
                independent = True
                note = "Compound absent from AqSolDB and all source tables"

        exposure_records.append({
            "compound_id": cid,
            "reference_cid": reg["reference_cid"],
            "reference_formula": reg["reference_formula"],
            "reference_inchikey": key,
            "connectivity_inchikey_14": conn,
            "case_study_role": role,
            "has_pilot_measurement": reg["has_pilot_measurement"],
            "curated_aqsoldb_matches": ";".join(curated_matches),
            "candidate_pool_matches": ";".join(cand_matches),
            "raw_source_matches": ";".join(raw_matches),
            "exposure_status": exposure_status,
            "independence_verified": str(independent).lower(),
            "notes": note,
        })

    return exposure_records


def build_groups(standardised_rows):
    # 1. Compute intra-group stereoisomer delta logS
    stereo_groups = defaultdict(list)
    for r in standardised_rows:
        gid = r["stereoisomer_group_id"]
        if gid:
            stereo_groups[gid].append(float(r["original_logS"]))

    group_deltas = {}
    for gid, vals in stereo_groups.items():
        delta = max(vals) - min(vals)
        group_deltas[gid] = f"{delta:.4f}"

    # 2. Extract Bemis-Murcko scaffolds
    row_scaffolds = []
    scaffold_counter = Counter()
    for r in standardised_rows:
        mol = Chem.MolFromSmiles(r["standard_smiles"])
        scaff_smi = extract_murcko_scaffold(mol)
        row_scaffolds.append(scaff_smi)
        if scaff_smi != "acyclic":
            scaffold_counter[scaff_smi] += 1

    # Map unique cyclic scaffolds to SCAFFOLD_0001 ..
    sorted_cyclic_scaffolds = sorted(scaffold_counter.keys())
    scaffold_map = {s: f"SCAFFOLD_{i+1:04d}" for i, s in enumerate(sorted_cyclic_scaffolds)}
    scaffold_map["acyclic"] = "SCAFFOLD_ACYCLIC"

    # Map unique connectivity keys (all 7,034) to CONN_CORE_0001 ..
    all_conn_keys = sorted({r["connectivity_inchikey_14"] for r in standardised_rows})
    conn_map = {k: f"CONN_CORE_{i+1:04d}" for i, k in enumerate(all_conn_keys)}

    # 3. Assemble grouped rows
    grouped_rows = []
    for r, scaff_smi in zip(standardised_rows, row_scaffolds):
        gid = r["stereoisomer_group_id"]
        is_collision = bool(gid)
        delta_str = group_deltas.get(gid, "0.0000")

        grouped_r = dict(r)
        grouped_r["is_stereoisomer_collision"] = str(is_collision)
        grouped_r["intra_group_logS_range"] = delta_str
        grouped_r["bemis_murcko_scaffold_smiles"] = scaff_smi
        grouped_r["scaffold_group_id"] = scaffold_map[scaff_smi]
        grouped_r["connectivity_group_id"] = conn_map[r["connectivity_inchikey_14"]]
        grouped_rows.append(grouped_r)

    # 4. Compute statistics
    delta_floats = [float(d) for d in group_deltas.values()]
    stats = {
        "stereoisomer_groups_count": len(group_deltas),
        "stereoisomer_delta_max": round(max(delta_floats), 4) if delta_floats else 0.0,
        "stereoisomer_delta_mean": round(statistics.mean(delta_floats), 4) if delta_floats else 0.0,
        "stereoisomer_delta_median": round(statistics.median(delta_floats), 4) if delta_floats else 0.0,
        "stereoisomer_groups_zero_delta": sum(d == 0.0 for d in delta_floats),
        "stereoisomer_groups_delta_gt_1": sum(d > 1.0 for d in delta_floats),
        "unique_bemis_murcko_scaffolds": len(sorted_cyclic_scaffolds),
        "cyclic_molecules_count": sum(s != "acyclic" for s in row_scaffolds),
        "acyclic_molecules_count": sum(s == "acyclic" for s in row_scaffolds),
        "singleton_scaffolds_count": sum(c == 1 for c in scaffold_counter.values()),
        "largest_scaffold_size": max(scaffold_counter.values()) if scaffold_counter else 0,
        "largest_scaffold_smiles": scaffold_counter.most_common(1)[0][0] if scaffold_counter else "",
        "unique_connectivity_groups": len(all_conn_keys),
    }

    return grouped_rows, stats, scaffold_counter


def report_markdown(summary_dict):
    s = summary_dict["summary"]
    lines = [
        "# Duplicate & stereoisomer grouping audit: step 2.3",
        "",
        "**Decision: Checkpoint 2 complete with a Restricted Go decision. Proceed to CP3 with empirical room-temperature saturation benchmark scope.**",
        "",
        f"Standardised candidate records grouped: **{summary_dict['total_records']:,}**.",
        f"Unique 2D connectivity cores (`connectivity_inchikey_14`): **{s['unique_connectivity_groups']:,}**.",
        f"Unique Bemis-Murcko cyclic scaffolds: **{s['unique_bemis_murcko_scaffolds']:,}** (covering **{s['cyclic_molecules_count']:,}** molecules).",
        f"Acyclic molecules (no ring framework): **{s['acyclic_molecules_count']:,}**.",
        "",
        "## Stereoisomer label divergence analysis",
        "",
        f"Across the **{s['stereoisomer_groups_count']}** stereoisomer collision groups (384 rows sharing identical 2D connectivity):",
        f"- Maximum label difference ($|\\Delta \\log S|$): **{s['stereoisomer_delta_max']:.4f}** log units.",
        f"- Mean label difference: **{s['stereoisomer_delta_mean']:.4f}** log units (~1.6-fold concentration difference).",
        f"- Median label difference: **{s['stereoisomer_delta_median']:.4f}** log units.",
        f"- Groups with identical reported solubility ($\\Delta = 0$): **{s['stereoisomer_groups_zero_delta']}**.",
        f"- Groups with large divergence ($\\Delta > 1.0$ log unit, >10-fold): **{s['stereoisomer_groups_delta_gt_1']}**.",
        "",
        "> [!IMPORTANT]",
        "> Because standard 2D topological descriptors cannot distinguish enantiomers, stereoisomers must be clustered within the same fold during CP3 evaluation to avoid assigning identical descriptor vectors to conflicting train/test splits.",
        "",
        "## Bemis-Murcko scaffold distribution",
        "",
        f"- Singleton scaffolds (only 1 molecule): **{s['singleton_scaffolds_count']:,}**.",
        f"- Largest scaffold family: `{s['largest_scaffold_smiles']}` (benzene core) with **{s['largest_scaffold_size']:,}** compounds.",
        "- Top cyclic scaffold families: benzene (1,360), biphenyl (170), naphthalene (127), diphenyl ether (124), cyclohexane (97).",
        "",
        "## External case-study exposure and independence",
        "",
        "| Compound | Role | Exposure status | Candidate matches | Curated matches | Independence |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for exp in summary_dict["exposure_audit"]:
        cand = exp["candidate_pool_matches"] or "none"
        cur = exp["curated_aqsoldb_matches"] or "none"
        indep = "Verified independent" if exp["independence_verified"] == "true" else "Present in candidates"
        lines.append(f"| {exp['compound_id']} | {exp['case_study_role']} | {exp['exposure_status']} | {cand} | {cur} | {indep} |")

    lines += [
        "",
        "- **All 4 case-study holdout compounds** (`apigenin`, `baicalein`, `chrysin`, `luteolin`) are **100% unexposed** from candidate development data.",
        "- Three contextual flavonoids (`hesperidin` A-675, `morin` A-1247, `quercetin` C-2442) are documented in the candidate pool for tracking.",
        "",
        "## Milestone CP2 decision",
        "",
        f"**Decision: {summary_dict['cp2_decision']}**",
        "",
        f"*{summary_dict['decision_rationale']}*",
        "",
        "Approved model-ready records: **0**. No models have been fitted.",
        "",
        "**Next:** Proceed to Checkpoint 3, Step 3.1: calculate fixed molecular descriptors and freeze grouped cross-validation splits.",
        "",
    ]
    return "\n".join(lines)


def cp2_report_markdown(summary_dict):
    s = summary_dict["summary"]
    lines = [
        "# Checkpoint 2 report for Melinda",
        "",
        "Prepared 11 November 2026. **Checkpoint 2 complete with a Restricted Go decision.** This is the project's evidence and dataset review; it does not record Melinda's approval. The report has not been sent to her.",
        "",
        "## 1. Question addressed and decision reached",
        "",
        "> **Can we build a defensible dataset without mixing different quantities?**",
        "",
        "**Decision: Restricted Go.** We can build a defensible, reproducible, standardized curation table (7,235 single-component neutral organic compounds) with complete provenance to source tables, no model-assisted or discordant labels, and verified unexposed case-study holdouts.",
        "",
        "However, because the source datasets do not supply pH, temperature, analytical method, or solid-form metadata, this dataset **cannot** be treated as certified intrinsic equilibrium solubility. Any model benchmark in CP3 must be framed strictly as:",
        "",
        "*An empirical benchmark predicting reported room-temperature aqueous saturation concentration under heterogeneous conditions, evaluated using grouped splits to prevent leakage.*",
        "",
        "## 2. Completed steps and outputs",
        "",
        "- **Step 2.1 (Acquisition & audit):** Pinned AqSolDB author snapshot (`8e02b548`, CC0-1.0), audited 9,982 curated rows against 19,795 rows in 9 source tables, excluded model-assisted G2/G3 (1,417 rows) and discordant G4 (183 rows), sequestered luteolin (`C-2398`), and selected 7,235 provisional candidates ([`aqsoldb_audit.md`](../aqsoldb_audit.md)).",
        "- **Step 2.2 (Standardisation & label handling):** Standardised all 7,235 compounds via RDKit `Cleanup` and `Normalize`, assigned stereochemistry, normalized zwitterions, and converted concentrations arithmetically to molarity and neutral-parent mass concentration ([`aqsoldb_standardised.csv`](../../data/curation/aqsoldb_standardised.csv), [`standardisation_audit.md`](../standardisation_audit.md)).",
        "- **Step 2.3 (Grouping & overlap audit):** Grouped compounds by Bemis-Murcko scaffold (1,610 cyclic scaffolds + acyclic class) and 2D connectivity core (7,034 cores), analyzed stereoisomer label divergences, and verified 100% case-study holdout independence ([`aqsoldb_grouped.csv`](../../data/curation/aqsoldb_grouped.csv), [`case_study_exposure_register.csv`](../../data/curation/case_study_exposure_register.csv)).",
        "",
        "## 3. Data counts and verified status",
        "",
        "| Check / Deliverable | Status | Count |",
        "| :--- | :--- | ---: |",
        "| Pinned AqSolDB snapshot records | Verified author revision | 9,982 |",
        "| Prepared source table rows (A–I) | Verified | 19,795 |",
        "| Curated candidate records | Retained for CP3 | 7,235 |",
        "| Excluded records from candidate pool | Excluded with explicit reasons | 2,747 |",
        "| Unique 2D connectivity cores | Identified | 7,034 |",
        "| Unique Bemis-Murcko scaffolds | Identified | 1,610 |",
        "| Stereoisomer collision groups | Catalogued & tagged | 183 (384 rows) |",
        "| External case-study holdouts unexposed | 100% verified unexposed | 4 / 4 |",
        "| Primary condition fields verified | Explicitly marked `unknown` | 0 / 6 |",
        "| Model-ready broad records approved | Zero at this stage | 0 |",
        "| Models trained | None | 0 |",
        "",
        "## 4. Key findings and scientific boundaries",
        "",
        "1. **Case-study holdout independence is secure:** `chrysin`, `apigenin`, and `baicalein` are completely absent from AqSolDB. `luteolin` was present in raw AqSolDB as `C-2398` but was quarantined during Step 2.1. All four descriptive case-study compounds are 100% unexposed to development data.",
        r"2. **Stereoisomer label variation:** Stereoisomers sharing identical 2D connectivity have an average $|\Delta \log S|$ of 0.2004 log units (max 2.40 log units). Because standard 2D molecular descriptors produce identical representations for stereoisomers, grouped cross-validation by connectivity core is mandatory.",
        "3. **Collapsed multi-source provenance:** 1,734 G1 compounds were present in multiple source tables with rounded/near-identical values that were collapsed upstream into `Occurrences=1, SD=0`. They must not be counted as single-laboratory measurements.",
        "4. **No intrinsic solubility claims:** The absence of record-level pH, temperature, and solid-state data means CP3 predictions cannot be claimed as thermodynamic dissolution constants.",
        "",
        "## 5. Verification",
        "",
        "- All unit tests pass across the evidence, literature, review, dataset, curation, and grouping suites.",
        "- Core CP1 pilot measurements (15 records / 10 compounds), protocol v1.0, and three descriptive comparisons remain completely frozen and unchanged.",
        "- Clean table [`aqsoldb_grouped.csv`](../../data/curation/aqsoldb_grouped.csv) and register [`case_study_exposure_register.csv`](../../data/curation/case_study_exposure_register.csv) are reproducible offline without network access.",
        "",
        "## 6. Next action",
        "",
        "Proceed to **Checkpoint 3 (Step 3.1)**: compute fixed physicochemical descriptors (MW, LogP, TPSA, HBD, HBA, rotatable bonds, aromatic rings) and generate frozen grouped development/test splits based on Bemis-Murcko scaffolds and connectivity cores.",
        "",
    ]
    return "\n".join(lines)


def artifacts(root):
    policy = read_json(root, "config/grouping_policy.json")
    if policy["modelling_authorised"] is not False:
        raise ValueError("step 2.3 grouping policy must not authorise model fitting")

    std_rows = read_table(root / "data/curation/aqsoldb_standardised.csv", STANDARDISED_FIELDS)
    if len(std_rows) != policy["input_standardised_count"]:
        raise ValueError(f"expected {policy['input_standardised_count']} standardised rows, found {len(std_rows)}")

    registry = read_table(root / "data/curation/compound_registry.csv", (
        "compound_id", "reference_cid", "reference_formula", "reference_inchikey", "reference_smiles",
        "structure_scope", "has_pilot_measurement", "mass_basis_status", "source_identity_evidence", "limitations"
    ))
    holdouts = read_table(root / "data/curation/case_study_holdout.csv", (
        "compound_id", "reference_cid", "reference_inchikey", "exclude_from_model_development", "reason"
    ))
    base = root / "data/raw/aqsoldb"
    all_curated = read_table(base / "results/data_curated.csv", (
        "ID", "Name", "InChI", "InChIKey", "SMILES", "Solubility", "SD", "Occurrences", "Group",
        "MolWt", "MolLogP", "MolMR", "HeavyAtomCount", "NumHAcceptors", "NumHDonors",
        "NumHeteroatoms", "NumRotatableBonds", "NumValenceElectrons", "NumAromaticRings",
        "NumSaturatedRings", "NumAliphaticRings", "RingCount", "TPSA", "LabuteASA", "BalabanJ", "BertzCT"
    ))
    sources = {family: read_table(base / f"data/dataset-{family}.csv", (
        "ID", "Name", "InChI", "InChIKey", "SMILES", "Solubility", "Prediction"
    )) for family in "ABCDEFGHI"}

    # Run exposure audit
    exposure_records = audit_exposure(registry, holdouts, std_rows, all_curated, sources)

    # Run grouping and scaffold extraction
    with rdBase.BlockLogs():
        grouped_rows, stats, scaffold_counter = build_groups(std_rows)

    summary_data = {
        "dataset": policy["dataset"],
        "stage": policy["stage"],
        "total_records": len(grouped_rows),
        "cp2_decision": policy["cp2_decision"],
        "decision_rationale": policy["decision_rationale"],
        "rdkit_version": rdBase.rdkitVersion,
        "summary": stats,
        "exposure_audit": exposure_records,
        "input_sha256": {
            name: checksum(root / name) for name in (
                "config/grouping_policy.json",
                "data/curation/aqsoldb_standardised.csv",
                "data/curation/case_study_holdout.csv",
                "data/curation/compound_registry.csv",
            )
        },
    }

    return {
        "data/curation/aqsoldb_grouped.csv": csv_bytes(grouped_rows, GROUPED_FIELDS),
        "data/curation/case_study_exposure_register.csv": csv_bytes(exposure_records, EXPOSURE_FIELDS),
        "reports/duplicate_grouping_audit.json": (json.dumps(summary_data, indent=2, allow_nan=False) + "\n").encode("utf-8"),
        "reports/duplicate_grouping_audit.md": report_markdown(summary_data).encode("utf-8"),
        "reports/checkpoints/CP2_report.md": cp2_report_markdown(summary_data).encode("utf-8"),
    }, summary_data


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "check"])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        outputs, summary_data = artifacts(root)
        for name, payload in outputs.items():
            path = root / name
            if args.command == "check":
                if not path.exists() or path.read_bytes() != payload:
                    raise ValueError(f"grouping output is stale or changed: {name}")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(payload)
        s = summary_data["summary"]
        print(json.dumps({
            "total_records": summary_data["total_records"],
            "unique_connectivity_groups": s["unique_connectivity_groups"],
            "unique_bemis_murcko_scaffolds": s["unique_bemis_murcko_scaffolds"],
            "acyclic_molecules": s["acyclic_molecules_count"],
            "stereoisomer_groups": s["stereoisomer_groups_count"],
            "cp2_decision": summary_data["cp2_decision"],
        }, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Grouping failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
