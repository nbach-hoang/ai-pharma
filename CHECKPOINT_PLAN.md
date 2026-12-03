# Checkpoint plan for Melinda: flavonoid solubility

**Owner:** Ngoc Bach. **Prepared:** 4 November 2026. **Plan version:** 1.3.

**Use this file whenever the project is recalled for clarification or verification.** It is the authoritative implementation ledger. Read the protocol and linked evidence before making scientific claims. Update statuses only when the stated outputs and checks exist.

## Active scope and present state

The active direction is the latest chemistry proposal, `CHEMISTRY_PROJECT_PLAN.md`: hydroxylation/O-methylation, measured aqueous solubility, and interpretable prediction for related flavonoids. The older DPP-4 proposal remains an alternative, not a second simultaneous project. This follows the direction recorded in the two existing proposals; Melinda's agreement has not been established here.

**Overall status:** All six checkpoints closed: CP1 narrow; CP2 restricted empirical benchmark; CP3 Restricted Go for coarse estimates; CP4 restricted descriptive; CP5 No-Go for ranking with evidence-led fallback; CP6 final report and reproduction complete. **Implementation:** steps 1.1-4.2 executed, steps 5.1-5.3 closed via documented fallback, steps 6.1-6.2 complete. **Evidence:** 15 pilot records / 10 measured IDs; 7,235 benchmark records (5,828 development, 1,407 test); forest held-out MAE 0.810, 6/6 gates; 2/3 descriptive direction agreements, 0 confident rankings; 12 reference graphs audited, 7 selected, 5 proposed measurements. **Verification:** 121/121 tests, 11/11 commands; nine-page LaTeX final report. **Unperformed:** COCONUT 20-50 pilot, prospective ranking, laboratory experiments, procurement. **Next scientific action:** discuss facilities and feasibility of proposed controlled-solubility measurements. **Updates sent to Melinda:** none.

