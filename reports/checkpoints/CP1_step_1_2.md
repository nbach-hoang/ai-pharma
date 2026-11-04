# CP1 progress update for Melinda

Prepared locally for Ngoc Bach, 4 November 2026. **Not sent to Melinda.**

Project repository: [nbach-hoang/ai-pharma](https://github.com/nbach-hoang/ai-pharma) (private). Publishing project progress does not send this report to Melinda or grant her access.

The study investigates how hydroxylation and O-methylation relate to measured aqueous solubility of related flavonoids, then asks whether simple models reproduce those differences.

**Steps 1.1 and 1.2 are complete; CP1 remains in progress.** Next is structure verification and comparison review (1.3). The [checkpoint plan](../../CHECKPOINT_PLAN.md) remains the scope and verification reference. The [step 1.1 report](CP1_step_1_1.md) preserves the earlier zero-data baseline.

## Work completed in step 1.2

Five core full-text experimental/method papers were reviewed. Four supplied **15 original measurement records covering 10 provisional compound IDs**. Each record retains its original unit, medium, source location and available uncertainty. These include seven aglycones or an aglycone hydrate and three contextual flavonoids, not ten condition-matched aglycones.

The [literature review](../../docs/LITERATURE_REVIEW_STEP_1_2.md) documents methods, exact locations, exclusions and unresolved issues. The [pilot CSV](../../data/curation/measurements.csv) can be rebuilt from the versioned numerical transcription. Eight original PDF/XML files are cached locally with pinned hashes; full papers are excluded from Git.

## Verification

| Check | Result |
| --- | --- |
| Tests | 43 passed on Python 3.14.6 |
| Registered sources | 11: 8 full texts accessible, 2 previews, 1 dataset page access limited |
| Pilot | 15 records / 10 provisional compound IDs |
| Original XML cells | 11 checked against cached source tables |
| Original PDF records | 4 checked visually against Ng et al. pp.3 and 5 |
| Original-file hashes | All 8 matched the manifest |
| Default intake audit | 0 input errors; 66 warnings about unresolved evidence/review issues |
| Molar conversions | 4 arithmetic conversions; 11 mass-concentration records retained without guessed molar labels |
| Scientific/structure approval | 0 records approved; guard requiring reviewed evidence still fails intentionally |
| Models trained / new experiments | 0 / 0 |

The 66 warnings comprise six unverified source licences, 15 pending measurement reviews, 15 pending structure reviews, 15 records with unresolved conditions/forms, 11 deferred mass conversions, and four unspecified-endpoint records. These are disclosed limitations, not accepted training labels.

See the [intake audit](step_1_2_evidence_audit.md), [machine-readable audit](step_1_2_evidence_audit.json), and [source verification record](step_1_2_literature_verification.json). Software checks establish transcription/input integrity; they do not establish chemical comparability.

## Findings for the next review

- Within-study apigenin/luteolin and chrysin/baicalein comparisons are leads; pH/solid-form documentation and degradation need review.
- The morin paper conflicts between 37 C in Methods and room temperature in Results. Temperature is left unknown; its tris table/prose mean difference is also flagged.
- Hydrate/calibration mass bases require verification before converting mass concentrations to molar solubility.
- Formulation arms, cytotoxicity values, qualitative aggregation, ambiguous peak-area tables and starting solution loads were excluded from solubility labels.
- A matched O-methylation pair and kaempferol/quercetin comparison are not established. Cross-paper acacetin/apigenin data do not settle an O-methylation effect.

**Next: step 1.3.** Verify structures, review prospective comparisons under actual conditions, and decide whether to proceed or narrow the scope. No model training or candidate ranking should be inferred from this pilot.

Reproduce from the project folder:

```powershell
python -m unittest discover -s tests -v
python -m ai_pharma.literature build --check
python -m ai_pharma.literature snapshots --fetch
python -m ai_pharma.literature verify --require-snapshots
python -m ai_pharma audit
```

Retrieve original files only through permissible access; changed file hashes require review. Tests and transcription checks can run without downloading papers. This machine used the existing interpreter at `D:\Researches\PythonProject\.venv\Scripts\python.exe` because the `python` app alias was unusable. Runtime commands need only the Python standard library; initial PDF inspection used the existing PyMuPDF installation.
