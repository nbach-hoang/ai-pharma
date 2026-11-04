# Checkpoint plan for Melinda: flavonoid solubility

**Owner:** Ngoc Bach. **Prepared:** 4 November 2026. **Plan version:** 1.0.

**Use this file whenever the project is recalled for clarification or verification.** It is the authoritative implementation ledger. Read the protocol and linked evidence before making scientific claims. Update statuses only when the stated outputs and checks exist.

## Active scope and present state

The active direction is the latest chemistry proposal, `CHEMISTRY_PROJECT_PLAN.md`: hydroxylation/O-methylation, measured aqueous solubility, and interpretable prediction for related flavonoids. The older DPP-4 proposal remains an alternative, not a second simultaneous project. This follows the direction recorded in the two existing proposals; Melinda's agreement has not been established here.

**Overall status:** CP1 in progress. **Completed implementation:** step 1.1. **Next action:** step 1.2, extract and audit primary experimental measurements. **Scientific results:** none yet. **Updates sent to Melinda:** none.

The study is long: approximately six part-time weeks in the original proposal, with data access and curation likely to control the pace. These are effort estimates, not promised dates. Following the user's instruction for long work, this session implements the first step, not the full first checkpoint.

## Checkpoints to report

| ID | Question for Melinda | Concrete deliverable | Completion / verification rule | Status |
| --- | --- | --- | --- | --- |
| CP1 | Is there a clear chemical question and enough comparable evidence? | Versioned protocol, source/access log, pilot evidence table, three proposed comparisons, feasibility decision | Aim for 10–20 measured compounds and at least three reviewed comparisons; verify original table/page locations, structures, endpoint, solvent, pH, temperature, method, and solid-form limits. If evidence is sparse, complete with a documented narrower scope instead of claiming those targets were met. | In progress: 1.1 complete; 1.2–1.3 open |
| CP2 | Can we build a defensible dataset without mixing different quantities? | Dated raw snapshots/checksums, clean modelling table, exclusions, duplicate groups, endpoint summary, external-set overlap audit | Every retained label traceable; original and standardised structures linked; transformations checked; duplicates grouped; missing conditions and dataset selection biases reported. Decide whether a broad ML benchmark is supportable. | Not started |
| CP3 | Does a simple model predict unfamiliar chemistry better than a basic baseline? | Frozen split assignments, development comparison, prespecified test criteria, held-out predictions, error/applicability report | Constant, ridge, and random forest use identical splits; transformations fitted within training folds; structure/analogue leakage audited; test set opened only after criteria freeze. Report failures as results. | Not started |
| CP4 | Can we explain three structural changes using both chemistry and evidence? | Three annotated case studies, matched-condition tables, descriptor/prediction differences, limitations | Verify actual substitution changes and conditions; distinguish measured differences, model behaviour, plausible mechanisms, and unresolved explanations. Do not infer a confident ranking from a difference smaller than supported uncertainty. | Not started |
| CP5 | Which focused natural-product comparisons warrant a measurement? | Reproducibly selected 20–50-compound pilot, applicability/overlap table, zero to five supported proposals | Only use a method supported at CP3; separate known measurements from predictions and real compounds from virtual modifications. If unsupported, document no-go and make only evidence-led experimental proposals. | Not started |
| CP6 | What has the study established and what should be tested next? | Reproducible report, figures, evidence tables, validation proposal, five-minute explanation | Re-run the documented workflow from saved inputs; reconcile counts/claims with outputs; label uncertainties and all unperformed experiments; finish a local handoff package. | Not started |

The compound counts are planning targets, not adequacy thresholds. Checkpoints can conclude with a justified limitation or no-go decision. Numerical claims require corresponding data; software passing checks cannot substitute for source or chemical review.

## Ordered implementation steps

Dependencies run CP1 → CP2 → CP3 → CP4 → CP5 → CP6. Literature notes can be collected earlier, but external case-study compounds must be identified and excluded from model development before fitting if they will be claimed as independent evaluation.

