"""CP3/4 staged reproducible benchmark; development before freeze, test after freeze."""
import argparse
import csv
import hashlib
import json
import math
import platform
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import sklearn
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from rdkit import Chem
from .model_split import FEATURES, descriptors
from .evidence import checksum
from .grouping import csv_bytes

ROOT = Path(__file__).resolve().parents[1]
MODELS = ("training_median", "ridge", "random_forest")
POLICY = "config/model_training_policy.json"
CRITERIA = "config/model_evaluation_criteria.json"
DEV_CSV = "data/modeling/development_predictions.csv"
DEV_JSON = "reports/development_metrics.json"
TEST_CSV = "data/modeling/test_predictions.csv"
TEST_JSON = "reports/test_metrics.json"
CASE_CSV = "data/modeling/case_predictions.csv"
PAIR_CSV = "data/modeling/case_comparisons.csv"
CASE_JSON = "reports/case_study_analysis.json"
SPLITS = "data/modeling/splits.csv"
INPUT = "data/curation/aqsoldb_grouped.csv"
FEATURE_FILE = "data/modeling/features.csv"
NEIGHBORS = "data/modeling/nearest_training.csv"
SPLIT_AUDIT = "reports/model_split_audit.json"
PRED_FIELDS = ("ID", "fold", "split_group_id", "actual_logS", "nearest_training_ID",
               "tanimoto", "in_feature_range", *MODELS)


def read_json(root, name):
    return json.loads((root / name).read_text(encoding="utf-8-sig"))


