# AqSolDB audit: step 2.1

**Decision: proceed to step 2.2 with a provisional intake pool. No model-ready dataset is approved at this stage.**

Source: authors' repository commit `8e02b548fd9a78778ff89a5aa9a460d1a289cc3a`; retrieved 2026-11-04. This is not a checksum-verified Dataverse file export.

Curated rows: **9,982**. Prepared input rows across nine sources: **19,795**.
Selected-ID/value/structure provenance matches: **9,982**.
Provisional intake for standardisation: **7,235**. Strict condition-verified / model-ready rows: **0 / 0**.

The export has no record-level endpoint, solvent, pH, temperature, method or solid-form columns. The label is upstream curated log10(mol/L), not certified intrinsic equilibrium solubility.

## Reliability groups

| Group | Whole export | Provisional intake |
| --- | ---: | ---: |
| G1 | 7,746 | 6,674 |
| G2 | 235 | 0 |
| G3 | 1,182 | 0 |
| G4 | 183 | 0 |
| G5 | 636 | 561 |

G2/G3 labels were selected using prediction comparisons upstream; exclude them from this intake. G4 contains discordant repeats. G1 is not a guarantee of experimental quality, and Occurrences/SD are curation metadata, not independent replicate counts or per-experiment uncertainty.

## Disjoint primary exclusions

| Reason | Rows |
| --- | ---: |
| charged_molecule | 82 |
| discordant_repeats | 183 |
| identifier_disagreement | 4 |
| invalid_smiles | 2 |
| model_assisted_selection | 1,417 |
| multiple_components | 918 |
| no_carbon | 66 |
| outside_element_scope | 74 |
| reserved_case_study | 1 |

Other row flags can overlap; complete diagnostics and provenance are in the row-audit CSV. No raw structures, values or descriptors were repaired/overwritten. Organic/neutral/single-component restrictions define this project's provisional scope, not chemical invalidity of every excluded molecule.

## Specific checks

- Invalid SMILES: B-1579, B-1866.
- Parsed-SMILES versus supplied InChIKey disagreements: 6; require resolution before use.
- Diagnostic duplicate graph groups: 0. This is not the later tautomer/salt/grouped-split audit.
- Reserved case overlaps: 1; excluded before any development intake.
- Original logS range: -13.1719 to 2.1376816201. Positive logS values are not rejected merely for being positive.

Publication/snapshot prepared-row discrepancy: {"B": {"paper_filtered_rows": 4651, "snapshot_prepared_rows": 4650}}. The release difference is recorded; no missing row is invented.

Data licence: upstream data/LICENSE and DOI metadata both identify CC0-1.0. Upstream code carries MIT; original notices are retained. Existing descriptors and the Prediction column are not adopted as modelling inputs.

Next: standardisation/label handling (2.2), then duplicate and full case-study/source-overlap review (2.3). A CP2 decision is required before a modelling dataset is approved.
