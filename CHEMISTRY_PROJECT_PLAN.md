# Chemistry-guided evaluation of natural-product solubility

**Implementation and progress:** See [CHECKPOINT_PLAN.md](CHECKPOINT_PLAN.md) for current evidence. Steps 1.1–1.3 are complete; CP1 narrowed the study to three descriptive hydroxylation comparisons and deferred O-methylation. The [CP1 report](reports/checkpoints/CP1_report.md) and protocol v1.0 govern the next work. The proposal below is retained as the original rationale.

CP1-CP6 have closed through the documented restricted/no-go route. The forest passes the coarse empirical benchmark; confident positional ranking is unsupported. CP5 produced five evidence-led measurement proposals, not a COCONUT screen. CP6 compiled the final report and reproduced the workflow. See the checkpoint ledger and final report. Controlled experiments remain proposed.

Revised recommendation for Ngoc Bach · 3 November 2026

**Working title:** How do hydroxylation and O-methylation affect flavonoid solubility? A study combining chemical reasoning, experimental literature, and interpretable machine learning.

**Status:** Proposed research plan. No new data analysis, model training, chemical synthesis, or experimental validation has been performed.

## 1. The research question

> For closely related flavonoids, how do the number and position of hydroxyl and methoxy groups relate to measured aqueous solubility, and can a simple structure–property model reproduce those differences?

This puts molecular chemistry at the centre. The main result should explain particular structural comparisons, including cases where a prediction fails. Machine learning supports that analysis.

The pharmaceutical connection is physicochemical optimisation: identifying compounds or structural modifications worth investigating for improved solubility. Biological potency would remain a separate question, so the output is a shortlist for property testing rather than validated therapeutic compounds.

## 2. The chemistry you would investigate

| Chemical feature or change | What to examine |
| --- | --- |
| Adding a phenolic hydroxyl group | Changes to hydration, intermolecular hydrogen bonding, ionisation, and crystal interactions |
| Changing Ar–OH to Ar–OCH3 | Loss of an H-bond donor, changes to lipophilicity, steric effects, and packing |
| Moving an OH group | Whether positional isomers differ in intramolecular hydrogen bonding or packing |
| Flavone versus related saturated frameworks | Changes to planarity, flexibility, and possible solid-state organisation |

