# CP2 progress update for Melinda

Prepared 11 November 2026. **Steps 2.1 and 2.2 complete; CP2 in progress.** This report has not been sent to Melinda.

The project now has an audited AqSolDB snapshot, a clean standardised structure table for all 7,235 candidates, explicit stereoisomer tracking, exact concentration conversions, and complete provenance links. **No modelling dataset has been approved and no model has been trained.**

## Completed steps 2.1 and 2.2

### Step 2.1 (Acquisition and intake audit)
- Obtained and pinned the authors' 9,982-row curated export and nine prepared source tables at author revision `8e02b548fd9a78778ff89a5aa9a460d1a289cc3a` under CC0-1.0.
- Audited reliability groups and excluded model-assisted G2/G3 (1,417 rows), discordant G4 (183 rows), invalid SMILES, identifier disagreements, non-neutrals/salts, and reserved case study luteolin (`C-2398`).
- Selected **7,235 provisional candidate records** for standardisation.

### Step 2.2 (Structure standardisation and label handling)
- Standardised all **7,235 candidate structures** using RDKit `rdMolStandardize.Cleanup`, `Normalizer`, and stereochemistry assignment without losing records (zero exclusions).
- Preserved unique stereochemical definitions (7,235 unique isomeric SMILES and InChIKeys) while cataloguing **183 stereoisomer collision groups** (384 rows, max group size 4) across **7,034 unique 2D connectivity cores** (`connectivity_inchikey_14`).
- Documented zwitterion normalisation for two candidates (`B-1228` and `B-4603`), retaining original InChIKeys alongside standardised neutral InChIKeys.
- Categorized replicate types by actual provenance: 4,940 `G1_single_source`, 1,734 `G1_collapsed_multi_source`, and 561 `G5_consistent_averaged`.
- Converted labels arithmetically to molarity ($\text{mol/L}$) and neutral-parent mass concentration ($\text{g/L}$).
- Preserved all six experimental condition columns (`endpoint`, `solvent`, `pH`, `temperature_C`, `method`, `solid_form`) as explicitly `unknown`.

## Findings that control the next work

1. **Heterogeneous, uncharacterised conditions:** The export contains no record-level pH, temperature, analytical method, or solid-form fields. The converted molar/mass concentrations remain heterogeneous literature values, not certified intrinsic equilibrium solubilities.
2. **Stereoisomer grouping:** The 183 stereoisomer collision groups (384 rows) must be grouped together with their 2D connectivity core during train/test partitioning in CP3 to prevent stereochemical leakage across folds.
3. **Collapsed multi-source records:** 1,734 G1 records appeared in multiple upstream datasets with identical or rounded values; their `Occurrences=1` metadata must not be misinterpreted as single-laboratory measurements.
4. **Model readiness:** **Zero approved model-ready records.** The 7,235 standardised rows form a curated pool for Step 2.3 analysis, not an approved training set.

## Verification and scope

- **90 unit tests passed** on Python 3.14.6 across evidence, literature, review, dataset, and curation test suites.
- `python -m ai_pharma.curation build` and `python -m ai_pharma.curation check` reproduce and verify the clean table ([`aqsoldb_standardised.csv`](../../data/curation/aqsoldb_standardised.csv)), exclusion log ([`standardisation_exclusions.csv`](../../data/curation/standardisation_exclusions.csv)), and audit report ([`standardisation_audit.md`](../standardisation_audit.md)).
- Core pilot measurements (15 records / 10 compounds), protocol v1.0, and CP1's three descriptive comparisons remain completely frozen and unchanged.

Read the [standardisation audit](../standardisation_audit.md), [methodology note](../../docs/STRUCTURE_STANDARDIZATION_STEP_2_2.md), [dataset audit](../aqsoldb_audit.md), and [checkpoint plan](../../CHECKPOINT_PLAN.md).

**Next: step 2.3**, group duplicate/related structures, evaluate stereoisomer sets, audit case-study and cross-source overlap, and determine whether a broad ML benchmark is scientifically defensible.
