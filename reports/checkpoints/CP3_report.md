# Checkpoint 3 report for Melinda — 3 December 2026

**Decision: Restricted Go for coarse empirical saturation estimates only.** Steps 3.1–3.4 are complete. No prospective analogue ranking or intrinsic-equilibrium prediction is authorised. This report is local; it has not been sent.

## Benchmark results

All methods use the same frozen 5,828 development / 1,407 test records and nine descriptors. Development predictions are out-of-fold; the final models are refitted using only development records. Ridge scaling is fitted within each training fold. A 200-tree forest (depth 12, minimum leaf 5, seed 42) is compared without hyperparameter tuning.

| Model | Development MAE | Test MAE | Test RMSE | Test group-macro MAE |
| --- | ---: | ---: | ---: | ---: |
| Training median | 1.705 | 2.198 | 2.791 | 1.876 |
| Ridge | 0.978 | 1.084 | 1.409 | 1.090 |
| Random forest (preselected) | **0.789** | **0.810** | **1.113** | **0.809** |

All errors are log10 mol/L. The forest improves pooled development MAE by 53.7% and held-out MAE by 63.2% relative to the training median. Development fold forest MAEs: 0.697, 0.830, 0.795, 0.820, 0.825. Fold 0 is the benzene-scaffold group; the test set excludes that group.

![Held-out parity and similarity plots](../figures/CP3_test_diagnostics.png)

## Prespecified gates (frozen 04:07:02 UTC, before test evaluation)

| Gate | Required | Observed | Result |
| --- | --- | --- | --- |
| Development MAE improvement | >=10% | 53.7% | Pass |
| Test MAE improvement | >=10% | 63.2% | Pass |
| Structurally eligible development MAE | <=1.0 | 0.760 (2,458 rows) | Pass |
| Structurally eligible test MAE | <=1.0 | 0.780 (760 rows) | Pass |
| Eligible test count | >=100 | 760 | Pass |
| Eligible test residual coverage at development q90 | >=80% | 89.34% | Pass |

Eligibility requires nearest-training Morgan Tanimoto >=0.50 and all nine descriptors within training extrema (760/1,407, 54.0%). This is an operational screen, not a validated chemical domain. The eligible development absolute-residual 90th percentile is 1.660 log units; the frozen pair-abstention heuristic is 3.319 log units. Neither is an experimental error bar nor a guaranteed predictive interval. CP2 label disagreement (stereoisomer group mean range 0.2004, max 2.3997) reinforces that uncertainty is not just model error.

## Leakage, applicability and scope

- Zero shared connectivity or nonempty cyclic scaffold groups; 39 test structures have identical Morgan bit fingerprints to a development structure, not necessarily identical molecular graphs. Excluding these gives forest MAE 0.812 (n=1,368); excluding all 69 neighbours with similarity >=0.85 gives MAE 0.815 (n=1,338). Thus the aggregate improvement is not solely explained by these similar analogues.
- All six experimental condition fields remain unknown in the broad table. The model predicts reported heterogeneous aqueous saturation data, not experimentally controlled intrinsic equilibrium solubility.
- Single-molecule MAE does not establish pairwise ordering. No confident prospective ranking is supported; independent comparable pair validation would be required. CP4 is a descriptive challenge, not a tuning set.

## Evidence and verification

- [Training policy](../../config/model_training_policy.json), [frozen criteria](../../config/model_evaluation_criteria.json), [split audit](../model_split_audit.json).
- [Development metrics](../development_metrics.json), [out-of-fold predictions](../../data/modeling/development_predictions.csv), [test metrics/gates](../test_metrics.json), [held-out predictions](../../data/modeling/test_predictions.csv).
- Input/output hashes checked; exact numerical outputs reproduced with **python -m ai_pharma.benchmark check**; 116/116 tests passed. Both figures generated and checked. See [method](../../docs/MODEL_BENCHMARK_CP3_CP4.md).
- Model versions: Python 3.14.6, NumPy 2.5.2, scikit-learn 1.9.0, RDKit 2026.3.6. No experimental evidence was altered.

**Next:** CP4, already completed separately; predictive prioritisation remains blocked pending validated pairwise evidence.
