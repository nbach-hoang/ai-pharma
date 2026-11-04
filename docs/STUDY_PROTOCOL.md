# Study protocol v0.2

Prepared 4 November 2026. **Provisional:** feasibility, comparison selection and the modelling endpoint will be reviewed at CP1. The numerical evaluation criteria are deliberately not yet set; they must be frozen at step 3.3 before test evaluation. No model or experiment has been run.

Step 1.2 produced a [15-record, 10-compound pilot](LITERATURE_REVIEW_STEP_1_2.md). Version 0.2 documents retention of unconverted mass measurements and unresolved source contradictions; it does not freeze the question or establish comparable pairs.

## Question and intended result

For closely related flavonoids, how do hydroxylation and O-methylation relate to measured aqueous solubility, and can simple structure–property models reproduce those differences?

The intended result is three evidence-linked chemical comparisons, an honest predictive benchmark if the data support one, and zero to five proposals for solubility measurement. Solubility improvements alone do not establish biological activity.

## Evidence and endpoint rules

- Record each reported measurement separately, with an exact source table/page/row locator. Retain its original value, unit, endpoint and conditions before conversion.
- Target representation: `logS = log10(S / (1 mol/L))`, stored as `log10(mol/L)`. A one-unit difference is a tenfold concentration difference.
- Distinguish `intrinsic_equilibrium`, `total_equilibrium`, `kinetic`, and `unspecified`. Intrinsic and total values are separate quantities and must not be pooled silently. Kinetic/unspecified records may be retained for audit but are not primary comparison evidence.
- Prefer water or a defined aqueous buffer. Record the full solvent/buffer composition and any additives; cosolvent, surfactant, complexation and formulation data require separate review and do not enter the primary study automatically.
- Record pH, temperature, analytical/equilibration method, solid form, and available experimental uncertainty. Put unreported information explicitly as `unknown`; do not assume 25 °C, pH 7, or a neutral species.
- Compare compounds only after human review of structures, endpoint, solvent/buffer, pH, temperature, method, solid form and uncertainty. A shared paper does not guarantee matched conditions. No automatic pH/temperature tolerance has been selected.
- Do not average repeated values from different conditions or forms. Keep conflicting and censored values traceable. The first checker normalises exact point concentrations only.
- Retain an original mass concentration even when the hydrate/batch/calibration mass basis is unverified, but withhold molar logS until that basis is checked. Never invent conditions to resolve contradictory source statements; record the conflict and leave the field unknown.
- Treat predicted values as predictions in a separate future output. They must never enter the experimental intake table as labels.

The need to distinguish measurement types and conditions is supported by the primary [solubility-curation study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8894363/). The exact inclusion rules here are this project's provisional choices, not rules copied from that study.

## Pilot comparisons and feasibility

Begin by investigating apigenin/luteolin and kaempferol/quercetin, as proposed in the existing chemistry plan. Their structures and usable measurements remain to be verified. Select an O-methylation comparison only after finding traceable, comparable primary measurements; no suitable pair is yet established.

Aim for 10–20 measured compounds and three reviewed comparisons. If those targets cannot be justified, narrow to a smaller, well-documented case study and explain the limitation. A small flavonoid table is not a general ML training dataset.

The Zhang study is a relevant lead, but its numerical tables have not been inspected here. The publisher search preview describes 13 flavonoids studied in water and 1-octanol; that does not establish an eligible aqueous table for this project. [Publisher record](https://www.sciencedirect.com/science/article/pii/S0167732216328628).

## Broad dataset and model evaluation, subject to CP2

Audit a dated AqSolDB snapshot before deciding the modelling subset. Its publication describes reliability groups and a model-assisted selection rule for some repeated values. Record that selection history and do not present the dataset as a uniform set of independent, condition-matched measurements. [AqSolDB publication](https://www.nature.com/articles/s41597-019-0151-1).

Planned descriptors: molecular weight, calculated logP, polar surface area, H-bond donor/acceptor counts, aromatic proportion, rotatable bonds, and explicitly defined hydroxyl/methoxy counts. Structure parsing, standardisation, descriptor definitions and library versions are later work.

Compare a training-median baseline, ridge regression and one modest random forest. Group duplicates and related structures before splitting, preserve an untouched grouped test set, and audit similarity across splits. Scaling/feature selection must occur within training folds. Check all case-study molecules against all development data before calling them external evaluation.

Primary metric: MAE in log molar solubility. Analyse ranking, measurement disagreement and applicability to the intended comparisons. Freeze numerical acceptance and abstention rules from development evidence before opening test results. Failure to support ranking is an acceptable result; candidate prioritisation is conditional on demonstrated reliability.

## Reproducibility and decision record

Save source identifiers, retrieval dates, release/version, licence, local-file checksums, original/standardised structures, conversion/exclusion rules, split assignments, seeds, software versions, predictions and reports. The initial seed is 42; it is a reproducibility choice, not a scientific finding.

The authoritative step/status ledger is `CHECKPOINT_PLAN.md`. Freeze or revise this protocol with a dated entry at CP1, and record later changes before the affected analysis. Computational proposals remain untested until the corresponding experiment is performed.
