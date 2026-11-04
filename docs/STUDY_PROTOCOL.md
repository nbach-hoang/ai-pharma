# Study protocol v1.0

Frozen at the CP1 review on 4 November 2026 with a **narrow** decision. The active scope is three descriptive hydroxylation comparisons within one saturation study. It does not support a controlled equilibrium-solubility or causal substituent-effect conclusion. Model feasibility remains conditional on CP2; numerical predictive criteria must be frozen at step 3.3 before test evaluation. No model or new experiment has been run.

Step 1.2 produced a [15-record, 10-compound pilot](LITERATURE_REVIEW_STEP_1_2.md). Step 1.3 checked twelve named molecular references, assessed all 15 records and reviewed five prospective pairs. The [CP1 report](../reports/checkpoints/CP1_report.md) documents three restricted comparisons, zero validated equilibrium pairs and two blocked comparisons. O-methylation is deferred until comparable primary measurements are available.

## Question and intended result

Within the Ng et al. four-flavone saturation study, how do reported molar concentrations vary across three verified hydroxylation changes, and, if a separately curated benchmark is supportable, do simple models reproduce these descriptive differences?

The current result is three evidence-linked descriptive chemical comparisons, with an honest predictive benchmark only if separately audited data support one. Any later candidate proposals remain conditional on predictive reliability. Solubility observations alone do not establish biological activity.

## Evidence and endpoint rules

- Record each reported measurement separately, with an exact source table/page/row locator. Retain its original value, unit, endpoint and conditions before conversion.
- Target representation: `logS = log10(S / (1 mol/L))`, stored as `log10(mol/L)`. A one-unit difference is a tenfold concentration difference.
- Distinguish `intrinsic_equilibrium`, `total_equilibrium`, `kinetic`, and `unspecified`. Intrinsic and total values are separate quantities and must not be pooled silently. Kinetic/unspecified records may be retained for audit but are not primary comparison evidence.
- The NG2005 intake label `total_equilibrium` describes its attempted excess-solid saturation protocol; it is not experimental validation of equilibrium. The pair review restricts those values to reported operational concentrations because degradation and conditions/forms remain unresolved.
- Prefer water or a defined aqueous buffer. Record the full solvent/buffer composition and any additives; cosolvent, surfactant, complexation and formulation data require separate review and do not enter the primary study automatically.
- Record pH, temperature, analytical/equilibration method, solid form, and available experimental uncertainty. Put unreported information explicitly as `unknown`; do not assume 25 °C, pH 7, or a neutral species.
- Compare compounds only after human review of structures, endpoint, solvent/buffer, pH, temperature, method, solid form and uncertainty. A shared paper does not guarantee matched conditions. No automatic pH/temperature tolerance has been selected.
- Do not average repeated values from different conditions or forms. Keep conflicting and censored values traceable. The first checker normalises exact point concentrations only.
- Retain an original mass concentration even when the hydrate/batch/calibration mass basis is unverified, but withhold molar logS until that basis is checked. Never invent conditions to resolve contradictory source statements; record the conflict and leave the field unknown.
- Keep source transcriptions separate from the structure/scientific-review overlay. A verified named molecular graph does not establish the experimental hydrate, crystal form, stereochemical purity or concentration mass basis. Do not replace an unknown basis with a PubChem parent molecular weight.
- Treat predicted values as predictions in a separate future output. They must never enter the experimental intake table as labels.

The need to distinguish measurement types and conditions is supported by the primary [solubility-curation study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8894363/). The exact inclusion rules here are this project's provisional choices, not rules copied from that study.

## Frozen CP1 comparisons and feasibility decision

Retain chrysin/apigenin (4′-OH addition), chrysin/baicalein (6-OH addition), and apigenin/luteolin (3′-OH addition). All use the same NG2005 reported protocol. Ratios and log differences describe those original molar concentrations; no causal mechanism, statistical significance or unqualified intrinsic-equilibrium effect is inferred. Their ± statistic and degradation limitations do not justify an invented uncertainty interval.

The pilot contains ten measured compound IDs, including three contextual flavonoids. It does not contain ten condition-matched aglycones. Kaempferol/quercetin have reference structures but no pilot measurements. Apigenin/acacetin is an exact O-methylation graph relationship, but its measurements are incomparable across sources; no solubility ratio is calculated. CP1 therefore completes through the planned narrower-scope route. The small pilot is not a general ML training dataset.

Freeze the four NG2005 compounds as external descriptive case studies if modelling proceeds. Exclude their identities and relevant variants from model development, and audit source/structure overlap before claiming independence. The [holdout register](../data/curation/case_study_holdout.csv) records the current four reference identities; full standardisation/grouping is later work.

The Zhang study is a relevant lead, but its numerical tables have not been inspected here. The publisher search preview describes 13 flavonoids studied in water and 1-octanol; that does not establish an eligible aqueous table for this project. [Publisher record](https://www.sciencedirect.com/science/article/pii/S0167732216328628).

## Broad dataset and model evaluation, subject to CP2

Audit a dated AqSolDB snapshot before deciding the modelling subset. Its publication describes reliability groups and a model-assisted selection rule for some repeated values. Record that selection history and do not present the dataset as a uniform set of independent, condition-matched measurements. [AqSolDB publication](https://www.nature.com/articles/s41597-019-0151-1).

Planned descriptors: molecular weight, calculated logP, polar surface area, H-bond donor/acceptor counts, aromatic proportion, rotatable bonds, and explicitly defined hydroxyl/methoxy counts. Structure parsing, standardisation, descriptor definitions and library versions are later work.

Compare a training-median baseline, ridge regression and one modest random forest. Group duplicates and related structures before splitting, preserve an untouched grouped test set, and audit similarity across splits. Scaling/feature selection must occur within training folds. Check all case-study molecules against all development data before calling them external evaluation.

Primary metric: MAE in log molar solubility. Analyse ranking, measurement disagreement and applicability to the intended comparisons. Freeze numerical acceptance and abstention rules from development evidence before opening test results. Failure to support ranking is an acceptable result; candidate prioritisation is conditional on demonstrated reliability.

## Reproducibility and decision record

Save source identifiers, retrieval dates, release/version, licence, local-file checksums, original/standardised structures, conversion/exclusion rules, split assignments, seeds, software versions, predictions and reports. The initial seed is 42; it is a reproducibility choice, not a scientific finding.

The authoritative step/status ledger is `CHECKPOINT_PLAN.md`. Protocol v1.0 freezes the CP1 narrow scope. Record any later question, endpoint or inclusion-rule changes before the affected analysis; the modelling subset and acceptance criteria are still future decisions. Computational proposals remain untested until the corresponding experiment is performed.
