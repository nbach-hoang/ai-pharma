"""Check named molecular references and restricted CP1 comparisons; never certify batches."""

import argparse
import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem import rdMolDescriptors, rdDepictor
from rdkit.Chem.Draw import rdMolDraw2D

from .evidence import checksum, to_log_molar
from .literature import project_path, reviewed_pilot_rows, rows_csv_bytes


def read_json(root, name):
    return json.loads((root / name).read_text(encoding="utf-8"))


def json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def csv_bytes(rows, fields):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def canonical(molecule):
    return Chem.MolToSmiles(molecule, canonical=True, isomericSmiles=True)


def single_edit_matches(left, right, operation):
    """Prove an exact graph edit, rather than inferring it from descriptor counts."""
    target = canonical(right)
    matches = []
    for atom in left.GetAtoms():
        if operation == "hydroxylation":
            eligible = atom.GetAtomicNum() == 6 and atom.GetIsAromatic() and atom.GetTotalNumHs() == 1
            atomic_number = 8
        elif operation == "O-methylation":
            eligible = (atom.GetAtomicNum() == 8 and atom.GetDegree() == 1 and atom.GetTotalNumHs() == 1
                        and atom.GetNeighbors()[0].GetIsAromatic())
            atomic_number = 6
        else:
            raise ValueError(f"unsupported single-edit operation: {operation}")
        if not eligible:
            continue
        edited = Chem.RWMol(left)
        new_index = edited.AddAtom(Chem.Atom(atomic_number))
        edited.AddBond(atom.GetIdx(), new_index, Chem.BondType.SINGLE)
        product = edited.GetMol()
        Chem.SanitizeMol(product)
        if canonical(product) == target:
            matches.append({"attachment_atom": atom.GetIdx(), "new_atom": new_index,
                            "product_smiles": canonical(product)})
    return matches


def verify_references(root):
    manifest = read_json(root, "data/structures/pubchem_manifest.json")
    annotations = read_json(root, "data/structures/identity_review.json")
    files = {row["compound_id"]: row for row in manifest["files"]}
    if len(files) != len(manifest["files"]):
        raise ValueError("duplicate PubChem compound_id")
    ids = [row["compound_id"] for row in annotations["compounds"]]
    if len(ids) != len(set(ids)) or set(ids) != set(files):
        raise ValueError("identity review must cover each reference exactly once")
    hydroxyl = Chem.MolFromSmarts("[OX2H1]-[c]")
    methoxy = Chem.MolFromSmarts("[c]-[OX2]-[CH3]")
    compounds = []
    for review in annotations["compounds"]:
        item = files[review["compound_id"]]
        path = project_path(root, item["path"])
        if checksum(path) != item["sha256"]:
            raise ValueError(f"PubChem snapshot changed: {review['compound_id']}")
        records = json.loads(path.read_text(encoding="utf-8"))["PropertyTable"]["Properties"]
        if len(records) != 1:
            raise ValueError("ambiguous PubChem reference")
        record = records[0]
        mol = Chem.MolFromSmiles(record["SMILES"])
        if mol is None:
            raise ValueError("invalid reference SMILES")
        formula = rdMolDescriptors.CalcMolFormula(mol)
        key = Chem.MolToInchiKey(mol)
        oh = len(mol.GetSubstructMatches(hydroxyl))
        om = len(mol.GetSubstructMatches(methoxy))
        if record["CID"] != review["expected_cid"] or record["CID"] != item["CID"]:
            raise ValueError("PubChem identity disagrees with reviewed CID")
        if formula != record["MolecularFormula"] or formula != review["expected_formula"]:
            raise ValueError("reference formula mismatch")
        if key != record["InChIKey"]:
            raise ValueError("reference stereochemistry/InChIKey mismatch")
        if (oh, om) != (review["expected_phenolic_oh"], review["expected_aromatic_methoxy"]):
            raise ValueError("reference substituent count disagrees with identity review")
        if len(Chem.GetMolFrags(mol)) != 1 or Chem.GetFormalCharge(mol) != 0:
            raise ValueError("CP1 references must be single neutral molecular graphs")
        compounds.append({**review, "reference_cid": record["CID"],
                          "reference_url": f"https://pubchem.ncbi.nlm.nih.gov/compound/{record['CID']}",
                          "reference_smiles": canonical(mol), "reference_formula": formula,
                          "reference_inchikey": key, "reference_title": record["Title"],
                          "graph_verification": "SMILES_sanitized_formula_InChIKey_and_substituents_checked"})
    return {"review_date": annotations["date"], "rdkit_version": rdBase.rdkitVersion,
            "scope": annotations["review_scope"], "compounds": compounds}


