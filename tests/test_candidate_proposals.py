"""CP5 evidence-only proposal safeguards; synthetic test graphs."""
import unittest
import importlib.util
HAS_DEPS=all(importlib.util.find_spec(p) for p in ("rdkit","numpy","sklearn"))
if HAS_DEPS:
    from ai_pharma.candidate_proposals import select_pairs,enforce_no_rank

@unittest.skipUnless(HAS_DEPS,"Model dependencies required")
class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.refs={"a":{"reference_smiles":"c1ccccc1"},"b":{"reference_smiles":"Oc1ccccc1"}}
        self.pairs={"p":{"pair_id":"p","left":"a","right":"b","operation":"hydroxylation","single_graph_edit_verified":"True"}}
    def test_exact_edit(self):
        self.assertEqual(len(select_pairs(self.refs,self.pairs,{"proposal_pair_ids":["p"]})),1)
    def test_nonedit_rejected(self):
        self.refs["b"]["reference_smiles"]="Cc1ccccc1"
        with self.assertRaises(ValueError):
            select_pairs(self.refs,self.pairs,{"proposal_pair_ids":["p"]})
    def test_duplicate_proposal(self):
        with self.assertRaises(ValueError):
            select_pairs(self.refs,self.pairs,{"proposal_pair_ids":["p","p"]})
    def test_ranking_not_authorised(self):
        policy={"ranking_authorised":False,"new_predictions_authorised":False}
        enforce_no_rank(policy,{"pair_ranking_authorised":False},{"rankings_authorised":0})
        with self.assertRaises(ValueError):
            enforce_no_rank(policy,{"pair_ranking_authorised":False},{"rankings_authorised":1})
    def test_prediction_not_authorised(self):
        with self.assertRaises(ValueError):
            enforce_no_rank({"ranking_authorised":False,"new_predictions_authorised":True},{"pair_ranking_authorised":False},{"rankings_authorised":0})