| Step | Implement | Reviewable output / check | Depends on | Approximate effort | State |
| --- | --- | --- | --- | --- | --- |
| 1.1 | Fix the question and draft inclusion rules; establish source/measurement intake and numerical checks | Protocol v0.1, input tables, initial access audit, runnable checker, tests, CP1 progress note | Existing chemistry proposal | One working session | Complete; outputs below |
| 1.2 | Read 3–5 original experimental/method papers; retrieve permissible source files; extract a pilot of approximately 10–20 measured compounds | Exact table/page/row locators; raw-file manifests; original values/units; missing conditions; no values taken solely from abstracts | 1.1 | 2–3 sessions; access dependent | Next |
| 1.3 | Verify structures and three potential comparisons; review condition comparability; freeze or narrow the study | Pair-review table and annotated structures; documented CP1 go/narrow/no-go decision; protocol v1.0 | 1.2 | 1–2 sessions | Open |
| 2.1 | Obtain and audit a versioned broad solubility dataset, initially AqSolDB | Raw snapshot/checksum/licence; column/reliability-group/endpoint audit; chosen subset and exclusions | CP1 decision | 1–2 sessions | Open |
| 2.2 | Implement structure standardisation, concentration conversion, repeat-measurement handling and provenance links | Original/standardised structures; clean table; exclusion log; tested transformations | 2.1 | 2–3 sessions | Open |
| 2.3 | Group duplicate/related structures and check case-study overlap against all development data | Duplicate groups; independent/exposed case-study register; diversity and label summary; CP2 decision | 2.2 | 1 session | Open |
| 3.1 | Compute fixed descriptors; save grouped split assignments and audit cross-split similarity | Feature specification; split files; leakage audit; feasibility of grouped evaluation | CP2 | 1–2 sessions | Open |
| 3.2 | Fit training-median, ridge, and modest random-forest methods using grouped development folds | Fold predictions/MAE; settings/seed/software manifest; scaling within folds | 3.1 | 1–2 sessions | Open |
| 3.3 | Freeze numerical acceptance, ranking/applicability and uncertainty rules before test evaluation | Dated criteria file with justification from development performance and measurement disagreement | 3.2 | 1 session | Open |
| 3.4 | Evaluate the frozen test split and decide supported use | Held-out predictions; method table; error/similarity plots; uncertainty; CP3 go/restrict/no-go | 3.3 | 1–2 sessions | Open |
| 4.1 | Prepare three verified chemical comparison panels | Stated substitution pattern, conditions, measured values, descriptor and prediction changes | CP3 and reviewed CP1 pairs | 1–2 sessions | Open |
| 4.2 | Analyse successes/failures and label strength of explanations | Directly supported / plausible / unresolved discussion; CP4 case-study package | 4.1 | 1–2 sessions | Open |
| 5.1 | Freeze a dated COCONUT source and select 20–50 eligible flavonoids reproducibly | Release/checksum, selection rule/seed, structures, measured-data overlap | CP3 supported use and CP4 | 1 session | Open |
| 5.2 | Apply the supported method and review applicability | Predictions separated from measured records; nearest training analogues and property-range flags | 5.1 | 1 session | Open |
| 5.3 | Review up to five measurement proposals, or record no supported candidates | Evidence-linked proposal table, availability status if checked, CP5 decision | 5.2 | 1–2 sessions | Open |
| 6.1 | Assemble the report, figures and proposed controlled-solubility experiment | Concise findings with source links; facilities-dependent validation proposal | CP4 and CP5 decision | 1–2 sessions | Open |
| 6.2 | Reproduce the workflow and prepare Melinda handoff | Reproduction log; final ledger; five-minute explanation and limitations | 6.1 | 1 session | Open |

## Step 1.1 completion evidence

- `docs/STUDY_PROTOCOL.md` and `config/study_protocol.json`: research question, target representation, provisional inclusion rules, decision points, seed and explicit freeze status.
- `data/curation/sources.csv`: four source records with access status and checked date. A registered source is not a downloaded or extracted dataset.
- `data/curation/measurements.csv`: header-only intake table; zero experimental values entered.
- `docs/EVIDENCE_GUIDE.md` and `docs/SOURCE_AUDIT.md`: entry rules, unit conventions, source-access findings and next retrieval actions.
- `ai_pharma/`: standard-library audit command; checks references, record shape, numerical validity, conditions, conversion and optional local source checksums.
- `tests/test_evidence.py`: synthetic regression checks for conversions, malformed inputs, traceability, and conservative review eligibility. Synthetic values remain outside the research data.
- `reports/evidence_audit.md` / `.json`: generated audit with input checksums and zero-data status.
- `reports/checkpoints/CP1_progress.md`: locally prepared progress update for Melinda; not sent.

**Verification:** run `python -m unittest discover -s tests -v`, then `python -m ai_pharma audit`. The latter should report four registered sources, zero measurements, no input errors, and an explicit empty-evidence warning. `python -m ai_pharma audit --require-reviewed` must exit unsuccessfully while reviewed evidence is absent. The completed run is recorded in `reports/checkpoints/CP1_progress.md`.

**Limits:** structure parsing, automated matched-pair detection, duplicate chemistry, model training, and experimental comparability review are not implemented in step 1.1. The checker uses entered human-review flags, not independent chemical verification.

## Reporting and verification routine

At each checkpoint, prepare `reports/checkpoints/CP<N>_report.md` with:

1. The question addressed and decision reached: go, narrow, restrict, or no-go.
2. Completed step IDs and links to actual outputs.
3. Data counts, exclusions, source/snapshot identifiers, and what was verified.
4. Scientific findings separated from planned analyses and plausible explanations.
5. Remaining limitations, any concrete question for Melinda, and the next action.

Use `CP<N>_progress.md` for incomplete checkpoints so a progress update is not confused with completion. Prepare reports locally; send/share only when explicitly requested. Technical implementation can proceed under the chosen protocol while review is pending; this plan does not claim Melinda's approval.

For any request to clarify or verify progress: read this ledger, inspect the cited output, reproduce the relevant check when warranted, and report discrepancies. A changed question, endpoint, split rule, or acceptance criterion must be dated in the change log; post-test changes require exploratory labelling and a new independent evaluation where possible.

## Decisions and change log

| Date | Decision / change | Basis / remaining uncertainty |
| --- | --- | --- |
| 2026-11-04 | Use the chemistry-guided solubility direction as active; retain DPP-4 separately | Latest direction in existing project documents; no external approval inferred |
| 2026-11-04 | Implement step 1.1 in this session because the full study is long | User requested the first step for long work |
| 2026-11-04 | Protocol v0.1 remains provisional until the CP1 feasibility review | Pair availability, measurement conditions and broader endpoint comparability are not yet known |
| 2026-11-04 | Do not fill numerical evidence from abstracts/search previews | Preserve table/page traceability and prevent unsupported measurements |