def assess_pairs(structures, rows, pair_review):
    refs = {row["compound_id"]: row for row in structures["compounds"]}
    measurements = {row["measurement_id"]: row for row in rows}
    ids = [pair["pair_id"] for pair in pair_review["pairs"]]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate pair_id")
    output = []
    for pair in pair_review["pairs"]:
        left = Chem.MolFromSmiles(refs[pair["left"]]["reference_smiles"])
        right = Chem.MolFromSmiles(refs[pair["right"]]["reference_smiles"])
        edits = single_edit_matches(left, right, pair["operation"])
        if not edits:
            raise ValueError(f"pair is not the declared single graph change: {pair['pair_id']}")
        a = measurements.get(pair["left_measurement"])
        b = measurements.get(pair["right_measurement"])
        if ((pair["left_measurement"] is not None and a is None)
                or (pair["right_measurement"] is not None and b is None)):
            raise ValueError("pair measurement identifier is not present in the pilot")
        if (a and a["compound_id"] != pair["left"]) or (b and b["compound_id"] != pair["right"]):
            raise ValueError("pair links the wrong measurement to a compound")
        status = pair["status"]
        ratio = delta = None
        shared_protocol = False
        if status == "restricted_descriptive":
            if not a or not b or a["source_id"] != b["source_id"]:
                raise ValueError("descriptive comparison requires both measurements from one source")
            fields = ("solvent", "temperature_C", "method", "endpoint")
            shared_protocol = all(a[field] == b[field] for field in fields)
            if not shared_protocol or a["relation"] != "=" or b["relation"] != "=":
                raise ValueError("descriptive measurements do not share the recorded point-value protocol")
            if a["review_status"] != "verified" or b["review_status"] != "verified":
                raise ValueError("restricted descriptive measurements require a completed source review")
            if a["unit"] != "umol/L" or b["unit"] != "umol/L":
                raise ValueError("CP1 descriptive ratios are restricted to original molar Ng records")
            delta = to_log_molar(b["value"], b["unit"]) - to_log_molar(a["value"], a["unit"])
            ratio = 10 ** delta
        elif status == "blocked_missing_measurements":
            if a or b or any(row["compound_id"] in {pair["left"], pair["right"]} for row in rows):
                raise ValueError("missing-measurement decision disagrees with the pilot")
        elif status == "blocked_incomparable_measurements":
            if not a or not b:
                raise ValueError("incomparability review requires both original records")
        else:
            raise ValueError("CP1 permits restricted descriptions or explicit blocks, not primary eligibility")
        output.append({**pair, "single_graph_edit_verified": True,
                       "equivalent_edit_sites": len(edits), "shared_reported_protocol": shared_protocol,
                       "primary_equilibrium_eligible": False,
                       "reported_ratio_right_over_left": ratio, "reported_delta_logS_right_minus_left": delta,
                       "ratio_interpretation": "descriptive_only_no_causal_or_significance_claim" if ratio else "not_calculated"})
    return output


