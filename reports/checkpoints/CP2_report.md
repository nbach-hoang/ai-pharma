# Checkpoint 2 report for Melinda

Prepared 11 November 2026. **Checkpoint 2 complete with a Restricted Go decision.** This is the project's evidence and dataset review; it does not record Melinda's approval. The report has not been sent to her.

## 1. Question addressed and decision reached

> **Can we build a defensible dataset without mixing different quantities?**

**Decision: Restricted Go.** We can build a defensible, reproducible, standardized curation table (7,235 single-component neutral organic compounds) with complete provenance to source tables, no model-assisted or discordant labels, and verified unexposed case-study holdouts.

However, because the source datasets do not supply pH, temperature, analytical method, or solid-form metadata, this dataset **cannot** be treated as certified intrinsic equilibrium solubility. Any model benchmark in CP3 must be framed strictly as:

*An empirical benchmark predicting reported room-temperature aqueous saturation concentration under heterogeneous conditions, evaluated using grouped splits to prevent leakage.*

## 2. Completed steps and outputs

- **Step 2.1 (Acquisition & audit):** Pinned AqSolDB author snapshot (`8e02b548`, CC0-1.0), audited 9,982 curated rows against 19,795 rows in 9 source tables, excluded model-assisted G2/G3 (1,417 rows) and discordant G4 (183 rows), sequestered luteolin (`C-2398`), and selected 7,235 provisional candidates ([`aqsoldb_audit.md`](../aqsoldb_audit.md)).
- **Step 2.2 (Standardisation & label handling):** Standardised all 7,235 compounds via RDKit `Cleanup` and `Normalize`, assigned stereochemistry, normalized zwitterions, and converted concentrations arithmetically to molarity and neutral-parent mass concentration ([`aqsoldb_standardised.csv`](../../data/curation/aqsoldb_standardised.csv), [`standardisation_audit.md`](../standardisation_audit.md)).
- **Step 2.3 (Grouping & overlap audit):** Grouped compounds by Bemis-Murcko scaffold (1,610 cyclic scaffolds + acyclic class) and 2D connectivity core (7,034 cores), analyzed stereoisomer label divergences, and verified 100% case-study holdout independence ([`aqsoldb_grouped.csv`](../../data/curation/aqsoldb_grouped.csv), [`case_study_exposure_register.csv`](../../data/curation/case_study_exposure_register.csv)).

## 3. Data counts and verified status

| Check / Deliverable | Status | Count |
| :--- | :--- | ---: |
| Pinned AqSolDB snapshot records | Verified author revision | 9,982 |
| Prepared source table rows (A–I) | Verified | 19,795 |
| Curated candidate records | Retained for CP3 | 7,235 |
| Excluded records from candidate pool | Excluded with explicit reasons | 2,747 |
| Unique 2D connectivity cores | Identified | 7,034 |
| Unique Bemis-Murcko scaffolds | Identified | 1,610 |
| Stereoisomer collision groups | Catalogued & tagged | 183 (384 rows) |
| External case-study holdouts unexposed | 100% verified unexposed | 4 / 4 |
| Primary condition fields verified | Explicitly marked `unknown` | 0 / 6 |
| Model-ready broad records approved | Zero at this stage | 0 |
| Models trained | None | 0 |

## 4. Key findings and scientific boundaries

1. **Case-study holdout independence is secure:** `chrysin`, `apigenin`, and `baicalein` are completely absent from AqSolDB. `luteolin` was present in raw AqSolDB as `C-2398` but was quarantined during Step 2.1. All four descriptive case-study compounds are 100% unexposed to development data.
2. **Stereoisomer label variation:** Stereoisomers sharing identical 2D connectivity have an average $|\Delta \log S|$ of 0.2004 log units (max 2.40 log units). Because standard 2D molecular descriptors produce identical representations for stereoisomers, grouped cross-validation by connectivity core is mandatory.
3. **Collapsed multi-source provenance:** 1,734 G1 compounds were present in multiple source tables with rounded/near-identical values that were collapsed upstream into `Occurrences=1, SD=0`. They must not be counted as single-laboratory measurements.
4. **No intrinsic solubility claims:** The absence of record-level pH, temperature, and solid-state data means CP3 predictions cannot be claimed as thermodynamic dissolution constants.

## 5. Verification

- All unit tests pass across the evidence, literature, review, dataset, curation, and grouping suites.
- Core CP1 pilot measurements (15 records / 10 compounds), protocol v1.0, and three descriptive comparisons remain completely frozen and unchanged.
- Clean table [`aqsoldb_grouped.csv`](../../data/curation/aqsoldb_grouped.csv) and register [`case_study_exposure_register.csv`](../../data/curation/case_study_exposure_register.csv) are reproducible offline without network access.

## 6. Next action

Proceed to **Checkpoint 3 (Step 3.1)**: compute fixed physicochemical descriptors (MW, LogP, TPSA, HBD, HBA, rotatable bonds, aromatic rings) and generate frozen grouped development/test splits based on Bemis-Murcko scaffolds and connectivity cores.
