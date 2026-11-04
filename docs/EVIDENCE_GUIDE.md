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

One row per original measurement. The initial table contains headers only. Populate it in step 1.2; never insert illustrative test values here.

| Field | Enter |
| --- | --- |
| `measurement_id` | Unique ID for this measurement |
| `compound_id`, `compound_name` | Stable provisional compound ID and reported name; standardisation/identity reconciliation comes later |
| `structure_smiles`, `structure_status` | Original SMILES or `unknown`; `pending` / `verified` after source/identity review |
| `source_id`, `source_locator` | Registry ID and precise table/page/row/column or dataset record locator |
| `endpoint` | `intrinsic_equilibrium`, `total_equilibrium`, `kinetic`, or `unspecified` |
| `relation` | `=`, `<`, `<=`, `>`, `>=`, or `~`. Only `=` is a point label for conversion |
| `value`, `unit` | Finite original numerical value and one of the units below; concentration must be positive |
| `molecular_weight_g_mol` | Positive molar mass corresponding to the reported mass concentration, including relevant salt/hydrate composition, or `unknown` |
| `solvent`, `pH`, `temperature_C`, `method`, `solid_form` | Stated conditions/method/form or explicit `unknown`; pH/temperature are numeric when known. Put buffers/additives in `solvent` and details/uncertainty in `review_notes` |
| `review_status`, `review_notes` | `pending`, `verified`, or `excluded`; explain verification, unresolved uncertainty or exclusion. Source/structure verification is human work |

A known temperature must be above absolute zero. No universal pH cutoff is imposed; unusual pH requires scientific review. The checker reports missing conditions without inventing them.

## Supported concentration units

Accepted spelling is exact: `mol/L`, `mmol/L`, `umol/L`, `nmol/L`, `g/L`, `mg/L`, `mg/mL`, `ug/mL`, `log10(mol/L)`. Use ASCII `u` for micro. Preserve the source's displayed spelling in `review_notes` when normalising notation.

- Molar units: convert to mol/L, then take log10.
- Mass units: first convert to g/L, divide by the corresponding molar mass in g/mol, then take log10. `1 mg/mL = 1 g/L`; `1 ug/mL = 0.001 g/L`.
- An already logarithmic molar value remains logarithmic; negative logS values are valid.
- Mole fractions, mass fractions, ambiguous `%`, and nonmolar logarithms are not automatically supported. Preserve the source, document the additional information required, and implement/verify the conversion before entering a point label.
- Censored/approximate records remain in the audit without a converted point value. They are not silently changed into exact values.

## Interpreting the audit

```powershell
python -m ai_pharma audit
python -m ai_pharma audit --require-reviewed
```

Errors include broken references, malformed rows, duplicate record IDs, invalid dates, missing required entries, unsupported units, impossible numerical values and checksum mismatches. Warnings include absent measurements, missing conditions, censored data and unresolved structure/review status.

`ready_for_pair_review` requires a human-verified record and structure, accessible full source, an exact convertible primary-equilibrium value, and explicit conditions/method/form. It means ready for a **manual comparison review**, not scientifically matched, independent, or model-ready. Pending/excluded records never count toward that total. Unknown solid form can be retained in evidence but requires a documented later decision before a primary comparison.

The JSON report includes all row-level issues and available logS conversions. The Markdown report gives counts and issues for review. Both record input hashes. No derived modelling dataset or checkpoint approval is produced. A zero-row intake can pass format checks, while `--require-reviewed` deliberately fails until at least one record is ready for manual pair review. CP1's full completion rules remain in `CHECKPOINT_PLAN.md`.
