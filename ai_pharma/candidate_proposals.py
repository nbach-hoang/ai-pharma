"""CP5 evidence-led fallback: verify references, audit overlap and nominate measurements."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from rdkit import Chem
from .benchmark import (ROOT, table, indexed, read_json, inputs, matrix, range_flags,
                        hashes, verify_hashes, write_frozen, json_bytes, csv_bytes, CRITERIA,
                        TEST_JSON, CASE_JSON, INPUT, FEATURES)
from .model_split import FP, nearest, descriptors
from .review import single_edit_matches

POLICY="config/candidate_proposal_policy.json"
REGISTRY="data/curation/compound_registry.csv"
PAIR="data/curation/comparison_review.csv"
MEASUREMENTS="data/curation/measurements.csv"
EXPOSURE="data/curation/case_study_exposure_register.csv"
AUDIT="data/modeling/candidate_reference_audit.csv"
PROPOSALS="data/modeling/measurement_proposals.csv"
REPORT="reports/candidate_proposal_audit.json"
TASKS={
    "OH_4PRIME":("Repeat the four-flavone protocol with verified pH, solid form and stability; test whether the reported small decrease survives control of conditions.","NG2005"),
    "OH_6":("Repeat chrysin/baicalein with concurrent degradation tracking and solid-phase checks; investigate the opposite reported direction despite descriptor identity with apigenin.","NG2005"),
    "OH_3PRIME":("Repeat apigenin/luteolin in the same condition block; quantify parent recovery and investigate whether the large reported change persists.","NG2005"),
    "OMETHYL_4PRIME":("Measure apigenin and acacetin side by side with one method and verified molecular mass basis; resolve the existing cross-study comparison block.","NG2005;ACACETIN2021"),
    "OH_KAEMPFEROL_QUERCETIN":("Measure the matched flavonol pair under the same protocol as an additional position-sensitive comparison; neither has a reviewed pilot concentration.","PUBCHEM_REFERENCES")
}

def select_pairs(registry,pairs,policy):
    """Selection never accesses predicted values; all nominated pairs must be verified graph edits."""
    chosen=[]
    for ident in policy["proposal_pair_ids"]:
        p=pairs[ident]
        l,r=p["left"],p["right"]
        a,b=[Chem.MolFromSmiles(registry[i]["reference_smiles"]) for i in (l,r)]
        if p["single_graph_edit_verified"]!="True" or not single_edit_matches(a,b,p["operation"]):
            raise ValueError("Unverified nominated pair: "+ident)
        chosen.append(p)
    if len(chosen)>5 or len({p["pair_id"] for p in chosen})!=len(chosen):
        raise ValueError("Invalid proposal set")
    return chosen

def enforce_no_rank(policy,test,cases):
    if (policy["ranking_authorised"] is not False or policy["new_predictions_authorised"] is not False
        or test["pair_ranking_authorised"] is not False or cases["rankings_authorised"]!=0):
        raise ValueError("Evidence-only route requires ranking abstention")

def artifacts(root):
    policy=read_json(root,POLICY)
    test=read_json(root,TEST_JSON)
    cases=read_json(root,CASE_JSON)
    criteria=read_json(root,CRITERIA)
    enforce_no_rank(policy,test,cases)
    verify_hashes(root,cases["input_sha256"])
    verify_hashes(root,cases["output_sha256"])
    refs=indexed(table(root,REGISTRY),"compound_id")
    pairs=indexed(table(root,PAIR),"pair_id")
    exposure=indexed(table(root,EXPOSURE),"compound_id")
    selected_pairs=select_pairs(refs,pairs,policy)
    selected={p[c] for p in selected_pairs for c in ("left","right")}
    feat,splits,near,dev,testids=inputs(root)
    raw=indexed(table(root,INPUT))
    mols={i:Chem.MolFromSmiles(raw[i]["standard_smiles"]) for i in dev}
    fps={i:FP.GetFingerprint(mols[i]) for i in dev}
    train=matrix(feat,dev)
    measurement=table(root,MEASUREMENTS)
    rows=[]
    for name in sorted(refs):
        ref=refs[name]
        mol=Chem.MolFromSmiles(ref["reference_smiles"])
        key=Chem.MolToInchiKey(mol)
        if key!=ref["reference_inchikey"]:
            raise ValueError("Reference graph identity mismatch")
        conn=key.split("-")[0]
        matches=sorted(i for i in raw if raw[i]["connectivity_inchikey_14"]==conn)
        if matches!=sorted(filter(None,exposure[name]["candidate_pool_matches"].split(";"))):
            raise ValueError("Candidate linkage differs from CP2 audit")
        d=descriptors(mol)
        nn,sim=nearest(FP.GetFingerprint(mol),dev,fps)
        in_range=bool(range_flags(train,np.array([[d[f] for f in FEATURES]]))[0])
        devmatch=[i for i in matches if i in dev]
        testmatch=[i for i in matches if i in testids]
        ms=[m for m in measurement if m["compound_id"]==name]
        rows.append({"compound_id":name,"reference_cid":ref["reference_cid"],"reference_inchikey":key,
                     "reference_smiles":ref["reference_smiles"],"structure_scope":ref["structure_scope"],
                     "selected_for_measurement_proposals":name in selected,
                     "pilot_measurement_ids":";".join(m["measurement_id"] for m in ms),
                     "pilot_measurement_count":len(ms),
                     "source_locations":" | ".join(m["source_id"]+": "+m["source_locator"] for m in ms),
                     "curated_overlap_ids":exposure[name]["curated_aqsoldb_matches"],
                     "raw_source_overlap_ids":exposure[name]["raw_source_matches"],
                     "development_connectivity_matches":";".join(devmatch),
                     "test_connectivity_matches":";".join(testmatch),
                     "nearest_development_ID":nn,"tanimoto":sim,"in_feature_range":in_range,
                     "structural_screen":in_range and sim>=criteria["similarity_threshold"],
                     "new_prediction_status":"withheld_no_prospective_ranking",
                     "availability":"not_checked",**d})
    audited=indexed(rows,"compound_id")
    proposals=[]
    for p in selected_pairs:
        ident,l,r=p["pair_id"],p["left"],p["right"]
        rationale,sources=TASKS[ident]
        proposals.append({"pair_id":ident,"left":l,"right":r,
                          "change":p["position_label"],"evidence_status":p["status"],
                          "source_ids":sources,"evidence_gap":p["reason"],
                          "left_measurement_ids":audited[l]["pilot_measurement_ids"],
                          "right_measurement_ids":audited[r]["pilot_measurement_ids"],
                          "left_source_locations":audited[l]["source_locations"],
                          "right_source_locations":audited[r]["source_locations"],
                          "proposal":rationale,"availability":"not_checked",
                          "prediction_rank":"withheld","status":"proposed_not_performed"})
    out={AUDIT:csv_bytes(rows,tuple(rows[0])),PROPOSALS:csv_bytes(proposals,tuple(proposals[0]))}
    summary={"stage":"5.1-5.3","decision":policy["decision"],"coconut_candidates":0,
             "reference_graphs_audited":len(rows),"selected_references":len(selected),
             "selected_reference_ids":sorted(selected),"measurement_proposals":len(proposals),
             "new_predictions":0,"rankings_authorised":0,
             "selected_structural_screen_pass":sum(r["structural_screen"] for r in rows if r["selected_for_measurement_proposals"]),
             "selected_development_overlap":sum(bool(r["development_connectivity_matches"]) for r in rows if r["selected_for_measurement_proposals"]),
             "selected_test_overlap":sum(bool(r["test_connectivity_matches"]) for r in rows if r["selected_for_measurement_proposals"]),
             "all_development_overlap":sum(bool(r["development_connectivity_matches"]) for r in rows),
             "all_test_overlap":sum(bool(r["test_connectivity_matches"]) for r in rows),
             "input_sha256":hashes(root,[POLICY,REGISTRY,PAIR,MEASUREMENTS,EXPOSURE,CRITERIA,TEST_JSON,CASE_JSON,INPUT,"data/modeling/features.csv","data/modeling/splits.csv"]),
             "output_sha256":{k:hashlib.sha256(v).hexdigest() for k,v in out.items()}}
    out[REPORT]=json_bytes(summary)
    return out,summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=["build","check"])
    p.add_argument("--root",type=Path,default=ROOT)
    a=p.parse_args()
    outputs,summary=artifacts(a.root)
    write_frozen(a.root,outputs,a.command=="check")
    print(json_bytes(summary).decode())

if __name__=="__main__":
    main()