The central physical-chemistry idea is that dissolution depends on both leaving the solid phase and becoming stabilised in solution. Greater affinity for water does not by itself determine the overall solubility. A structure-only model may miss solid-state effects. [Original study combining chemical theory and solubility modelling](https://pmc.ncbi.nlm.nih.gov/articles/PMC3965570/).

Useful starting comparisons include apigenin/luteolin and kaempferol/quercetin for hydroxylation, followed by a carefully verified O-methylated analogue pair if comparable measurements are available. Verify each actual substitution pattern and measurement before treating it as a matched comparison.

There is experimental precedent: a primary study measured the solubility of 13 flavonoid aglycones and examined substituents, ring connectivity, and saturation. This means a simple repetition of the reported trends is not sufficient to claim novelty. The proposed contribution is a reproducible data audit and an evaluation of when predictive models capture or miss those trends. [Zhang et al., Journal of Molecular Liquids, 2017](https://doi.org/10.1016/j.molliq.2016.11.036).

## 3. Data and computational methods

**Measured solubility:** Start by auditing AqSolDB and original flavonoid papers. AqSolDB provides 9,982 compounds assembled from nine publicly available datasets. It is a useful broad training resource, but it is not a uniform collection of intrinsic solubility measurements under one set of conditions. [Authors' dataset](https://doi.org/10.7910/DVN/OVHAW8); [original publication](https://doi.org/10.1038/s41597-019-0151-1).

Record the endpoint, units, solvent composition, pH, temperature, measurement method, solid form, and source wherever available. Distinguish equilibrium solubility from kinetic solubility. Intrinsic solubility concerns the neutral species; apparent or total solubility can include ionised species. Missing conditions must remain marked unknown. Heterogeneous solubility data require careful curation. [Primary solubility-curation study](https://www.nature.com/articles/s41597-022-01154-3).

**Structures:** Use COCONUT to identify flavonoids and available natural-product provenance, with PubChem as a structure/identifier cross-reference. These resources do not automatically provide suitable experimental solubility labels. Save the database release and candidate-selection rule. [COCONUT downloads](https://coconut.naturalproducts.net/download); [PubChem access documentation](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest-tutorial).

**Tools:** Python, pandas, RDKit, scikit-learn, and matplotlib. Calculate molecular weight, calculated logP, polar surface area, H-bond donors/acceptors, aromatic proportion, rotatable bonds, and chemically defined OH/methoxy counts. These are model inputs and descriptive quantities, not direct measurements of crystal packing or hydration free energy. [RDKit guide](https://www.rdkit.org/docs/GettingStartedInPython.html).

Compare a constant predictor, a small linear or ridge-regression model, and one random-forest model. An interpretable linear model has precedent in Delaney's ESOL work; an RDKit-based adaptation should be identified as an adaptation because descriptor implementations can differ. [Delaney's original paper](https://pubmed.ncbi.nlm.nih.gov/15154768/).

## 4. Step-by-step plan

### Week 1 — Establish the chemical comparisons

Read original experimental papers and sketch the structures. Build a pilot table of approximately 10–20 measured compounds, subject to accessible data. Identify at least three potentially informative structural comparisons, and check whether each pair was measured under comparable conditions.

**Decision:** If comparable pair data are too sparse, narrow the study to well-documented chemical case studies and clearly label any additional predicted comparisons. Do not treat a small literature collection as sufficient to train a general ML model.

**Output:** A focused question, annotated structures, source table, and endpoint definition.

### Week 2 — Curate a modelling dataset

Audit the broader experimental dataset for a sufficiently comparable subset. Preserve source metadata and original structures. Standardise structures consistently, check units, and group duplicate structures before splitting. Keep salts, stereochemical variants, and alternative solid forms traceable; do not silently merge different experimental quantities.

Represent the chosen target as log10 molar solubility, with the endpoint definition stated. A one-unit difference corresponds to a tenfold concentration difference. Deduplicate the literature case-study set against all model-development data if using it as an external evaluation.

**Output:** Clean modelling table, exclusions, and an explicit list of which case studies are independent of training.

### Week 3 — Build and test the models

Use an untouched scaffold-grouped test set and grouped cross-validation for development. Save all split assignments. Audit molecular similarity across splits because distinct scaffolds can still be similar. Fit scaling and feature selection only within training folds. Compare methods using mean absolute error in log solubility on the same held-out compounds. [MoleculeNet](https://arxiv.org/abs/1703.00564); [original preprint examining scaffold-split limitations](https://arxiv.org/abs/2406.00873).

Before opening test results, define acceptable error and applicability criteria for the intended comparisons. A prediction difference smaller than the model's uncertainty cannot support a confident claim that one analogue is more soluble.

**Output:** Baseline comparison, held-out predictions, and a statement of where the model is useful.

### Week 4 — Explain three chemical case studies

For each structural comparison, show measured values under stated conditions, descriptor changes, predictions, and errors. Discuss plausible explanations involving hydration, ionisation, intramolecular hydrogen bonding, and solid-state effects. Mark each explanation as directly supported, plausible, or unresolved.

Feature importance and regression coefficients describe model behaviour; correlated descriptors do not establish a causal mechanism. Stronger mechanistic claims require independent evidence, such as solid-form characterisation or a controlled experiment.

**Output:** Three annotated structure comparisons and a chemical discussion of model successes and failures.

### Week 5 — Evaluate a focused natural-product set

Apply the supported method to approximately 20–50 flavonoids selected reproducibly from COCONUT. Check structural similarity and property ranges against the training data. Separate already measured compounds from prospective predictions.

Choose up to three to five compounds or explicitly specified analogue comparisons for possible solubility measurements. Prefer clear chemical reasoning, supported predictions, and practical experimental comparisons. Proposed virtual modifications must remain separate from confirmed database compounds, and do not imply that a transformation is synthetically straightforward.

**Output:** A small annotated candidate table. Fewer or zero supported candidates is an acceptable outcome.

### Week 6 — Prepare the research report

Produce the reproducible analysis, chemical figures, three case studies, and a proposed confirming experiment. With a suitable collaborator, a comparison could use an equilibrium-solubility protocol at controlled pH and temperature, analytical quantification, checks for degradation, and documentation of the solid material. The exact method depends on facilities and compound properties.

**Output:** A concise report and a five-minute explanation of the chemical question, evidence, computational results, and remaining uncertainties.

## 5. Optional extensions

- **Acid–base chemistry:** Add pH-solubility calculations only when suitable pKa and intrinsic-solubility evidence exist. For polyprotic phenols, justify the speciation model. A model trained on unspecified-pH data cannot supply validated pH curves.
- **Thermodynamics:** If comparable multi-temperature measurements are available, investigate apparent dissolution enthalpy using an appropriate van't Hoff analysis. Check assumptions about temperature range, solid form, and degradation.
- **Medicinal chemistry:** After property evaluation, connect a selected scaffold to a defined biological assay using separate activity evidence. Improved solubility alone does not demonstrate improved potency or exposure.

## 6. Scope and success

Allow roughly six part-time weeks, with timing dependent on data access and curation. Save source records, retrieval dates, endpoint definitions, original and standardised structures, exclusions, descriptor settings, software versions, split assignments, model settings, and predictions.

Success means explaining a set of chemical comparisons rigorously and showing how well a simple computational model supports them. A failure to predict a particular structural change can be a useful finding if its evidence and limits are documented. The literature already contains flavonoid structure–solubility studies; a novelty claim would need a further search around the final question.

The initial task is the Week 1 data audit. No clean, condition-matched flavonoid dataset or candidate shortlist has yet been established.
