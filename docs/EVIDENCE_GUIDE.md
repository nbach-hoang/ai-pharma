# Entering and checking evidence

The first implementation is an offline intake checker. It validates table shape, references, numerical values, concentration conversion and explicit metadata. It cannot read papers, parse molecular structures, certify an experiment, or decide whether two measurements are chemically comparable.

## Source registry: `data/curation/sources.csv`

One row per paper/dataset, with a stable unique `source_id`.

| Field | Enter |
| --- | --- |
| `source_id`, `title`, `url` | Stable identifier, descriptive title and primary-source HTTP(S) link |
| `source_type` | `primary_study`, `dataset_paper`, or `dataset` |
| `access_status` | `full_text`, `search_preview`, `access_limited`, or `not_checked` |
| `checked_on` | Actual access-check date in `YYYY-MM-DD`; `unknown` only if not checked |
| `license` | Actual licence for this item or `unknown`; an article's licence does not automatically apply to its dataset |
| `snapshot_path`, `sha256` | Both blank, or a project-relative saved-source path and its SHA-256. Never point outside the project |
| `notes` | Scope, checked sections, release/version if relevant, and access limits |

`full_text` means the relevant full paper or dataset was actually accessible; it is not a claim that numerical extraction has been completed. The checker verifies any supplied local snapshot bytes against the checksum.

## Measurements: `data/curation/measurements.csv`

One row per original measurement. Step 1.2 populated 15 records / 10 compounds; step 1.3 assessed their reference structures and comparison limits. Never insert illustrative test values. The unchanged numerical transcription is `data/literature/pilot_extraction.json`; `measurement_reviews.json` supplies a separate review overlay and `verified_structures.json` supplies named molecular references. Rebuild the working CSV with `python -m ai_pharma.literature build`, or use `build --check` to detect unintended changes. The overlay cannot change original numerical/condition fields.

| Field | Enter |
| --- | --- |
| `measurement_id` | Unique ID for this measurement |
| `compound_id`, `compound_name` | Stable provisional compound ID and reported name; standardisation/identity reconciliation comes later |
| `structure_smiles`, `structure_status` | In the working CSV, reviewed reference SMILES from the compound registry; `pending` / `verified` refers to that molecular reference scope. Original source SMILES remain unknown in the frozen transcription. This is not a batch/solid-form certificate |
| `source_id`, `source_locator` | Registry ID and precise table/page/row/column or dataset record locator |
| `endpoint` | `intrinsic_equilibrium`, `total_equilibrium`, `kinetic`, or `unspecified` |
| `relation` | `=`, `<`, `<=`, `>`, `>=`, or `~`. Only `=` is a point label for conversion |
| `value`, `unit` | Finite original numerical value and one of the units below; concentration must be positive |
| `molecular_weight_g_mol` | Positive molar mass corresponding to the reported mass concentration, including relevant salt/hydrate composition, or `unknown` |
| `solvent`, `pH`, `temperature_C`, `method`, `solid_form` | Stated conditions/method/form or explicit `unknown`; pH/temperature are numeric when known. Put buffers/additives in `solvent` and details/uncertainty in `review_notes` |
| `review_status`, `review_notes` | `pending`, `verified`, or `excluded`; after step 1.3, four NG records are source-reviewed for restricted descriptive use, eleven excluded from primary comparisons. `verified` does not mean validated equilibrium data. Explain limitations and molecular-reference scope |

A known temperature must be above absolute zero. No universal pH cutoff is imposed; unusual pH requires scientific review. The checker reports missing conditions without inventing them.

## Supported concentration units

Accepted spelling is exact: `mol/L`, `mmol/L`, `umol/L`, `nmol/L`, `g/L`, `mg/L`, `mg/mL`, `ug/mL`, `ng/mL`, `log10(mol/L)`. Use ASCII `u` for micro. Preserve the source's displayed spelling in `review_notes` when normalising notation.

- Molar units: convert to mol/L, then take log10.
- Mass units: first convert to g/L, divide by the corresponding molar mass in g/mol, then take log10. `1 mg/mL = 1 g/L`; `1 ug/mL = 0.001 g/L`; `1 ng/mL = 0.000001 g/L`.
- If the corresponding molar mass or mass basis is unverified, retain the original positive mass concentration, warn, and leave molar logS absent. Do not guess an anhydrous molecular mass for a hydrate. Invalid/nonpositive/nonfinite values remain errors.
- An already logarithmic molar value remains logarithmic; negative logS values are valid.
- Mole fractions, mass fractions, ambiguous `%`, and nonmolar logarithms are not automatically supported. Preserve the source, document the additional information required, and implement/verify the conversion before entering a point label.
- Censored/approximate records remain in the audit without a converted point value. They are not silently changed into exact values.

## Interpreting the audit

```powershell
python -m ai_pharma audit
python -m ai_pharma audit --require-reviewed
```

Errors include broken references, malformed rows, duplicate record IDs, invalid dates, missing required entries, unsupported units, impossible numerical values and checksum mismatches. Warnings include absent measurements, missing conditions, censored data and unresolved structure/review status.

`ready_for_pair_review` requires a source-reviewed record and reference structure, accessible full source, an exact convertible primary-equilibrium value, and explicit conditions/method/form. It means sufficiently complete for a primary comparison review, not scientifically matched, independent, or model-ready. Pending/excluded records never count toward that total. Unknown solid form can be retained in evidence but requires a documented decision before a primary comparison.

After step 1.3 all records were assessed, but none meets this strict completeness flag. Three pairs can still be retained for restricted descriptive reporting via the CP1 narrow decision. The flag is not a claim that the documented review has not occurred.

The JSON report includes all row-level issues and available logS conversions. The Markdown report gives counts and issues for review. Both record input hashes. No derived modelling dataset or checkpoint approval is produced. A zero-row intake can pass format checks, while `--require-reviewed` deliberately fails until at least one record is ready for manual pair review. CP1's full completion rules remain in `CHECKPOINT_PLAN.md`.

## Original-file and transcription verification

`data/raw/source_manifest.json` pins eight original PDF/XML files by URL, byte count and SHA-256. The full-text cache is local and excluded from Git; the registry's optional snapshot fields remain blank and point readers to this separate manifest in the notes. No new permission to redistribute an article is inferred from downloading it.

```powershell
python -m ai_pharma.literature snapshots --fetch
python -m ai_pharma.literature verify --require-snapshots
```

Retrieval refuses changed bytes rather than silently replacing the pinned checksum. Strict verification checks all source hashes, the CSV against the reviewed transcription, and 11 numerical cells against the deposited article XML. Four Ng et al. values were checked visually in PDF pp.3 and 5; the command reports them separately. `verify` without `--require-snapshots` can check a fresh checkout's transcription without the cache, but explicitly reports unavailable XML checks. This is not original-source verification.