def table(root, name):
    with (root / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def indexed(rows, key="ID"):
    out = {r[key]: r for r in rows}
    if len(out) != len(rows):
        raise ValueError(f"Duplicate {key}")
    return out


def hashes(root, paths):
    return {p: checksum(root / p) for p in paths}


def verify_hashes(root, expected):
    if hashes(root, expected) != expected:
        raise ValueError("Frozen input/output checksum mismatch")


def write_frozen(root, outputs, check=False):
    for path, payload in outputs.items():
        p = root / path
        if p.exists() and p.read_bytes() != payload:
            raise ValueError(f"Refusing to replace changed frozen output: {path}")
        if check and not p.exists():
            raise ValueError(f"Missing output: {path}")
    if not check:
        for path, payload in outputs.items():
            p = root / path
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(payload)


def json_bytes(value):
    return (json.dumps(value, indent=2, allow_nan=False)+"\n").encode()


def make_models(policy):
    return {
        "training_median": DummyRegressor(strategy="median"),
        "ridge": make_pipeline(StandardScaler(), Ridge(**policy["models"]["ridge"])),
        "random_forest": RandomForestRegressor(random_state=policy["seed"], **policy["models"]["random_forest"]),
    }


def inputs(root):
    audit = read_json(root, SPLIT_AUDIT)
    verify_hashes(root, audit["input_sha256"])
    verify_hashes(root, audit["output_sha256"])
    features = indexed(table(root, FEATURE_FILE))
    splits = indexed(table(root, SPLITS))
    near = indexed(table(root, NEIGHBORS))
    if set(features) != set(splits) or set(near) != set(splits):
        raise ValueError("Feature/split/neighbor ID mismatch")
    if {s["partition"] for s in splits.values()} != {"development","test"}:
        raise ValueError("Unexpected partition")
    dev = sorted(i for i,s in splits.items() if s["partition"]=="development")
    test = sorted(set(splits)-set(dev))
    if len(dev) != audit["development_count"] or len(test) != audit["test_count"]:
        raise ValueError("Frozen split count mismatch")
    return features, splits, near, dev, test


def labels(root, ids):
    # Only selected IDs' numerical values are parsed. Other labels are not returned.
    wanted = set(ids)
    out = {}
    for r in table(root, INPUT):
        if r["ID"] in wanted:
            if r["ID"] in out:
                raise ValueError("Duplicate label")
            out[r["ID"]] = float(r["original_logS"])
    if set(out) != wanted or not all(math.isfinite(v) for v in out.values()):
        raise ValueError("Missing/nonfinite selected label")
    return out


def matrix(features, ids):
    x = np.array([[float(features[i][f]) for f in FEATURES] for i in ids], dtype=float)
    if not np.isfinite(x).all():
        raise ValueError("Nonfinite features")
    return x


def range_flags(train, query):
    return np.all((query >= train.min(axis=0)-1e-9) & (query <= train.max(axis=0)+1e-9), axis=1)


def fit_predict(policy, train_x, train_y, query):
    models = make_models(policy)
    return {name: model.fit(train_x, train_y).predict(query) for name,model in models.items()}


def prediction_rows(ids, fold, splits, near, actual, predictions, flags):
    return [{"ID": i, "fold": fold, "split_group_id": splits[i]["split_group_id"],
             "actual_logS": actual[i], "nearest_training_ID": near[i]["nearest_training_ID"],
             "tanimoto": float(near[i]["tanimoto"]), "in_feature_range": bool(flags[j]),
             **{m: float(predictions[m][j]) for m in MODELS}} for j,i in enumerate(ids)]


def metrics(rows, model):
    if not rows:
        return {"n": 0, "mae": None, "rmse": None, "bias": None, "group_macro_mae": None}
    errors = np.array([float(r[model])-float(r["actual_logS"]) for r in rows])
    groups = {}
    for r,e in zip(rows,errors):
        groups.setdefault(r["split_group_id"], []).append(abs(e))
    return {"n": len(rows), "mae": float(np.mean(abs(errors))),
            "rmse": float(np.sqrt(np.mean(errors**2))), "bias": float(np.mean(errors)),
            "group_macro_mae": float(np.mean([np.mean(v) for v in groups.values()]))}


def eligible(row, threshold):
    return float(row["tanimoto"]) >= threshold and str(row["in_feature_range"]).lower()=="true"


def development(root, check=False):
    policy = read_json(root, POLICY)
    features,splits,near,dev,_ = inputs(root)
    y = labels(root, dev)
    rows = []
    fold_summary = {}
    for fold in range(5):
        val = [i for i in dev if splits[i]["development_fold"]==str(fold)]
        train = [i for i in dev if splits[i]["development_fold"]!=str(fold)]
        if not train or not val or set(train)&set(val):
            raise ValueError("Invalid fold")
        if {splits[i]["split_group_id"] for i in train}&{splits[i]["split_group_id"] for i in val}:
            raise ValueError("Split group leakage")
        tr, va = matrix(features,train), matrix(features,val)
        p = fit_predict(policy,tr,[y[i] for i in train],va)
        out = prediction_rows(val,str(fold),splits,near,y,p,range_flags(tr,va))
        rows.extend(out)
        fold_summary[str(fold)] = {m: metrics(out,m) for m in MODELS}
    if {r["ID"] for r in rows} != set(dev) or len(rows) != len(dev):
        raise ValueError("Invalid OOF predictions")
    rows.sort(key=lambda r:r["ID"])
    payload = csv_bytes(rows,PRED_FIELDS)
    summary = {"stage":"3.2","test_labels_evaluated":False,
               "input_sha256":hashes(root,[POLICY,SPLIT_AUDIT,INPUT,FEATURE_FILE,SPLITS,NEIGHBORS]),
               "predictions_sha256":hashlib.sha256(payload).hexdigest(),
               "software":{"python":platform.python_version(),"numpy":np.__version__,"sklearn":sklearn.__version__},
               "pooled":{m:metrics(rows,m) for m in MODELS},"folds":fold_summary}
    write_frozen(root,{DEV_CSV:payload,DEV_JSON:json_bytes(summary)},check)
    return summary


def freeze(root):
    if (root/TEST_JSON).exists() or (root/TEST_CSV).exists():
        raise ValueError("Test opened; cannot create or change criteria")
    summary = read_json(root, DEV_JSON)
    verify_hashes(root, summary["input_sha256"])
    if checksum(root/DEV_CSV) != summary["predictions_sha256"]:
        raise ValueError("OOF prediction hash mismatch")
    rows = table(root, DEV_CSV)
    chosen = min(("ridge","random_forest"),key=lambda m:summary["pooled"][m]["mae"])
    subset = [r for r in rows if eligible(r,.5)]
    if len(subset)<100:
        raise ValueError("Insufficient development calibration rows")
    errors = [abs(float(r[chosen])-float(r["actual_logS"])) for r in subset]
    q90 = float(np.quantile(errors,.90,method="higher"))
    criteria = {
        "stage":"3.3","date":"2026-12-03",
        "frozen_at_utc":datetime.now(timezone.utc).isoformat(),
        "test_evaluated_at_freeze":False,
        "development_sha256":hashes(root,[DEV_CSV,DEV_JSON,POLICY,SPLIT_AUDIT]),
        "selected_model":chosen,
        "selection_rule":"Lowest pooled development MAE among ridge and RF; never reselect from test.",
        "min_relative_mae_improvement":.10,
        "max_eligible_mae":1.0,
        "min_eligible_n":100,
        "similarity_threshold":.5,
        "feature_range_rule":"All nine features inside training min/max, tolerance 1e-9.",
        "uncertainty":{"eligible_development_n":len(subset),"absolute_residual_q90":q90,
                       "pair_delta_abstention_threshold":2*q90,
                       "min_test_empirical_coverage":.80,
                       "interpretation":"Descriptive OOF residual scale, not a confidence/prediction interval; pair threshold is a conservative heuristic, not a guarantee."},
        "rationale":"10% improvement is a pragmatic minimum against the median; one log unit is a tenfold error ceiling for coarse estimates, not precision chemistry. Similarity 0.50 and min/max are conservative operational screens, not validated domains. The OOF residual quantile is calibrated only using eligible development rows. CP2 found stereoisomer group label ranges mean 0.2004, max 2.3997 log units; these are heterogeneous labels, not experimental error bars. No confident ranking without independent comparable pair validation.",
        "decision_rule":"Restricted go for coarse empirical estimates only if pooled development and test MAE each improve >=10% over median, eligible development and test MAE <=1, eligible test n>=100, and eligible test residual coverage >=80%. Otherwise no-go for prospective predictive use. Global or case-study pair rankings not validated by single-molecule metrics.",
        "pair_rule":"Both molecules structurally eligible and absolute predicted delta strictly greater than 2*q90 necessary but not sufficient for ranking; no prospective ranking until comparable held-out pairs independently validate it."
    }
    if (root/CRITERIA).exists():
        raise ValueError("Criteria already frozen")
    write_frozen(root,{CRITERIA:json_bytes(criteria)})
    return criteria


def relative_improvement(summary, selected):
    return 1-summary[selected]["mae"]/summary["training_median"]["mae"]


def evaluate(root, check=False):
    criteria = read_json(root,CRITERIA)
    if criteria["test_evaluated_at_freeze"] is not False:
        raise ValueError("Invalid freeze")
    verify_hashes(root,criteria["development_sha256"])
    dev_summary = read_json(root,DEV_JSON)
    verify_hashes(root,dev_summary["input_sha256"])
    features,splits,near,dev,test = inputs(root)
    policy = read_json(root,POLICY)
    # Test labels parsed only after frozen criteria and hashes have passed.
    train_y = labels(root,dev)
    test_y = labels(root,test)
    tr,te = matrix(features,dev),matrix(features,test)
    p = fit_predict(policy,tr,[train_y[i] for i in dev],te)
    rows = prediction_rows(test,"test",splits,near,test_y,p,range_flags(tr,te))
    sel = criteria["selected_model"]
    threshold = criteria["similarity_threshold"]
    eligible_dev = [r for r in table(root,DEV_CSV) if eligible(r,threshold)]
    eligible_test = [r for r in rows if eligible(r,threshold)]
    pooled = {m:metrics(rows,m) for m in MODELS}
    q90 = criteria["uncertainty"]["absolute_residual_q90"]
    n = len(eligible_test)
    coverage = sum(abs(r[sel]-r["actual_logS"])<=q90 for r in eligible_test)/n if n else 0
    dm,tm = metrics(eligible_dev,sel),metrics(eligible_test,sel)
    gates = {"development_improvement":relative_improvement(dev_summary["pooled"],sel)>=criteria["min_relative_mae_improvement"],
             "test_improvement":relative_improvement(pooled,sel)>=criteria["min_relative_mae_improvement"],
             "eligible_development_mae":dm["mae"] is not None and dm["mae"]<=criteria["max_eligible_mae"],
             "eligible_test_mae":tm["mae"] is not None and tm["mae"]<=criteria["max_eligible_mae"],
             "eligible_test_count":n>=criteria["min_eligible_n"],
             "eligible_test_coverage":coverage>=criteria["uncertainty"]["min_test_empirical_coverage"]}
    slices = {"similarity_below_0.5":[r for r in rows if r["tanimoto"]<.5],
              "similarity_0.5_to_below_0.85":[r for r in rows if .5<=r["tanimoto"]<.85],
              "similarity_at_least_0.85":[r for r in rows if r["tanimoto"]>=.85],
              "fingerprint_not_identical":[r for r in rows if r["tanimoto"]<1],
              "similarity_below_0.85":[r for r in rows if r["tanimoto"]<.85]}
    payload = csv_bytes(rows,PRED_FIELDS)
    summary = {"stage":"3.4","criteria_sha256":checksum(root/CRITERIA),"test_predictions_sha256":hashlib.sha256(payload).hexdigest(),
               "selected_model":sel,"pooled":pooled,"relative_improvement":relative_improvement(pooled,sel),
               "eligible_development":dm,"eligible_test":tm,"eligible_test_coverage":coverage,
               "slices":{k:{m:metrics(v,m) for m in MODELS} for k,v in slices.items()},
               "gates":gates,"decision":"restricted_go_coarse_empirical_only" if all(gates.values()) else "no_go_prospective_prediction",
               "pair_ranking_authorised":False}
    write_frozen(root,{TEST_CSV:payload,TEST_JSON:json_bytes(summary)},check)
    return summary


def case_studies(root, check=False):
    from . import review
    criteria = read_json(root,CRITERIA)
    result = read_json(root,TEST_JSON)
    if checksum(root/CRITERIA)!=result["criteria_sha256"] or checksum(root/TEST_CSV)!=result["test_predictions_sha256"]:
        raise ValueError("Test artifacts inconsistent")
    verify_hashes(root,criteria["development_sha256"])
    features,splits,near,dev,test = inputs(root)
    policy = read_json(root,POLICY)
    registry = indexed(table(root,"data/curation/compound_registry.csv"),"compound_id")
    holdouts = indexed(table(root,"data/curation/case_study_holdout.csv"),"compound_id")
    sim = indexed(table(root,"data/modeling/case_similarity.csv"),"compound_id")
    ids = sorted(holdouts)
    case_features = {i:descriptors(Chem.MolFromSmiles(registry[i]["reference_smiles"])) for i in ids}
    train,query = matrix(features,dev),matrix(case_features,ids)
    y = labels(root,dev)
    preds = fit_predict(policy,train,[y[i] for i in dev],query)
    flags = range_flags(train,query)
    rows = []
    for j,i in enumerate(ids):
        if sim[i]["connectivity_overlap"].lower()!="false":
            raise ValueError("Case identity overlap")
        rows.append({"compound_id":i,**case_features[i],"nearest_development_ID":sim[i]["nearest_development_ID"],
                     "tanimoto":float(sim[i]["tanimoto"]),"in_feature_range":bool(flags[j]),
                     "structural_eligibility":bool(flags[j] and float(sim[i]["tanimoto"])>=criteria["similarity_threshold"]),
                     **{m:float(preds[m][j]) for m in MODELS}})
    by_id = indexed(rows,"compound_id")
    measured = indexed([r for r in table(root,"data/curation/measurements.csv") if r["source_id"]=="NG2005"],"compound_id")
    pairs = []
    explanations = {
        "OH_4PRIME":"Added phenolic OH increases polar surface area and hydrogen-bonding capacity; hydration could improve, but crystal packing, ionisation and degradation may counteract it. Observed concentration decreases; mechanism unresolved.",
        "OH_6":"Added A-ring OH may change local hydrogen bonding and solid packing; strong degradation in the separate stability experiment limits interpretation. No causal effect established.",
        "OH_3PRIME":"Adjacent B-ring OH groups may alter local hydrogen bonding, ionisation and oxidation susceptibility; none of these mechanisms is measured here. Observed increase is descriptive."}
    for pair in table(root,"data/curation/comparison_review.csv"):
        if pair["status"]!="restricted_descriptive":
            continue
        l,r = pair["left"],pair["right"]
        if not review.single_edit_matches(Chem.MolFromSmiles(registry[l]["reference_smiles"]),
                                          Chem.MolFromSmiles(registry[r]["reference_smiles"]), pair["operation"]):
            raise ValueError("Case graph edit no longer matches reviewed transformation")
        a,b = measured[l],measured[r]
        if any(a[k]!=b[k] for k in ("source_id","solvent","temperature_C","method","unit","relation")) or a["unit"]!="umol/L" or a["relation"]!="=":
            raise ValueError("Case evidence changed")
        ml,mr = float(a["value"]),float(b["value"])
        delta = math.log10(mr/ml)
        if not math.isclose(delta,float(pair["reported_delta_logS_right_minus_left"]),abs_tol=1e-10):
            raise ValueError("Case delta inconsistent")
        pc = {m:by_id[r][m]-by_id[l][m] for m in MODELS}
        sel = criteria["selected_model"]
        direction = "tie" if abs(pc[sel])<1e-10 else "agrees" if pc[sel]*delta>0 else "disagrees"
        structural = by_id[l]["structural_eligibility"] and by_id[r]["structural_eligibility"]
        margin = abs(pc[sel])>criteria["uncertainty"]["pair_delta_abstention_threshold"]
        pairs.append({"pair_id":pair["pair_id"],"left":l,"right":r,"position":pair["position_label"],
                      "left_measurement_id":a["measurement_id"],"right_measurement_id":b["measurement_id"],
                      "left_source_locator":a["source_locator"],"right_source_locator":b["source_locator"],
                      "left_reported_uM":ml,"right_reported_uM":mr,"reported_ratio":mr/ml,"reported_delta_logS":delta,
                      **{f"delta_{f}":by_id[r][f]-by_id[l][f] for f in FEATURES},
                      **{f"predicted_delta_{m}":pc[m] for m in MODELS},
                      "selected_model_direction":direction,"both_structurally_eligible":structural,
                      "exceeds_heuristic_margin":margin,"ranking_authorised":False,
                      "condition_limit":pair["reason"],"plausible_explanation_not_verified":explanations[pair["pair_id"]]})
    if len(pairs)!=3:
        raise ValueError("Expected three frozen descriptive pairs")
    outputs = {CASE_CSV:csv_bytes(rows,tuple(rows[0])),PAIR_CSV:csv_bytes(pairs,tuple(pairs[0]))}
    summary = {"stage":"4.1-4.2","selected_model":result["selected_model"],"CP3_decision":result["decision"],
               "input_sha256":hashes(root,[CRITERIA,TEST_JSON,TEST_CSV,"data/curation/comparison_review.csv","data/curation/measurements.csv","data/curation/compound_registry.csv","data/modeling/case_similarity.csv"]),
               "output_sha256":{k:hashlib.sha256(v).hexdigest() for k,v in outputs.items()},
               "compounds":rows,"comparisons":pairs,
               "direction_agreements":sum(r["selected_model_direction"]=="agrees" for r in pairs),
               "rankings_authorised":0,"decision":"restricted_descriptive_only"}
    outputs[CASE_JSON]=json_bytes(summary)
    write_frozen(root,outputs,check)
    return summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=["development","freeze","test","cases","check"])
    p.add_argument("--root",type=Path,default=ROOT)
    a=p.parse_args()
    if a.stage=="development": result=development(a.root)
    elif a.stage=="freeze": result=freeze(a.root)
    elif a.stage=="test": result=evaluate(a.root)
    elif a.stage=="cases": result=case_studies(a.root)
    else:
        development(a.root,True)
        evaluate(a.root,True)
        case_studies(a.root,True)
        result={"verified":"development, frozen-test and case-study outputs exactly reproduced"}
    print(json.dumps(result,indent=2,allow_nan=False))

if __name__=="__main__":
    main()
