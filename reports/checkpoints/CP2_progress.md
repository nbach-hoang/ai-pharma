# CP2 progress update for Melinda

Prepared 4 November 2026. **Step 2.1 complete; CP2 in progress.** This report has not been sent to Melinda.

The project now has a fixed, reproducible AqSolDB snapshot and an explicit provisional intake for further curation. **No modelling dataset has been approved and no model has been trained.**

## Completed step 2.1

- Obtained the authors' 9,982-row curated export and nine prepared source tables at a fixed Git revision, with source URLs and hashes.
- Verified the CC0 data licence and retained the upstream code's MIT notice. Eighteen source/provenance artifacts are pinned; fourteen author files also match their Git blob IDs.
- Traced every curated ID, label and structure to its prepared source row. That link does not supply missing original experimental conditions.
- Audited reliability-group selection, missing metadata, structures, identifiers and the reserved case studies.
- Selected **7,235 records for step 2.2 intake only**, with row-level exclusion reasons and a reproducible ID list.

## Findings that control the next work

The export has no record-level pH, temperature, endpoint/method or solid-form fields. Its heterogeneous curated labels cannot establish the controlled equilibrium-solubility comparisons that CP1 found unsupported.

**1,417 G2/G3 labels** were selected with prediction-assisted comparisons upstream and are excluded from this intake. **183 G4 labels** have discordant repeat grouping. Two SMILES fail parsing, and six supplied identifiers disagree with the parsed graphs; those issues are preserved rather than repaired silently.

**Luteolin (C-2398)** overlaps with the reserved case studies and is excluded before development intake. Comprehensive identity-variant and source-overlap checks remain for 2.3.

The snapshot has **19,795 prepared input rows**, one fewer than the paper reports; source B is 4,650 here versus 4,651 in the paper. The author snapshot is pinned as retrieved, without claiming it is a checksum-verified Harvard Dataverse file export.

## Verification and scope

**78 tests passed**, including source-integrity checks, prediction-assisted label exclusions, protected case identities, preserved raw values, invalid structures and the distinction between candidate intake and model approval. The generated dataset audit reconciles 9,982 source links and identifies 7,235 provisional candidates: 6,674 G1 and 561 G5.

**Approved condition-verified/model-ready records: zero.** The 7,235 candidates are a pool for further curation, not validated intrinsic-solubility labels. CP1's frozen v1.0 question and original pilot measurements remain unchanged.

An isolated export of implementation commit `94d7a3656146bf0dda63102ee851361404c8d7ef` reproduced all 78 tests, the dataset and molecular checks, the transcription rebuild, and every saved audit input hash without network access or the ignored paper cache. See the [reproduction record](../reproduction_step_2_1.json).

Read the [dataset audit](../aqsoldb_audit.md), [detailed implementation/evidence note](../../docs/DATASET_AUDIT_STEP_2_1.md), [snapshot manifest](../../data/raw/aqsoldb_manifest.json), and [checkpoint plan](../../CHECKPOINT_PLAN.md).

**Next: step 2.2**, implement consistent structure standardisation and traceable label handling. Step 2.3 will then address duplicate groups, source overlap and the final CP2 modelling decision.
