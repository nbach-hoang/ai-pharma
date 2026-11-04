# AI pharma: flavonoid solubility

[Private GitHub repository](https://github.com/nbach-hoang/ai-pharma)

Investigate how hydroxylation and O-methylation relate to measured aqueous solubility of related flavonoids, then evaluate whether simple models reproduce those comparisons.

**Start here:** [checkpoint and implementation plan](CHECKPOINT_PLAN.md). This is the saved reference for progress, clarification, and verification.

Current state: **CP1 in progress; steps 1.1 and 1.2 implemented.** The pilot contains 15 original measurement records covering 10 provisional compound IDs. Structure and chemical-comparison review remain pending; no model has been trained.

## Project references

- [Study protocol](docs/STUDY_PROTOCOL.md) and [machine-readable protocol](config/study_protocol.json)
- [Evidence entry guide](docs/EVIDENCE_GUIDE.md)
- [Initial source-access audit](docs/SOURCE_AUDIT.md)
- [Step 1.2 literature review](docs/LITERATURE_REVIEW_STEP_1_2.md) and [source verification record](reports/literature_verification.json)
- [Latest progress update for Melinda](reports/checkpoints/CP1_progress.md)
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

The evidence-audit exit codes are `0` = no structural/numerical errors, `1` = evidence errors or no review-ready measurements when required, `2` = input/configuration failure. `--require-reviewed` currently fails intentionally: all 15 rows await step 1.3. A successful format/transcription check does **not** certify CP1 completion or experimental comparability. Mass-to-molar conversion remains withheld when the molecular-mass basis is unverified.

## Layout

| Location | Purpose |
| --- | --- |
| `CHECKPOINT_PLAN.md` | Checkpoints, ordered steps, completion evidence, and next action |
| `config/` and `docs/` | Versioned study decisions and evidence instructions |
| `data/raw/` | Future original source files and retrieval manifests |
| `data/curation/` | Source registry and original measurement records |
| `data/literature/` | Reviewed numerical transcription used to rebuild the pilot CSV |
| `ai_pharma/` | Evidence validation, unit conversion, and audit command |
| `tests/` | Scientific data-handling checks using synthetic fixtures |
| `reports/` | Generated evidence audits and local updates for Melinda |

The earlier DPP-4 proposal is retained in `PROJECT_PLAN.md`; it is outside the active implementation.
