"""Step 3.1: fixed features, label-blind grouped partitions and analogue audit."""
import argparse
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem, DataStructs, rdBase
from rdkit.Chem import Crippen, Descriptors, Lipinski, rdMolDescriptors, rdFingerprintGenerator
from .evidence import checksum, read_table
from .grouping import GROUPED_FIELDS, csv_bytes

FEATURES = ("mw", "clogp", "tpsa", "hbd", "hba", "aromatic_fraction",
            "rotatable_bonds", "hydroxyl_count", "methoxy_count")
OH = Chem.MolFromSmarts("[OX2H1]-[#6;!$(C=[O,S,N])]")
OMe = Chem.MolFromSmarts("[OX2H0]([CH3])[#6;!$(C=[O,S,N])]")
FP = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048, includeChirality=False)
INPUT = "data/curation/aqsoldb_grouped.csv"
POLICY = "config/model_split_policy.json"
REGISTRY = "data/curation/compound_registry.csv"
HOLDOUT = "data/curation/case_study_holdout.csv"
SPLIT_FIELDS = ("ID", "split_group_id", "connectivity_group_id", "scaffold_group_id", "partition", "development_fold")
NEIGHBOR_FIELDS = ("ID", "partition", "nearest_training_ID", "tanimoto", "comparison_training_count")


def descriptors(mol):
    if mol is None or not mol.GetNumHeavyAtoms():
        raise ValueError("Invalid descriptor molecule")
    mol = Chem.RemoveHs(mol)
    values = (Descriptors.MolWt(mol), Crippen.MolLogP(mol),
              rdMolDescriptors.CalcTPSA(mol), Lipinski.NumHDonors(mol),
              Lipinski.NumHAcceptors(mol),
              sum(a.GetIsAromatic() and a.GetAtomicNum() > 1 for a in mol.GetAtoms()) / mol.GetNumHeavyAtoms(),
              rdMolDescriptors.CalcNumRotatableBonds(mol, rdMolDescriptors.NumRotatableBondsOptions.Strict),
              len({m[0] for m in mol.GetSubstructMatches(OH)}),
              len({m[0] for m in mol.GetSubstructMatches(OMe)}))
    if not all(math.isfinite(v) for v in values):
        raise ValueError("Nonfinite descriptor")
    return dict(zip(FEATURES, (round(v, 10) for v in values)))


def stable_key(seed, value):
    return hashlib.sha256(f"{seed}:{value}".encode()).hexdigest()


def connected_groups(rows):
    """Union overlapping cyclic scaffolds and connectivity groups."""
    parent = {r["ID"]: r["ID"] for r in rows}
    if len(parent) != len(rows):
        raise ValueError("Duplicate ID")
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    owners = {}
    for r in sorted(rows, key=lambda r: r["ID"]):
        keys = [("connectivity", r["connectivity_inchikey_14"])]
        if r["bemis_murcko_scaffold_smiles"] != "acyclic":
            keys.append(("scaffold", r["bemis_murcko_scaffold_smiles"]))
        for k in keys:
            if not k[1]:
                raise ValueError("Missing structural grouping key")
            previous = owners.setdefault(k, r["ID"])
            a, b = find(previous), find(r["ID"])
            parent[max(a, b)] = min(a, b)
    groups = defaultdict(list)
    for ident in sorted(parent):
        groups[find(ident)].append(ident)
    return dict(groups)


def assign_splits(rows, seed=42, test_fraction=.2, n_folds=5):
    groups = connected_groups(rows)
    if len(groups) < n_folds + 1:
        raise ValueError("Insufficient independent groups")
    ordered = sorted(groups.items(), key=lambda g: (-len(g[1]), stable_key(seed, g[0])))
    target = len(rows) * test_fraction
    targets = {"test": target, **{f"dev_{i}": (len(rows)-target)/n_folds for i in range(n_folds)}}
    counts = Counter()
    assignments = {}
    for ix, (gid, members) in enumerate(ordered):
        bucket = "dev_0" if ix == 0 else max(targets, key=lambda b: (
            targets[b]-counts[b], stable_key(seed, b)))
        counts[bucket] += len(members)
        for ident in members:
            assignments[ident] = (gid, bucket)
    if any(not counts[b] for b in targets):
        raise ValueError("Empty split")
    return assignments


def assert_no_group_overlap(rows, assignments):
    seen = {}
    for r in rows:
        _, bucket = assignments[r["ID"]]
        keys = [("connectivity", r["connectivity_inchikey_14"])]
        if r["bemis_murcko_scaffold_smiles"] != "acyclic":
            keys.append(("scaffold", r["bemis_murcko_scaffold_smiles"]))
        for key in keys:
            if seen.setdefault(key, bucket) != bucket:
                raise ValueError(f"Cross-partition structural overlap: {key}")


def nearest(fp, candidates, fingerprints):
    if not candidates:
        raise ValueError("Empty analogue comparison pool")
    values = DataStructs.BulkTanimotoSimilarity(fp, [fingerprints[i] for i in candidates])
    best = max(range(len(values)), key=values.__getitem__)
    return candidates[best], values[best]


def summarize(rows):
    values = [float(r["tanimoto"]) for r in rows]
    return {"n": len(values), "mean": round(statistics.mean(values), 6),
            "median": round(statistics.median(values), 6), "max": round(max(values), 6),
            **{f"ge_{t}": sum(v >= t for v in values) for t in (.7, .85, 1.0)}}


