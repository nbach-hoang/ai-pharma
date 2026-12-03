# CP3–CP4 methodology and reproduction

Requires Python 3.14.6 and requirements-modeling.txt (pinned RDKit, NumPy, scikit-learn, matplotlib). Run from repository root.

## Original staged execution

1. `python -m ai_pharma.model_split check` — verify fixed structural features/splits.
2. `python -m ai_pharma.benchmark development` — run development-only grouped CV. Each validation fold is excluded from fitting/scaling; test numerical labels are not parsed.
3. `python -m ai_pharma.benchmark freeze` — executed once, after development; fixes model selection, acceptance, structural screen and OOF residual scale, with SHA-256 input hashes. Refuses to refreeze once test output exists.
4. `python -m ai_pharma.benchmark test` — validates frozen hashes, fits on development only, evaluates held-out labels. Later choice of method based on test scores is prohibited.
5. `python -m ai_pharma.benchmark cases` — refit on development, compute descriptors and exploratory predictions for four identity-excluded compounds, verify exact graph edits and calculate differences from unchanged reported measurements.
6. `python -m ai_pharma.benchmark_figures build` — render figures.

## Reproduce current outputs

```powershell
python -m unittest discover -s tests
python -m ai_pharma.review check
python -m ai_pharma.benchmark check
python -m ai_pharma.benchmark_figures check
```

The benchmark check refits all models and reproduces saved predictions, metrics and case analysis byte-for-byte in the documented environment. The criteria remain frozen; do not delete them or re-run freeze. Models are reproducible from versioned inputs and settings rather than unsafe serialized pickle binaries. Figure generation uses a project-local matplotlib cache in tmp/.

## Scientific boundaries

The original CP1 protocol is frozen. CP2 Restricted Go was reconciled through the step-3.1 addendum; the development/test and later case rules here do not redefine the experimental endpoint. Reported AqSolDB labels have heterogeneous conditions; no record-level pH, method, solid form or individual temperature verification is available. No experimental uncertainty or therapeutic claim is inferred from model performance. The held-out test was opened only after the dated criteria file existed, and the four reserved case-study labels never entered model fitting. An existing raw-table label is not a model input; features are structure-only and no prediction is written to the measurement table.

The observed results restrict the forest to coarse empirical estimates within the operational applicability screen. Pair ranking is not authorised even though all six broad benchmark gates passed. The CP4 report details representation degeneracy and all three abstentions. Software checks are not scientific or external review.
