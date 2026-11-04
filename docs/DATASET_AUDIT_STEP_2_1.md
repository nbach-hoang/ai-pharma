# Step 2.1: fixed AqSolDB snapshot and intake audit

Completed 4 November 2026. **Proceed to standardisation/curation at step 2.2; no model fitting is approved. CP2 remains in progress.**

## Acquisition and licence

The source is [mcsorkun/AqSolDB at commit 8e02b548fd9a78778ff89a5aa9a460d1a289cc3a](https://github.com/mcsorkun/AqSolDB/tree/8e02b548fd9a78778ff89a5aa9a460d1a289cc3a), dated 18 April 2020, retrieved on 4 November 2026. The 9,982-row `results/data_curated.csv`, nine prepared source tables, original licence/readme and curation code are preserved unchanged. Eighteen source/provenance artifacts have SHA-256 checksums; fourteen original repository files additionally match their author Git blob IDs.

Harvard's ordinary page and official API were inaccessible here. The [DOI registration metadata](https://api.datacite.org/dois/10.7910/DVN/OVHAW8) identifies version 1.0, but no Harvard file checksum was obtained. Therefore this is a pinned **author repository snapshot**, not a verified byte-identical Dataverse version 1.0 export. The manifest preserves that distinction.

The authors' `data/LICENSE` and DOI registration metadata identify **CC0-1.0** for the dataset. The author's code/documentation carry **MIT**, with original notices retained. See [third-party notices](../THIRD_PARTY_NOTICES.md). Full article XML was inspected for methods, units and tables but stays in the ignored paper cache.

## What the export establishes

| Check | Observed |
| --- | ---: |
| Curated records | 9,982 |
| Prepared rows across nine source tables | 19,795 |
| Curated IDs/labels/structures linked to their prepared source row | 9,982 |
| Original source/structure/label mismatches at that link | 0 |
| Invalid SMILES in the pinned export | 2 |
| Parsed-SMILES/supplied-InChIKey disagreements | 6 |
| Diagnostic duplicate canonical graphs | 0 |
| Reserved case-study overlaps found | 1 |
| Provisional intake for step 2.2 | 7,235 |
| Condition-verified / model-ready records approved | 0 / 0 |

The source-row link reaches the authors' prepared table, not a newly verified original laboratory measurement. The export has no record-level endpoint, solvent, pH, temperature, analytical method or solid-form columns. Its [paper](https://doi.org/10.1038/s41597-019-0151-1) defines the target as log10 molar aqueous solubility. It cannot be silently relabelled as uniform intrinsic or condition-matched equilibrium solubility.

The frozen author tables contain **4,650 prepared B rows**, while Table 1 of the paper reports **4,651 filtered B rows**. This explains the observed total of 19,795 versus the paper's 19,796. The cause of the release difference is unverified; no replacement row was invented.

## Selection and exclusions

The rule order, thresholds and stage restrictions are recorded in [dataset_audit_policy.json](../config/dataset_audit_policy.json). The [row audit](../data/curation/aqsoldb_row_audit.csv) retains every curated ID, original logS, source location/memberships, diagnostic graph identifiers and all applicable flags. The [candidate file](../data/curation/aqsoldb_candidate_ids.csv) is only an ID list for further curation.

- Retain **G1/G5** provisionally. G1 is not a quality certificate: it includes unique labels and near-identical values collapsed upstream. G5's consistency measure does not establish independent laboratory replication.
- Exclude **G2/G3** from this intake because their upstream label selection compares experimental values with model predictions. Exclude **G4** for its discordant repeat-label grouping. These are study-specific choices, not a universal judgement of all dataset uses.
- Require finite labels, traceable prepared-source values/structures, consistent group metadata, parseable graphs and identifier agreement.
- Restrict the initial scope to one connected, neutral, carbon-containing molecule with H/C/N/O/P/S/F/Cl/Br/I. Excluded salts, metals, disconnected species or other elements are not automatically chemically invalid; their handling is outside this provisional scope.
- Exclude reserved case-study identities using both the supplied and parsed InChIKey connectivity blocks. Luteolin is present as **C-2398** and is withheld. The other three reserved identities were not found by these preliminary checks. This is not the complete tautomer/identity-variant/source-overlap audit planned for 2.3.

G2/G3 contain **1,417** curated rows; G4 contains **183**. Two unparseable strings are **B-1579** and **B-1866**. No community mirror's repaired SMILES were substituted. Six identifier disagreements are also quarantined; they already fall outside the provisional neutral-organic scope.

The intake has **6,674 G1** and **561 G5** rows. Primary exclusion reasons are disjoint; additional flags overlap. Counts and source distributions are in [the generated report](../reports/aqsoldb_audit.md), with exact values and input checksums in [JSON](../reports/aqsoldb_audit.json).

## Limits and next work

This audit does not desalt, neutralise, canonicalise tautomers, merge measurements, choose train/test splits, fit models or approve a final endpoint. Canonical SMILES/InChIKeys in the audit are diagnostics for the original parsed graph, not the final standardisation policy. Original structures, labels and descriptors are preserved.

The `Prediction`, `SD`, `Occurrences` and `Group` columns are not modelling features. Existing descriptors are archival; audited features will be recomputed later. SD/Occurrences describe upstream curation, not a calibrated experimental uncertainty or a number of independent experiments.

Step 2.2 must standardise structures consistently, retain original links, resolve/quarantine conflicting identities and define defensible label handling. Step 2.3 must group duplicates and perform the full case-study/source-overlap audit. A later CP2 decision must explicitly determine whether a heterogeneous-label benchmark is appropriate; the present dataset supplies no verified condition-matched primary subset.

## Reproduce

```powershell
python -m pip install -r requirements-chemistry.txt
python -m ai_pharma.dataset build
python -m ai_pharma.dataset check
python -m unittest discover -s tests -v
```

The pinned data are included under CC0 with notices, so these checks need no network or paper download in a fresh checkout. The existing RDKit 2026.3.6 installation was used; no new dependency was installed. The upstream curation script is inspected as source evidence, not run.
