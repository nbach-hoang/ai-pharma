# Checkpoint 5 report — 3 December 2026

**Decision: No-Go for prospective model ranking; evidence-led measurement proposals only.** Steps 5.1–5.3 are closed through the explicitly permitted fallback, not through completion of the originally planned COCONUT screen.

## Executed work

- Consulted official COCONUT download/API documentation, https://coconut.naturalproducts.net/download and https://coconut.naturalproducts.net/api-documentation. Direct local API-spec retrieval failed DNS resolution (11001). No release was downloaded, no source hash or membership is claimed, and the 20–50-compound goal was not met. Because CP4 did not support pairwise ranking, we did not substitute a fabricated or unvalidated screen.
- Verified 12 existing molecular references; selected exactly seven distinct compounds by the union of the five earlier reviewed single-edit pairs, not by predicted solubility.
- Recomputed nearest-development Morgan similarity and nine-feature range flags, plus links to original pilot measurements and candidate/raw-set connectivity matches. Six of seven selected references pass the structural screen; baicalein fails (0.420). Quercetin has development overlap (C-2442); zero selected test overlaps. Among 12 audited references, two match development (morin parent and quercetin) and one matches test (hesperidin).
- No new predictions, virtual compounds or ranking claims. Availability not checked. Existing CP4 predictions remain separate from experimental records.

| Proposed controlled measurement | Evidence basis | Question |
| --- | --- | --- |
| Chrysin/apigenin | NG2005 PDF pp.2–3,5 | Does the reported small 4'-OH decrease persist? |
| Chrysin/baicalein | NG2005, same pages | Does the reported opposite 6-OH direction persist with stability checks? |
| Apigenin/luteolin | NG2005, same pages | Does the large 3'-OH increase persist? |
| Apigenin/acacetin | NG2005; ACACETIN2021 Table 2 | Can a same-condition O-methylation comparison resolve cross-study confounding? |
| Kaempferol/quercetin | Verified PubChem references, no pilot concentrations | Does the additional 3'-OH affect operational concentration under a common protocol? |

The first three pairs share compounds: four flavones, not six independent measurements. The additional two proposals bring the total to seven compounds. All proposals are unperformed and are not ordered by expected solubility.

## Outputs and checks

- `config/candidate_proposal_policy.json`: documented fallback and source-access result.
- `data/modeling/candidate_reference_audit.csv`, `measurement_proposals.csv`: original structures, measurement IDs and source locations, exact overlap, applicability audit and five proposals.
- `reports/candidate_proposal_audit.json`: hashes and counts; `python -m ai_pharma.candidate_proposals check` reproduced exact outputs. Five new synthetic tests; full suite 121/121 passed.
- Proposed validation protocol in `docs/PROPOSED_CONTROLLED_SOLUBILITY.md`. No lab resources, purchasing, safety approval or completed experiment implied.

Next: CP6 final report and handoff. COCONUT acquisition and validated prospective model ranking remain future work, not completed research.