def artifacts(root):
    # utf-8-sig permits PowerShell-created JSON; all outputs are plain UTF-8.
    policy = json.loads((root / POLICY).read_text(encoding="utf-8-sig"))
    rows = sorted(read_table(root / INPUT, GROUPED_FIELDS), key=lambda r: r["ID"])
    if len(rows) != policy["input_count"] or tuple(policy["features"]) != FEATURES:
        raise ValueError("Input count or feature policy mismatch")
    if policy["test_label_evaluation_authorised"] is not False:
        raise ValueError("Step 3.1 cannot authorize label evaluation")
    assignments = assign_splits(rows, policy["seed"], policy["test_fraction"], policy["development_folds"])
    assert_no_group_overlap(rows, assignments)
    features, splits, fps = [], [], {}
    buckets = defaultdict(list)
    for r in rows:
        ident = r["ID"]
        mol = Chem.MolFromSmiles(r["standard_smiles"])
        features.append({"ID": ident, **descriptors(mol)})
        fps[ident] = FP.GetFingerprint(mol)
        gid, bucket = assignments[ident]
        buckets[bucket].append(ident)
        splits.append({"ID": ident, "split_group_id": gid,
                       "connectivity_group_id": r["connectivity_group_id"],
                       "scaffold_group_id": r["scaffold_group_id"],
                       "partition": "test" if bucket == "test" else "development",
                       "development_fold": "" if bucket == "test" else bucket[4:]})
    dev = sorted(i for i, (_, b) in assignments.items() if b != "test")
    neighbors = []
    for b in sorted(buckets):
        train = [i for i in dev if assignments[i][1] != b]
        for ident in buckets[b]:
            near, similarity = nearest(fps[ident], train, fps)
            neighbors.append({"ID": ident, "partition": b, "nearest_training_ID": near,
                              "tanimoto": similarity, "comparison_training_count": len(train)})
    registry = read_table(root / REGISTRY, ("compound_id", "reference_cid", "reference_formula",
        "reference_inchikey", "reference_smiles", "structure_scope", "has_pilot_measurement",
        "mass_basis_status", "source_identity_evidence", "limitations"))
    holdouts = read_table(root / HOLDOUT, ("compound_id", "reference_cid", "reference_inchikey",
        "exclude_from_model_development", "reason"))
    registry = {r["compound_id"]: r for r in registry}
    keys = {r["connectivity_inchikey_14"] for r in rows}
    case_audit = []
    for h in sorted(holdouts, key=lambda r: r["compound_id"]):
        case = registry[h["compound_id"]]
        mol = Chem.MolFromSmiles(case["reference_smiles"])
        key = Chem.MolToInchiKey(mol)
        if key != h["reference_inchikey"] or key.split("-")[0] in keys:
            raise ValueError("Reserved case identity conflict or overlap")
        near, sim = nearest(FP.GetFingerprint(mol), dev, fps)
        case_audit.append({"compound_id": h["compound_id"], "nearest_development_ID": near,
                           "tanimoto": sim, "connectivity_overlap": False})
    output = {
        "data/modeling/features.csv": csv_bytes(features, ("ID", *FEATURES)),
        "data/modeling/splits.csv": csv_bytes(splits, SPLIT_FIELDS),
        "data/modeling/nearest_training.csv": csv_bytes(neighbors, NEIGHBOR_FIELDS),
        "data/modeling/case_similarity.csv": csv_bytes(case_audit, ("compound_id", "nearest_development_ID", "tanimoto", "connectivity_overlap")),
    }
    report = {"stage": "3.1", "date": policy["date"], "rdkit": rdBase.rdkitVersion,
              "input_sha256": {p: checksum(root / p) for p in (INPUT, POLICY, REGISTRY, HOLDOUT, "config/study_protocol.json", "config/grouping_policy.json")},
              "output_sha256": {p: hashlib.sha256(v).hexdigest() for p, v in output.items()},
              "rows": len(rows), "feature_count": len(FEATURES), "development_count": len(dev),
              "test_count": len(buckets["test"]), "group_count": len(connected_groups(rows)),
              "cross_partition_connectivity_overlaps": 0, "cross_partition_cyclic_scaffold_overlaps": 0,
              "partitions": {b: {"rows": len(ids), "groups": len({assignments[i][0] for i in ids}),
                     "acyclic_rows": sum(r["bemis_murcko_scaffold_smiles"]=="acyclic" for r in rows if assignments[r["ID"]][1]==b),
                     "similarity": summarize([n for n in neighbors if n["partition"]==b])}
                     for b, ids in sorted(buckets.items())},
              "cases": case_audit, "test_labels_evaluated": False, "models_fitted": 0}
    output["reports/model_split_audit.json"] = (json.dumps(report, indent=2, allow_nan=False)+"\n").encode()
    return output, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "check"])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    a = parser.parse_args()
    outputs, report = artifacts(a.root)
    # Never overwrite a frozen, changed artifact. An intentional new split requires a new policy/version.
    for name, payload in outputs.items():
        path = a.root / name
        if path.exists() and path.read_bytes() != payload:
            raise ValueError(f"Frozen output differs: {name}")
        if a.command == "check" and not path.exists():
            raise ValueError(f"Missing frozen output: {name}")
    if a.command == "build":
        for name, payload in outputs.items():
            path = a.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