def artifacts(root):
    structures = verify_references(root)
    rows = reviewed_pilot_rows(root, structures)
    pair_spec = read_json(root, "data/curation/pair_review.json")
    pairs = assess_pairs(structures, rows, pair_spec)
    decision = read_json(root, "data/curation/cp1_decision.json")
    retained = [p["pair_id"] for p in pairs if p["status"] == "restricted_descriptive"]
    if (decision["decision"] != "narrow" or decision["retained_pair_ids"] != retained
            or decision["primary_equilibrium_pairs"] != 0
            or decision["restricted_descriptive_pairs"] != len(retained)):
        raise ValueError("CP1 decision does not match the completed pair review")
    protocol = read_json(root, "config/study_protocol.json")
    reserved = {name for pair in pairs if pair["pair_id"] in retained for name in (pair["left"], pair["right"])}
    if (protocol["question"] != decision["active_question"]
            or protocol["version"] != decision["scope_freeze"].removeprefix("v")
            or set(protocol["case_study_holdout_compounds"]) != reserved):
        raise ValueError("frozen protocol/holdout policy disagrees with the CP1 decision")
    hashes = {}
    for name in ("data/structures/pubchem_manifest.json", "data/structures/identity_review.json",
                 "data/curation/measurement_reviews.json", "data/curation/pair_review.json",
                 "data/curation/cp1_decision.json", "data/literature/pilot_extraction.json",
                 "config/study_protocol.json"):
        hashes[name] = checksum(root / name)
    report = {"rdkit_version": rdBase.rdkitVersion, "input_sha256": hashes,
              "counts": {"reference_graphs_verified": len(structures["compounds"]),
                         "pilot_compound_ids": len({row['compound_id'] for row in rows}),
                         "measurements_assessed": len(rows), "prospective_pairs_reviewed": len(pairs),
                         "restricted_descriptive_pairs": len(retained), "primary_equilibrium_pairs": 0,
                         "pair_statuses": dict(Counter(p['status'] for p in pairs))},
              "decision": decision, "pairs": pairs}
    registry_fields = ("compound_id", "reference_cid", "reference_formula", "reference_inchikey",
                       "reference_smiles", "structure_scope", "has_pilot_measurement",
                       "mass_basis_status", "source_identity_evidence", "limitations")
    registry = [{key: record[key] for key in registry_fields} for record in structures["compounds"]]
    pair_fields = ("pair_id", "left", "right", "operation", "position_label", "status",
                   "single_graph_edit_verified", "shared_reported_protocol", "primary_equilibrium_eligible",
                   "reported_ratio_right_over_left", "reported_delta_logS_right_minus_left", "reason")
    pair_rows = [{key: record[key] for key in pair_fields} for record in pairs]
    holdout_fields = ("compound_id", "reference_cid", "reference_inchikey", "exclude_from_model_development", "reason")
    holdout = [{"compound_id": row["compound_id"], "reference_cid": row["reference_cid"],
                "reference_inchikey": row["reference_inchikey"], "exclude_from_model_development": "true",
                "reason": "Reserved external descriptive case study; audit identity variants and full source overlap before claiming independence."}
               for row in structures["compounds"] if row["compound_id"] in reserved]
    outputs = {"data/structures/verified_structures.json": json_bytes(structures),
               "data/curation/compound_registry.csv": csv_bytes(registry, registry_fields),
               "data/curation/comparison_review.csv": csv_bytes(pair_rows, pair_fields),
               "data/curation/case_study_holdout.csv": csv_bytes(holdout, holdout_fields),
               "data/curation/measurements.csv": rows_csv_bytes(rows),
               "reports/structure_pair_review.json": json_bytes(report)}
    return outputs, structures, pairs, report


def draw_pairs(root, structures, pairs):
    refs = {row["compound_id"]: row for row in structures["compounds"]}
    molecules, legends, highlights, colors = [], [], [], []
    for pair in pairs:
        if pair["status"] != "restricted_descriptive":
            continue
        left = Chem.MolFromSmiles(refs[pair["left"]]["reference_smiles"])
        right = Chem.MolFromSmiles(refs[pair["right"]]["reference_smiles"])
        rdDepictor.Compute2DCoords(left)
        match = right.GetSubstructMatch(left)
        if not match:
            raise ValueError("cannot align hydroxylation structures")
        rdDepictor.GenerateDepictionMatching2DStructure(right, left)
        extra = [atom.GetIdx() for atom in right.GetAtoms() if atom.GetIdx() not in match]
        molecules.extend([left, right])
        legends.extend([pair["left"], pair["right"] + " | " + pair["position_label"]])
        highlights.extend([[], extra])
        colors.extend([{}, {index: (0.20, 0.67, 0.42) for index in extra}])
    target = root / "reports/figures"
    target.mkdir(parents=True, exist_ok=True)
    for suffix, drawer in (("svg", rdMolDraw2D.MolDraw2DSVG(1100, 900, 550, 300)),
                           ("png", rdMolDraw2D.MolDraw2DCairo(1100, 900, 550, 300))):
        drawer.drawOptions().legendFontSize = 20
        drawer.DrawMolecules(molecules, legends=legends, highlightAtoms=highlights, highlightAtomColors=colors)
        drawer.FinishDrawing()
        payload = drawer.GetDrawingText()
        if isinstance(payload, str):
            payload = payload.encode("utf-8")
        (target / ("CP1_hydroxylation_comparisons." + suffix)).write_bytes(payload)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "check"])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        outputs, structures, pairs, report = artifacts(root)
        for name, payload in outputs.items():
            path = root / name
            if args.command == "check":
                if not path.exists() or path.read_bytes() != payload:
                    raise ValueError(f"review output is stale or changed: {name}")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(payload)
        if args.command == "build":
            draw_pairs(root, structures, pairs)
        print(json.dumps(report["counts"], indent=2))
        print("CP1 decision: narrow; three descriptive comparisons; zero validated equilibrium pairs.")
        return 0
    except (OSError, ValueError, KeyError, IndexError) as exc:
        print(f"Structure/pair review failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
