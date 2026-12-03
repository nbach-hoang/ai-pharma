# Project progress review — 12 November 2026

Reviewed at the user's request before preparing a local email to Melinda. No email was sent, no new implementation milestone was completed, and checkpoint statuses are unchanged.

## Verified current state

The active project is flavonoid aqueous solubility; the retained DPP-4 proposal is outside the active work. The implementation baseline is commit `a47e36b` (11 November 2026). The working tree was clean before this review.

| Area | Actual output and status |
| --- | --- |
| CP1, steps 1.1–1.3 | Complete through a narrow decision: five core papers reviewed; 15 condition-specific measurements / 10 measured compound IDs; 12 reference graphs checked; three descriptive hydroxylation comparisons; zero validated equilibrium pairs. |
| CP2, steps 2.1–2.3 | Complete with Restricted Go for an empirical reported-saturation benchmark: 9,982 AqSolDB author-snapshot rows audited; 7,235 records selected, standardised and grouped; 7,034 connectivity cores, 1,610 cyclic scaffolds and 1,753 acyclic records. |
| Case-study exclusion | Apigenin, baicalein, chrysin and luteolin have no identity/connectivity matches in the retained candidate pool. Luteolin's raw AqSolDB entry was excluded. This does not demonstrate absence of similar analogues or complete experimental-source independence. |
| CP3 | Not started. Fixed descriptor specification, frozen development/test assignments and cross-split similarity audit are next (3.1). Some basic properties already exist in the curation table; these are not a completed CP3 feature/split package. |
| CP4–CP6 | Not started. No fitted models, held-out predictive results, candidate ranking or new experiments are recorded. Zero broad records are approved as model-ready at this stage. |

## Checks reproduced in this review

Used the documented workspace interpreter, `D:\Researches\PythonProject\.venv\Scripts\python.exe`. The unqualified Windows `python` alias could not run; the documented interpreter worked without changing the environment.

| Command (using that interpreter) | Observed result |
| --- | --- |
| `-m unittest discover -s tests` | 93 tests passed; none skipped. |
| `-m ai_pharma.review check` | Saved outputs match: 12 reference graphs, 15 assessments, five reviewed pairs, three restricted descriptive pairs, zero primary equilibrium pairs. |
| `-m ai_pharma.literature build --check` | Pilot CSV matches preserved transcription. |
| `-m ai_pharma.literature verify --require-snapshots` | Passed required snapshot checks; 15 rows / 10 compound IDs; 11 XML source cells verified, zero XML checks unavailable; four previously visually reviewed PDF records remain documented. No fresh visual PDF review was performed. |
| `-m ai_pharma.dataset check` | Saved audit matches: 9,982 curated rows, 19,795 prepared-source rows, 9,982 provenance matches, 7,235 candidates and zero model-ready rows. |
| `-m ai_pharma.curation check` | Saved standardisation outputs match: 7,235 records, 7,034 connectivity cores, 183 stereoisomer groups / 384 rows, zero model-ready rows. |
| `-m ai_pharma.grouping check` | Saved grouped data, exposure register, audit and CP2 report match the pipeline; Restricted Go decision reproduced. |

These checks establish software/output consistency and the stated source-transcription checks. They do not constitute new experimental validation or independent scientific approval.

## Scientific and reporting limits to carry forward

- The three OH comparisons describe reported within-study concentrations. Missing conditions, degradation and solid-form uncertainties prevent controlled equilibrium or causal substituent-effect conclusions. O-methylation remains deferred.
- All six broad-data condition fields remain unknown. The CP2 phrase “room-temperature” describes the intended empirical benchmark framing, not verified per-record temperatures. Converted mass concentrations use neutral-parent molecular weights, not established experimental solid forms.
- The exposure register's `independence_verified` flag is based on identity/connectivity exclusion. Similarity and broader source-independence claims require additional review; avoid repeating “100% independent” as an unrestricted scientific conclusion.
- The frozen CP1 protocol still describes modelling as conditional on CP2, whereas the CP2 report and grouping policy record Restricted Go. Before CP3 analysis, reconcile the dated modelling status and explicitly carry forward the empirical endpoint. No protocol or scientific decision was silently revised during this progress review.

## Next action and local briefing

Next implementation remains step 3.1: finalise descriptors, freeze grouped development/test assignments and audit cross-split similarity. Then compare a training-median baseline, ridge regression and random forest on development folds; freeze numerical acceptance/applicability rules before test evaluation. Candidate prioritisation remains conditional on predictive reliability.

The local email draft is [melinda_progress_email_2026_11_12.md](melinda_progress_email_2026_11_12.md). It requests Melinda's feedback on the restricted scope without assuming approval or promising an unsupported completion date.

Primary records consulted: `CHECKPOINT_PLAN.md`, `docs/STUDY_PROTOCOL.md`, `config/study_protocol.json`, `config/grouping_policy.json`, `reports/checkpoints/CP1_report.md`, `reports/checkpoints/CP2_report.md`, `reports/standardisation_audit.json`, `reports/duplicate_grouping_audit.json`, and `data/curation/case_study_exposure_register.csv`.
