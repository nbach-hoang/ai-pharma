# AI pharma: flavonoid solubility

[Private GitHub repository](https://github.com/nbach-hoang/ai-pharma)

Study three within-source hydroxylation comparisons using reported flavonoid saturation concentrations. Any later model benchmark depends on a separate dataset audit. O-methylation is deferred until comparable primary measurements are available.

**Start here:** [checkpoint and implementation plan](CHECKPOINT_PLAN.md). This is the saved reference for progress, clarification, and verification.

Current state: **CP1 complete with a narrower scope; CP2 complete with a Restricted Go decision; CP3 ready to start.** The original pilot remains 15 assessed measurements / 10 compounds. The broad AqSolDB author snapshot contains 9,982 records, with 7,235 selected, standardised, and grouped into 7,034 connectivity cores and 1,610 Bemis-Murcko scaffolds with zero approved model-ready records. No model has been trained. **Next: step 3.1, compute fixed descriptors and save grouped cross-validation split assignments.**

## Project references

- [Study protocol](docs/STUDY_PROTOCOL.md) and [machine-readable protocol](config/study_protocol.json)
- [Evidence entry guide](docs/EVIDENCE_GUIDE.md)
- [Initial source-access audit](docs/SOURCE_AUDIT.md)
- [Step 1.2 literature review](docs/LITERATURE_REVIEW_STEP_1_2.md) and [source verification record](reports/literature_verification.json)
- [Completed CP1 report](reports/checkpoints/CP1_report.md), [structure/comparison review](docs/STRUCTURE_REVIEW_STEP_1_3.md), and [annotated structures](reports/figures/CP1_hydroxylation_comparisons.png)
- [Step 2.1 dataset audit](reports/aqsoldb_audit.md), [acquisition/selection details](docs/DATASET_AUDIT_STEP_2_1.md), and [third-party notices](THIRD_PARTY_NOTICES.md)
- [Step 2.2 standardisation audit](reports/standardisation_audit.md), [standardisation methodology](docs/STRUCTURE_STANDARDIZATION_STEP_2_2.md), and [clean standardised table](data/curation/aqsoldb_standardised.csv)
- [Step 2.3 duplicate & stereoisomer audit](reports/duplicate_grouping_audit.md), [methodology note](docs/DUPLICATE_GROUPING_AND_OVERLAP_STEP_2_3.md), [case-study exposure register](data/curation/case_study_exposure_register.csv), and [completed CP2 report](reports/checkpoints/CP2_report.md)
- [Original chemistry rationale](CHEMISTRY_PROJECT_PLAN.md)

## Run the first implementation

The first step uses only the Python standard library, requires Python 3.10 or later, and makes no network requests. Run commands from this project folder.

```powershell
python -m ai_pharma audit
python -m unittest discover -s tests -v
```

If `python` opens the Windows Store or cannot run, the existing workspace interpreter used for verification is:

```powershell
& 'D:\Researches\PythonProject\.venv\Scripts\python.exe' -m ai_pharma audit
& 'D:\Researches\PythonProject\.venv\Scripts\python.exe' -m unittest discover -s tests -v
```

The audit reads the protocol and the CSV files in `data/curation/`, prints counts, and writes `reports/evidence_audit.md` and `reports/evidence_audit.json`. It records input checksums and the Python version. It does not alter the evidence tables.

Rebuild/check the reviewed transcription and audit the original sources:

```powershell
python -m ai_pharma.literature build --check
python -m ai_pharma.literature snapshots --fetch
python -m ai_pharma.literature verify --require-snapshots
```

The original paper cache is excluded from Git. A fresh checkout can run `build --check` and the test suite without downloading papers. The strict source check requires the pinned original files; retrieval refuses changed bytes. `verify` without `--require-snapshots` explicitly reports unavailable source checks and must not be presented as original-source verification.

Once scientifically reviewed measurements are expected, use:

```powershell
python -m ai_pharma audit --require-reviewed
```

The evidence-audit exit codes are `0` = no structural/numerical errors, `1` = evidence errors or no review-ready measurements when required, `2` = input/configuration failure. `--require-reviewed` still fails intentionally: the required conditions/forms or mass bases remain unresolved after review. CP1 completed through a narrower-scope decision, not by declaring these records fully comparable. Mass-to-molar conversion remains withheld when the experimental mass basis is unverified.

## Molecular reference and pair review

```powershell
python -m pip install -r requirements-chemistry.txt
python -m ai_pharma.review check
```

This optional stage uses pinned RDKit 2026.3.6 and the committed PubChem property snapshots. The workspace already had that version installed. `python -m ai_pharma.review build` regenerates the molecular registry, pair tables and annotated figures, and applies the separate scientific-review overlay when rebuilding the working CSV. Original numerical transcriptions remain unchanged. Reference molecular identities do not certify the experimental solid form or hydrate/calibration mass basis. Core evidence/transcription commands still use only the standard library; molecular tests are explicitly skipped if RDKit is absent.

## Broad dataset audit

```powershell
python -m ai_pharma.dataset build
python -m ai_pharma.dataset check
```

This stage uses the pinned RDKit dependency above. The committed CC0 data snapshot and source notices support offline reproduction. The audit verifies original file hashes and source links, reports missing conditions and structure/label issues, and writes a provisional intake ID list. It does not standardise or repair raw structures, approve uniform intrinsic-solubility labels, or fit a model. See the dataset report for the distinction between 7,235 candidates and zero model-ready records.

## Structure standardisation and curation

```powershell
python -m ai_pharma.curation build
python -m ai_pharma.curation check
```

This step standardises all 7,235 candidate structures using RDKit `Cleanup` and `Normalize`, assigns stereochemistry, indexes 183 stereoisomer collision groups across 7,034 connectivity cores, and computes exact molarity and neutral-parent mass concentrations. Missing experimental conditions remain explicitly `unknown`, and no model fitting is authorized.

## Duplicate grouping and overlap audit

```powershell
python -m ai_pharma.grouping build
python -m ai_pharma.grouping check
```

This step decomposes all candidate compounds into Bemis-Murcko scaffolds (1,610 cyclic scaffolds + acyclic class) and 2D connectivity cores (7,034 cores), analyzes stereoisomer label divergences, verifies that all 4 external case-study holdout compounds remain 100% unexposed from development candidates, and completes Checkpoint 2 with a Restricted Go decision for empirical room-temperature saturation modeling.

## Layout

| Location | Purpose |
| --- | --- |
| `CHECKPOINT_PLAN.md` | Checkpoints, ordered steps, completion evidence, and next action |
| `config/` and `docs/` | Versioned study decisions and evidence instructions |
| `data/raw/` | Immutable dataset snapshot/manifests and the ignored original-paper cache |
| `data/curation/` | Source registry and original measurement records |
| `data/literature/` | Reviewed numerical transcription used to rebuild the pilot CSV |
| `ai_pharma/` | Evidence validation, unit conversion, and audit command |
| `tests/` | Scientific data-handling checks using synthetic fixtures |
| `reports/` | Generated evidence audits and local updates for Melinda |

The earlier DPP-4 proposal is retained in `PROJECT_PLAN.md`; it is outside the active implementation.
