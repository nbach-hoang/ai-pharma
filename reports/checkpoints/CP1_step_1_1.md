# CP1 progress update for Melinda

Prepared locally for Ngoc Bach, 4 November 2026. **Not sent.**

## Project and current status

The working study asks how hydroxylation and O-methylation relate to measured aqueous solubility of related flavonoids, and whether simple models reproduce those differences. The chemistry-focused proposal is the active direction; the earlier DPP-4 proposal is retained separately.

The project now has six checkpoints: evidence feasibility, dataset curation, predictive evaluation, chemical case studies, a focused natural-product pilot, and the final research package. The authoritative plan and ordered implementation steps are in [CHECKPOINT_PLAN.md](../../CHECKPOINT_PLAN.md).

**Step 1.1 is complete. CP1 remains in progress.** No experimental solubility values have been extracted, models trained, or laboratory measurements performed.

## Completed work

- Wrote a provisional [study protocol](../../docs/STUDY_PROTOCOL.md) with a defined question, separate equilibrium/kinetic endpoints, explicit measurement conditions, and a decision process for narrowing scope if comparable data are sparse.
- Established [source](../../data/curation/sources.csv) and [measurement](../../data/curation/measurements.csv) tables with source locations, original units, conditions and review flags.
- Implemented an offline checker for traceability, table shape, numerical validity, conversion to log molar concentration and optional source-file checksums. It records missing conditions and does not turn censored values into exact labels.
- Performed an initial [source-access check](../../docs/SOURCE_AUDIT.md). Some publisher/dataset routes returned access barriers; these limits are recorded explicitly.

## Evidence and verification

| Item | Observed state |
| --- | --- |
| Sources registered | 4 |
| Access states | 1 full paper accessible; 2 publisher search previews; 1 dataset page access limited |
| Experimental measurement rows | 0 |
| Reviewed chemical comparisons | 0 |
| Trained models | 0 |
| Automated verification | 33 tests passed on Python 3.14.6 |
| Default intake audit | Exit 0; 0 input errors; 3 warnings: two unknown source licences and no experimental measurements |
| Guard requiring reviewed evidence | Expected exit 1 confirmed; empty evidence cannot satisfy it |

The [generated intake audit](step_1_1_evidence_audit.md) and [machine-readable audit](step_1_1_evidence_audit.json) record counts and input checksums. A passing software check is not a scientific result or proof that two measurements are comparable. Tests use synthetic fixtures outside the research evidence tables.

Verification commands, run from the project folder:

```powershell
& 'D:\Researches\PythonProject\.venv\Scripts\python.exe' -m unittest discover -s tests -v
& 'D:\Researches\PythonProject\.venv\Scripts\python.exe' -m ai_pharma audit --require-reviewed
& 'D:\Researches\PythonProject\.venv\Scripts\python.exe' -m ai_pharma audit
```

The middle command intentionally returns 1 at this stage; the final command restores the saved default audit. The Windows `python` command resolved to an unusable app alias in this session, so verification used the existing interpreter above. No new dependencies were installed.

## Next work and decision needed at CP1

**Step 1.2:** read 3–5 original experimental/method papers and extract approximately 10–20 compounds where original measurements and conditions can be traced. Start by investigating apigenin/luteolin and kaempferol/quercetin; select an O-methylation comparison only after suitable primary data are found.

**Step 1.3:** verify the structures and review at least three prospective comparisons, then decide whether to proceed with this scope or narrow it. The numerical targets are planning aims, not evidence already obtained. If matched-condition data are inadequate, a smaller chemical case study is an acceptable outcome.

A useful discussion point for Melinda is whether these comparisons and a later controlled-solubility experiment fit the available research setting. No approval or experimental access has been assumed.