**Repository:** [nbach-hoang/ai-pharma](https://github.com/nbach-hoang/ai-pharma), private. Original full-text papers are kept in a local cache and excluded from Git.

The study is long: approximately six part-time weeks in the original proposal, with data access and curation controlling the pace. These are effort estimates, not promised dates. Step 1.3 closed CP1 through the plan's narrower-scope route: operational concentration comparisons can be described, but controlled equilibrium/causal conclusions are not supported. See `reports/checkpoints/CP1_report.md` and protocol v1.0. A model benchmark remains conditional on CP2.

## Checkpoints to report

| ID | Question for Melinda | Concrete deliverable | Completion / verification rule | Status |
| --- | --- | --- | --- | --- |
| CP1 | Is there a clear chemical question and enough comparable evidence? | Versioned protocol, source/access log, pilot evidence table, three proposed comparisons, feasibility decision | Aim for 10–20 measured compounds and at least three reviewed comparisons; verify original table/page locations, structures, endpoint, solvent, pH, temperature, method, and solid-form limits. If evidence is sparse, complete with a documented narrower scope instead of claiming those targets were met. | Complete: narrow to three descriptive OH comparisons; zero validated equilibrium pairs; CP1_report.md |
| CP2 | Can we build a defensible dataset without mixing different quantities? | Dated raw snapshots/checksums, clean modelling table, exclusions, duplicate groups, endpoint summary, external-set overlap audit | Every retained label traceable; original and standardised structures linked; transformations checked; duplicates grouped; missing conditions and dataset selection biases reported. Decide whether a broad ML benchmark is supportable. | Complete: Restricted Go for empirical room-temperature saturation modeling; CP2_report.md |
| CP3 | Does a simple model predict unfamiliar chemistry better than a basic baseline? | Frozen split assignments, development comparison, prespecified test criteria, held-out predictions, error/applicability report | Constant, ridge, and random forest use identical splits; transformations fitted within training folds; structure/analogue leakage audited; test set opened only after criteria freeze. Report failures as results. | Complete: Restricted Go for coarse empirical estimates only; CP3_report.md |
| CP4 | Can we explain three structural changes using both chemistry and evidence? | Three annotated case studies, matched-condition tables, descriptor/prediction differences, limitations | Verify actual substitution changes and conditions; distinguish measured differences, model behaviour, plausible mechanisms, and unresolved explanations. Do not infer a confident ranking from a difference smaller than supported uncertainty. | Complete: restricted descriptive; 0/3 rankings authorised; CP4_report.md |
| CP5 | Which focused natural-product comparisons warrant a measurement? | Reproducibly selected 20–50-compound pilot, applicability/overlap table, zero to five supported proposals | Only use a method supported at CP3; separate known measurements from predictions and real compounds from virtual modifications. If unsupported, document no-go and make only evidence-led experimental proposals. | Closed: No-Go for model ranking; 12 references audited, 7 selected, 5 evidence-led proposals; COCONUT screen unperformed; CP5_report.md |
| CP6 | What has the study established and what should be tested next? | Reproducible report, figures, evidence tables, validation proposal, five-minute explanation | Re-run the documented workflow from saved inputs; reconcile counts/claims with outputs; label uncertainties and all unperformed experiments; finish a local handoff package. | Complete: report, 121/121 tests, 11/11 reproducibility checks, local five-minute handoff; CP6_report.md |

The compound counts are planning targets, not adequacy thresholds. Checkpoints can conclude with a justified limitation or no-go decision. Numerical claims require corresponding data; software passing checks cannot substitute for source or chemical review.

## Ordered implementation steps

Dependencies run CP1 → CP2 → CP3 → CP4 → CP5 → CP6. Literature notes can be collected earlier, but external case-study compounds must be identified and excluded from model development before fitting if they will be claimed as independent evaluation.

| Step | Implement | Reviewable output / check | Depends on | Approximate effort | State |
| --- | --- | --- | --- | --- | --- |
| 1.1 | Fix the question and draft inclusion rules; establish source/measurement intake and numerical checks | Protocol v0.1, input tables, initial access audit, runnable checker, tests, CP1 progress note | Existing chemistry proposal | One working session | Complete; outputs below |
| 1.2 | Read 3–5 original experimental/method papers; retrieve permissible source files; extract a pilot of approximately 10–20 measured compounds | Exact table/page/row locators; raw-file manifests; original values/units; missing conditions; no values taken solely from abstracts | 1.1 | 2–3 sessions; access dependent | Complete: five core papers reviewed; 15 records / 10 compound IDs, including three contextual flavonoids; see evidence below |
| 1.3 | Verify structures and three potential comparisons; review condition comparability; freeze or narrow the study | Pair-review table and annotated structures; documented CP1 go/narrow/no-go decision; protocol v1.0 | 1.2 | 1–2 sessions | Complete: 12 reference graphs, five pair reviews, three restricted descriptions; protocol v1.0 frozen |
| 2.1 | Obtain and audit a versioned broad solubility dataset, initially AqSolDB | Raw snapshot/checksum/licence; column/reliability-group/endpoint audit; chosen subset and exclusions | CP1 narrow decision; model feasibility remains conditional | 1–2 sessions | Complete: 9,982 author-snapshot rows; 7,235 provisional intake; no model-ready dataset |
| 2.2 | Implement structure standardisation, concentration conversion, repeat-measurement handling and provenance links | Original/standardised structures; clean table; exclusion log; tested transformations | 2.1; preserve missing conditions and resolve/quarantine identity conflicts | 2–3 sessions | Complete: 7,235 standardised rows; 183 stereoisomer groups (384 rows); clean table; zero exclusions; see evidence below |
| 2.3 | Group duplicate/related structures and check case-study overlap against all development data | Duplicate groups; independent/exposed case-study register; diversity and label summary; CP2 decision | 2.2 | 1 session | Complete: 1,610 scaffolds + 1,753 acyclics; 7,034 connectivity cores; 183 stereoisomer groups; 4/4 holdouts unexposed; CP2 decision recorded; see evidence below |
| 3.1 | Compute fixed descriptors; save grouped split assignments and audit cross-split similarity | Feature specification; split files; leakage audit; feasibility of grouped evaluation | CP2 | 1–2 sessions | Complete: 7,235 rows, 9 descriptors, 5,828 development / 1,407 test |
| 3.2 | Fit training-median, ridge, and modest random-forest methods using grouped development folds | Fold predictions/MAE; settings/seed/software manifest; scaling within folds | 3.1 | 1–2 sessions | Complete: 5,828 OOF predictions per model; forest MAE 0.789 |
| 3.3 | Freeze numerical acceptance, ranking/applicability and uncertainty rules before test evaluation | Dated criteria file with justification from development performance and measurement disagreement | 3.2 | 1 session | Complete: criteria frozen before held-out evaluation; 04:07:02 UTC |
| 3.4 | Evaluate the frozen test split and decide supported use | Held-out predictions; method table; error/similarity plots; uncertainty; CP3 go/restrict/no-go | 3.3 | 1–2 sessions | Complete: 1,407 held-out predictions; 6/6 gates passed; Restricted Go |
| 4.1 | Prepare three verified chemical comparison panels | Stated substitution pattern, conditions, measured values, descriptor and prediction changes | CP3 and reviewed CP1 pairs | 1–2 sessions | Complete: 3 annotated graph edits; 4 reserved compound predictions |
| 4.2 | Analyse successes/failures and label strength of explanations | Directly supported / plausible / unresolved discussion; CP4 case-study package | 4.1 | 1–2 sessions | Complete: 2/3 forest direction matches; 0/3 rankings authorised |
| 5.1 | Freeze a dated COCONUT source and select 20–50 eligible flavonoids reproducibly | Release/checksum, selection rule/seed, structures, measured-data overlap | CP3 supported use and CP4 | 1 session | Closed via fallback: COCONUT access failed; no release or pilot; 12 existing verified refs audited, 7 selected from 5 frozen pairs |
| 5.2 | Apply the supported method and review applicability | Predictions separated from measured records; nearest training analogues and property-range flags | 5.1 | 1 session | Closed via fallback: structural screen + overlap audit; 0 new predictions, no ranking |
| 5.3 | Review up to five measurement proposals, or record no supported candidates | Evidence-linked proposal table, availability status if checked, CP5 decision | 5.2 | 1–2 sessions | Complete: 5 evidence-led proposals; availability not checked; no experiments |
| 6.1 | Assemble the report, figures and proposed controlled-solubility experiment | Concise findings with source links; facilities-dependent validation proposal | CP4 and CP5 decision | 1–2 sessions | Complete: 9-page LaTeX report, evidence-linked figures/tables and proposed validation protocol |
| 6.2 | Reproduce the workflow and prepare Melinda handoff | Reproduction log; final ledger; five-minute explanation and limitations | 6.1 | 1 session | Complete: 121/121 tests, 11/11 checks, all final PDF pages reviewed; local handoff |

## Step 1.1 completion evidence

This section describes the historical baseline. Its frozen audit and report are saved under `reports/checkpoints/step_1_1_evidence_audit.*` and `reports/checkpoints/CP1_step_1_1.md`. The current intake has since been populated by step 1.2.

- `docs/STUDY_PROTOCOL.md` and `config/study_protocol.json`: research question, target representation, provisional inclusion rules, decision points, seed and explicit freeze status.
- `data/curation/sources.csv`: four source records with access status and checked date. A registered source is not a downloaded or extracted dataset.
- `data/curation/measurements.csv`: header-only intake table; zero experimental values entered.
- `docs/EVIDENCE_GUIDE.md` and `docs/SOURCE_AUDIT.md`: entry rules, unit conventions, source-access findings and next retrieval actions.
- `ai_pharma/`: standard-library audit command; checks references, record shape, numerical validity, conditions, conversion and optional local source checksums.
- `tests/test_evidence.py`: synthetic regression checks for conversions, malformed inputs, traceability, and conservative review eligibility. Synthetic values remain outside the research data.
- `reports/evidence_audit.md` / `.json`: generated audit with input checksums and zero-data status.
- `reports/checkpoints/CP1_progress.md`: locally prepared progress update for Melinda; not sent.

**Historical verification:** 33 tests passed; the initial audit reported four registered sources, zero measurements and no input errors. The completed baseline run is recorded in `reports/checkpoints/CP1_step_1_1.md`. Current validation is described below.

**Limits:** structure parsing, automated matched-pair detection, duplicate chemistry, model training, and experimental comparability review are not implemented in step 1.1. The checker uses entered human-review flags, not independent chemical verification.

## Step 1.2 completion evidence

Historical step 1.2 state: the frozen report/audits are `reports/checkpoints/CP1_step_1_2.md` and `step_1_2_*`. Step 1.3 adds a separate review overlay; the numerical source transcription remains unchanged.

- `docs/LITERATURE_REVIEW_STEP_1_2.md`: five core full-text papers reviewed, methods/limitations, exact numerical locations and additional source exclusions.
- `data/literature/pilot_extraction.json` → `data/curation/measurements.csv`: 15 original condition-specific records, 10 provisional compound IDs. Three contextual flavonoids are not counted as ten condition-matched aglycones.
- `data/raw/source_manifest.json`: eight locally cached original PDF/XML files, pinned by URL, byte count and SHA-256. Full-text cache is excluded from Git.
- `ai_pharma/literature.py`: deterministic CSV rebuild/check, optional source retrieval with fixed hashes, and source-cell verification. Eleven XML cells are checked automatically; four Ng et al. records were checked visually in PDF pp.3 and 5.
- `ai_pharma/evidence.py`: retains original `ng/mL` and other mass-concentration records while deferring molar conversion when the mass basis is unknown. Missing mass does not hide invalid concentrations.
- `reports/literature_verification.json` and current `reports/evidence_audit.*`: verified counts, source hashes and unresolved review flags.
- `reports/checkpoints/CP1_progress.md`: latest local progress report; not sent to Melinda.

**Verification:** 43 tests passed. `python -m ai_pharma.literature verify --require-snapshots` checked all eight source hashes, matched all 15 CSV rows to the reviewed transcription, and verified 11 original XML cells. `python -m ai_pharma audit` reported 11 registered sources, 15 measurements / 10 compound IDs, four arithmetic molar conversions and zero input errors. All scientific/structure flags remain pending, so `--require-reviewed` still deliberately fails.

**Material limits for 1.3:** uncertain degradation/solid forms, unstated Ng solubility pH, the morin temperature conflict, hydrate/calibration mass bases, and four unspecified-endpoint control records. No matched O-methylation pair or kaempferol/quercetin comparison has been established. Do not pool studies or train on this pilot as a general dataset.

## Step 1.3 and CP1 completion evidence

- `reports/checkpoints/CP1_report.md`: completed scientific review and explicit **narrow** decision, with the three descriptive ratios and material limits.
- `config/study_protocol.json` / `docs/STUDY_PROTOCOL.md`: protocol v1.0 freezes the narrowed question; O-methylation and the unmeasured kaempferol/quercetin pair remain deferred.
- `data/structures/pubchem_manifest.json` and `pubchem/*.json`: twelve dated minimal reference-property responses with byte hashes. `identity_review.json` documents source identities and experimental/batch limitations.
- `data/structures/verified_structures.json` and `data/curation/compound_registry.csv`: molecular reference graphs checked for formula, stereochemical InChIKey and substituent counts. Ten pilot compounds plus two unmeasured references; no experimental solid-form certification.
- `data/curation/measurement_reviews.json`: all 15 records assessed independently of the unchanged numerical transcription. Four source-reviewed NG records are restricted to descriptive use; eleven are excluded from primary comparisons. Original values, units and conditions are not overwritten.
- `data/curation/comparison_review.csv` / `pair_review.json`: five prospective pairs reviewed. Exact one-step graph edits verified; three same-source OH comparisons retained descriptively, one cross-source O-methylation comparison blocked, one pair blocked for missing measurements.
- `reports/figures/CP1_hydroxylation_comparisons.png` / `.svg`: annotated structures; added OH groups highlighted, visually inspected.
- `data/curation/cp1_decision.json` and `case_study_holdout.csv`: explicit scope decision and four compounds reserved from model development if used as external descriptive cases. Full identity/source-overlap audit still required later.
- `ai_pharma/review.py`, `tests/test_review.py` and `docs/STRUCTURE_REVIEW_STEP_1_3.md`: reproducible structure/pair checks, safeguards against unsupported ratios, and the optional pinned RDKit dependency.

**Verification:** 57 tests passed; `python -m ai_pharma.review check` matches the generated data; all 12 reference snapshot hashes and graphs pass. The source/transcription checks still reconcile 15 rows, 11 XML cells and four documented PDF transcriptions. The evidence audit has no input errors; zero rows pass its strict primary-comparison completeness guard. That does not prevent CP1 completing through its documented narrower-scope route.

**At CP1 completion:** the next action was step 2.1, now completed below. Do not infer model readiness from CP1 completion, use unverified parent masses for hydrate data, or call the descriptive ratios causal substituent effects.

## Step 2.1 completion evidence

- `data/raw/aqsoldb_manifest.json` and `data/raw/aqsoldb/`: fixed author repository revision `8e02b548fd9a78778ff89a5aa9a460d1a289cc3a` (18 April 2020), retrieved 4 November 2026. Eighteen artifacts verified by SHA-256; fourteen author files additionally match their Git blob IDs. No Harvard file-equivalence claim is made.
- `THIRD_PARTY_NOTICES.md`: dataset CC0-1.0 verified in the authors' data licence and DOI registration metadata; original MIT code/documentation notice retained. Full article XML remains in the ignored paper cache.
- `config/dataset_audit_policy.json`: explicit provisional G1/G5, neutral connected organic scope; exclusions for model-assisted G2/G3, discordant G4, invalid/unsupported identities, and reserved cases. No modelling dataset is approved.
- `ai_pharma/dataset.py` / `tests/test_dataset.py`: reproducible source/schema/group/identity audit with no upstream code execution or model fitting.
- `reports/aqsoldb_audit.md` / `.json`: all 9,982 labels/structures link to their selected prepared-source row. Nine source tables contain 19,795 rows versus the paper's 19,796; B is 4,650 here versus 4,651 in Table 1.
- `data/curation/aqsoldb_row_audit.csv`: all original IDs and logS labels, prepared-source locations/memberships, structure diagnostics and row-level exclusions. `aqsoldb_candidate_ids.csv` selects 7,235 IDs for further curation (6,674 G1; 561 G5), not training.
- `docs/DATASET_AUDIT_STEP_2_1.md` and `reports/checkpoints/CP2_progress.md`: interpretation, limitations and next work for Melinda; report not sent.

**Verification:** 78 tests passed. The dataset build/check verifies source bytes and regenerates the audit and candidate list. Original pilot numerical transcriptions and protocol v1.0 are unchanged. Two SMILES are unparseable, six parsed/supplied identifiers disagree, and luteolin C-2398 is withheld as a known case overlap. Full duplicate/identity-variant/source independence review remains for 2.3.

**Offline reproduction:** `reports/reproduction_step_2_1.json` records the isolated export of implementation commit `94d7a3656146bf0dda63102ee851361404c8d7ef`. All 78 tests, the dataset/molecular checks, the transcription rebuild, and saved input hashes passed without network access or the ignored original-paper cache.

**Material limit:** the curated export has no record-level endpoint, solvent, pH, temperature, method or solid-form columns. There are zero verified condition-matched primary records and zero approved model-ready rows at this stage. The candidate pool supports proceeding to 2.2, not silently treating mixed labels as intrinsic equilibrium solubility.

**Next:** step 2.3. Group duplicate and stereoisomeric structures, audit full case-study and cross-source overlap, and decide whether a broad ML benchmark is scientifically supportable.

## Step 2.2 completion evidence

- `config/standardisation_policy.json`: standardisation pipeline specification (`Cleanup`, `Normalizer`, stereochemistry assignment), neutral organic scope, unknown condition preservation, and explicit mass-basis note.
- `ai_pharma/curation.py`: deterministic standardisation, concentration conversion, stereoisomer grouping, and audit report generation.
- `tests/test_curation.py`: 12 comprehensive unit tests covering neutral parent transformations, zwitterion normalisation, arithmetic concentration conversions, stereoisomer collisions, and unknown condition preservation.
- `data/curation/aqsoldb_standardised.csv`: 7,235 candidate records successfully standardised. Contains original vs standardised structures, InChIKeys, calculated properties ($M_w$, formula, heavy atom count), converted molar/mass concentrations, replicate types, and stereoisomer group IDs.
- `data/curation/standardisation_exclusions.csv`: zero candidate exclusions.
- `reports/standardisation_audit.md` / `.json`: generated audit report detailing 7,235 standardised rows, 7,034 unique connectivity cores, 183 stereoisomer collision groups (384 rows), 2 zwitterion neutralisations (`B-1228`, `B-4603`), and replicate classification.
- `docs/STRUCTURE_STANDARDIZATION_STEP_2_2.md` and `reports/checkpoints/CP2_progress.md`: comprehensive technical documentation, scientific boundaries, and progress update.

**Verification:** 90 tests passed. `python -m ai_pharma.curation check` validates all generated files against the reproducible pipeline. All six primary condition fields remain explicitly `unknown`. Zero model-ready rows approved.

**Material limit:** Converted molar and mass concentrations are heterogeneous literature saturation values, not certified intrinsic equilibrium solubilities. Mass concentrations rely on the calculated neutral parent molecular weight because solid-state stoichiometry and calibration bases are unrecorded.

**Next:** step 3.1. Compute fixed physicochemical descriptors and generate frozen grouped development/test splits based on Bemis-Murcko scaffolds and connectivity cores.

## Step 2.3 and CP2 completion evidence

- `reports/checkpoints/CP2_report.md`: completed Checkpoint 2 report with explicit **Restricted Go** decision for empirical room-temperature saturation benchmark modeling.
- `config/grouping_policy.json`: grouping policy specification, Bemis-Murcko framework rules, stereoisomer variance parameters, and decision criteria.
- `ai_pharma/grouping.py`: reproducible pipeline for scaffold decomposition, 2D connectivity clustering, stereoisomer label divergence analysis, and exposure register generation.
- `tests/test_grouping.py`: 3 synthetic unit tests covering scaffold extraction, stereoisomer label deltas, and case-study exposure detection.
- `data/curation/aqsoldb_grouped.csv`: 7,235 standardised records enriched with canonical Bemis-Murcko scaffolds (`SCAFFOLD_0001` .. `_1610` + `SCAFFOLD_ACYCLIC`), connectivity cores (`CONN_CORE_0001` .. `_7034`), stereoisomer collision tags, and intra-group label ranges.
- `data/curation/case_study_exposure_register.csv`: complete exposure ledger across all 12 pilot compounds, verifying that all 4 primary case-study holdout compounds (`apigenin`, `baicalein`, `chrysin`, `luteolin`) are 100% unexposed and independent from development candidates.
- `reports/duplicate_grouping_audit.md` / `.json`: detailed audit of duplicate groups, 183 stereoisomer collision groups (mean $|\Delta \log S| = 0.2004$, max 2.40), scaffold distribution, and exposure statuses.
- `docs/DUPLICATE_GROUPING_AND_OVERLAP_STEP_2_3.md`: comprehensive technical and scientific documentation of Step 2.3 and CP2 completion.

**Verification:** 93 unit tests passed on Python 3.14.6. `python -m ai_pharma.grouping check` validates all generated files against the reproducible pipeline. All six primary condition fields remain explicitly `unknown`. Zero model-ready broad records approved.

**At CP2 completion:** The next milestone is Checkpoint 3 (Step 3.1). Any subsequent model benchmark must strictly evaluate empirical reported saturation concentrations under grouped scaffold/connectivity evaluation, not intrinsic equilibrium solubility.

## Step 3.1 completion evidence

- `config/model_split_policy.json`: dated CP2 Restricted Go addendum, fixed descriptor definitions and label-blind grouped split rules. Historical frozen CP1 protocol unchanged.
- `ai_pharma/model_split.py` / `tests/test_model_split.py`: deterministic RDKit features, transitive scaffold/connectivity grouping, frozen split checks, and nearest-training fingerprint audit.
- `data/modeling/features.csv` / `splits.csv`: 7,235 rows, nine features, 3,262 split groups; 5,828 development (1,360 + 4 x 1,117) and 1,407 test. No connectivity or nonempty cyclic-scaffold overlap across partitions.
- `data/modeling/nearest_training.csv` / `case_similarity.csv`: test median Tanimoto 0.50, 69/1,407 >=0.85, including 39 fingerprint-identical neighbours; zero reserved-case connectivity matches, similarities 0.420-0.714. A fingerprint match is not necessarily identity.
- `reports/model_split_audit.json`, `docs/MODEL_PREPARATION_STEP_3_1.md`, and `reports/checkpoints/CP3_progress.md`: hashes, counts, methods, verification and local progress briefing.

**Verification:** 104/104 unit tests passed (Python 3.14.6, RDKit 2026.3.6); grouping check and exact step 3.1 output regeneration passed. No model fitted and no test-label analysis performed. Original measurements unchanged.

**Limits:** acyclic molecules use connectivity grouping; largest benzene-scaffold group is confined to one development fold. Test data exclude that scaffold and are not fully analogue-independent. All six experimental condition fields remain unknown; model inputs are ready only for the restricted empirical benchmark. Numerical performance/acceptance criteria are still open.

**Next:** step 3.2, grouped development-only baseline, scaled ridge, and random forest, with no test results opened.

## Step 3.2-3.4 and CP3 completion evidence

- `config/model_training_policy.json` and `ai_pharma/benchmark.py`: identical grouped splits, training-only median, within-fold scaled ridge, fixed 200-tree RF; no label-informed split or hyperparameter tuning.
- `data/modeling/development_predictions.csv` and `reports/development_metrics.json`: 5,828 OOF predictions per method; median/ridge/RF MAE 1.705/0.978/0.789; selected RF using development only.
- `config/model_evaluation_criteria.json`: frozen 2026-12-03 04:07:02 UTC before test evaluation, development hashes, operational applicability and six gates; OOF q90 1.660 and pair abstention threshold 3.319 log units.
- `data/modeling/test_predictions.csv`, `reports/test_metrics.json`, `reports/figures/CP3_test_diagnostics.png`: 1,407 held-out predictions per method; test MAE 2.198/1.084/0.810; 63.2% RF improvement over baseline; eligible test 760, MAE 0.780, residual coverage 89.34%; six of six gates passed. Excluding fingerprint-identical neighbours RF MAE 0.812; excluding similarity >=0.85 MAE 0.815.
- `reports/checkpoints/CP3_report.md`: Restricted Go only for coarse empirical estimates; pair ranking not authorised. No intrinsic-equilibrium claim.

## Step 4.1-4.2 and CP4 completion evidence

- `data/modeling/case_predictions.csv`, `data/modeling/case_comparisons.csv`, `reports/case_study_analysis.json`: separate predictions for four reserved flavonoids; three exact graph edits rechecked; reported ratios and prediction deltas preserved separately.
- `reports/figures/CP4_case_panels.png` and `reports/checkpoints/CP4_report.md`: annotated measured/model contrasts, chemical hypotheses explicitly unverified, 2/3 forest direction agreements, 0/3 confident rankings. Apigenin and baicalein are descriptor-identical; both predicted -4.132 despite distinct reported concentrations. Baicalein similarity 0.420 fails screen, all pair margins fail.
- `ai_pharma/benchmark_figures.py`, `tests/test_benchmark.py`, `requirements-modeling.txt`, `docs/MODEL_BENCHMARK_CP3_CP4.md`: reproducible implementation and dependency manifest.

**Verification:** 116/116 tests passed; prior CP1 review matches original outputs; benchmark check regenerated development, test and case outputs exactly; both figures regenerated and visually inspected. All original experimental measurements unchanged. No new experiments or external scientific approval.

**Next:** CP5 evidence-led candidate selection and measurement proposals only; CP3 supports restricted coarse empirical estimates but CP4 shows insufficient position-sensitive predictive reliability. Do not present a model-ranked list.

## Step 5.1-5.3 and CP5 closure (No-Go fallback)

- `config/candidate_proposal_policy.json` records no-go for prospective model ranking, public COCONUT source/access notes, and deterministic evidence-led selection from the five reviewed exact-edit pairs. Official documentation located; local API retrieval failed DNS (11001). No COCONUT release or 20-50-compound pilot was obtained; no source membership or checksum fabricated.
- `ai_pharma/candidate_proposals.py`, `tests/test_candidate_proposals.py`, `data/modeling/candidate_reference_audit.csv`, `data/modeling/measurement_proposals.csv`: 12 verified reference structures audited; 7 selected; 6/7 structural-screen pass; quercetin development overlap; 5 proposals; no new predictions or ranks.
- `reports/candidate_proposal_audit.json` / `reports/checkpoints/CP5_report.md`: reproducible exact-output check and explicit no-go fallback. Availability not checked; no virtual compounds or lab work.
- `docs/PROPOSED_CONTROLLED_SOLUBILITY.md`: facilities-dependent experimental design, endpoint/stability/solid-form and uncertainty safeguards. All proposed, not performed.

## Step 6.1-6.2 and CP6 completion

- `reports/final/Flavonoid_Solubility_Final_Report.pdf`: nine A4 pages, actual XeTeX/Tectonic compilation, SHA-256 `d6d0af73b4681b36e3b30c6333fcb4f1c71f892048bd0d160f7e67cc938a4af4`. Source `main.tex`, `references.tex`, figure copies and portable source ZIP alongside.
- `reports/final/QA.md`: skill checker zero errors/warnings; all nine final pages individually reviewed; final TeX log checked. `reports/final/Melinda_5min_briefing.md`: local briefing, not sent.
- `ai_pharma/reproduce_final.py` / `reports/reproduction_final.json`: 121/121 tests (zero skips), 11/11 commands passed from saved inputs, including strict original-source snapshot verification, all curation/split and model/case/figure checks, CP5 audit.
- `reports/checkpoints/CP6_report.md`: final closure and evidence-linked handoff. Computational work complete through permitted no-go fallback. No laboratory experiment, prospective ranking, COCONUT acquisition, purchase or external approval.

## Reporting and verification routine

**Previous progress verification — 12 November 2026:** CP1/CP2 outputs were checked again without advancing any implementation step. All 93 tests passed; molecular review, preserved transcription, required original-source snapshots, dataset provenance, standardisation and grouping checks passed using the documented workspace interpreter. CP3 remains not started, with step 3.1 next. See `reports/checkpoints/progress_review_2026_11_12.md` for actual checks and reporting caveats, including the limits of the holdout independence flag and the still-conditional wording in the frozen CP1 protocol. A local draft for Melinda is saved at `reports/checkpoints/melinda_progress_email_2026_11_12.md`; it has not been sent.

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
| 2026-11-04 | Complete step 1.2; next is 1.3 | Five core full texts; 15 records / 10 provisional compound IDs; structure/comparability review remains open |
| 2026-11-04 | Preserve mass measurements without inventing molar labels; add ng/mL support | Original acacetin units and unverified hydrate/calibration mass bases encountered in primary sources |
| 2026-11-04 | Prepare a new private GitHub repository; exclude original full-text cache | User explicitly requested pushing project progress; existing authentication used; numerical transcriptions and source manifests are versioned |
| 2026-11-04 | Created private repository nbach-hoang/ai-pharma | GitHub identity and private visibility verified; see README for repository link |
| 2026-11-04 | Complete step 1.3 and CP1 with a narrow decision; freeze protocol v1.0 | Three exact OH graph comparisons support descriptions of reported within-source concentrations; no validated equilibrium pairs or matched O-methylation result |
| 2026-11-04 | Keep reference structures separate from experimental solid/mass basis | S-naringenin reference matched to the paper; parent graph for morin hydrate does not resolve water stoichiometry; no raw numerical fields changed |
| 2026-11-04 | Complete 2.1 using the fixed author AqSolDB snapshot; proceed to 2.2 with provisional intake only | Harvard file route blocked; author revision and CC0 data licence verified; all 9,982 prepared-source links match; 7,235 IDs retained for curation, zero model-ready rows |
| 2026-11-04 | Exclude model-assisted G2/G3, discordant G4, unsupported structures/scope and known case overlap from intake | Preserve metadata limitations, two invalid SMILES, six identifier disagreements, and one-row publication/snapshot discrepancy; no repairs or model fitting |
| 2026-11-11 | Complete step 2.2; standardise 7,235 candidates and track stereoisomer groups | RDKit Cleanup/Normalizer and stereochemistry assignment applied; 7,034 connectivity cores; 183 stereoisomer collision groups (384 rows); exact conversions; conditions remain unknown; zero model-ready rows |
| 2026-11-11 | Complete step 2.3 and close CP2 with Restricted Go decision | Grouped 7,235 compounds into 1,610 Bemis-Murcko scaffolds and 7,034 connectivity cores; stereoisomer delta analysis (mean 0.2004); 4/4 case-study holdouts verified 100% unexposed; empirical saturation benchmark scope adopted for CP3 |
| 2026-12-03 | Complete step 3.1 and freeze label-blind feature/split policy | 7,235 features; 5,828 development / 1,407 test; 0 shared connectivity or cyclic scaffolds; residual analogue similarity reported; no model fitting or test-label evaluation |
| 2026-12-03 | Complete CP3 (3.2-3.4) and CP4 (4.1-4.2) | Criteria frozen before test; RF MAE 0.810, 6/6 gates passed, 3 descriptive comparisons and 0 authorised rankings; no new experiment |
| 2026-12-03 | Close CP5 through no-go fallback and complete CP6 | 12 references audited, 7 selected, 5 proposals, 0 new predictions; COCONUT unacquired; 121 tests and 11 checks passed; compiled and inspected final nine-page report |
