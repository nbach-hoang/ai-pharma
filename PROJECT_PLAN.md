# A focused AI pharma research project

**Current execution plan:** [CHECKPOINT_PLAN.md](CHECKPOINT_PLAN.md) tracks the active flavonoid-solubility study and its verified progress. The DPP-4 proposal below remains an earlier alternative.

**Revised direction:** The current recommendation centres on chemistry: see [Chemistry-guided evaluation of natural-product solubility](D:/Researches/PythonProject/ai-pharma/CHEMISTRY_PROJECT_PLAN.md). The DPP-4 proposal below is retained as an earlier alternative.

Prepared for Ngoc Bach · 3 November 2026

**Working title:** Can we trust the prediction? Evaluating machine learning for natural-product prioritisation against human DPP-4.

**Status:** Research proposal and implementation plan. No screening model has been built, experimental dataset curated, or candidate compound selected.

## 1. The proposed project

Study **DPP-4 inhibition**, a mechanism relevant to type 2 diabetes. First test whether a small machine-learning model can predict existing experimental measurements for unfamiliar compounds. Then apply the evaluated method to a manageable natural-product library and produce evidence-linked dossiers for up to five compounds worth discussing for laboratory testing.

The main research question is:

> How well does a model trained on curated human DPP-4 inhibition measurements generalise to different molecular scaffolds, compared with a simple molecular-similarity baseline, and which COCONUT compounds are sufficiently supported by that model to justify follow-up?

Here, a molecular scaffold means the central framework of a molecule. Generalisation means predicting compounds beyond the examples used to train the model. A natural product can receive a prediction without that prediction being reliable; identifying that boundary is part of the research.

**Why this target:** ChEMBL identifies human DPP-4 as the single-protein target CHEMBL284. DPP-4 inhibition already has a clinical rationale in diabetes, giving the study a clear biological anchor. This does not establish that any proposed natural product is an effective treatment. [Human DPP-4 target record](https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284); [primary DPP-IV assay study and biological context](https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/fft2.51).

**A useful research angle:** Polyphenols can interfere with fluorescence-based DPP-IV assays. Candidate review should therefore consider how an activity measurement was obtained and how it could be confirmed with a different readout. The published interference findings concern particular compounds and conditions; they do not mean all polyphenols are false positives. [Dirimanov and Högger, 2020](https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/fft2.51).

The scientific contribution would be a transparent benchmark, an analysis of prediction reliability, and a carefully justified shortlist. Novelty of any individual compound would require a separate literature and prior-art search.

## 2. How this builds on Melinda's example

Keep the staged workflow, reproducible data handling, human review, and per-compound reports. Add an explicit test against measured activity before making predictions on unmeasured compounds.

For this project, molecular weight, polarity, lipophilicity, and similar descriptors are **developability flags**. They describe molecular properties and can help frame later experiments. They do not by themselves establish a feasible human dose, safety, exposure at the target, or therapeutic efficacy. This is a limitation inferred from the information shown in the supplied diagram; the underlying HIBISCUS methods were not provided for review.

A Delivery Burden Index could be discussed later if its formula and validation are available. It is not needed to answer the proposed first research question. LLMs can help organise literature with checked citations; agreement between models does not supply an experimental activity measurement.

## 3. Methodologies and tools

| Approach | What it does | Role in this project |
| --- | --- | --- |
| Molecular similarity | Compares a candidate with molecules whose activities are already measured | Essential baseline; provides a concrete nearest measured analogue |
| Supervised machine learning | Learns a relationship between molecular features and measured inhibition | Main experiment; one modest random-forest model |
| Molecular docking | Proposes poses and scores in a protein binding site | Optional later extension; requires its own validation against known ligands and does not establish efficacy |
| ADME/property assessment | Describes properties related to absorption, distribution, metabolism, and excretion | Basic descriptor flags in version 1; predicted properties remain predictions |
| LLM-assisted literature review | Helps locate and summarise reported evidence | Optional aid; verify structures, references, and claims manually |

**Suggested stack:** Python, pandas, RDKit, scikit-learn, matplotlib, and Jupyter. A small fingerprint model is intended to run on an ordinary laptop CPU; actual runtime depends on the final dataset and model settings. No paid model API is required for the proposed core study.

RDKit supplies molecular fingerprints, descriptors, and similarity calculations. Scikit-learn supplies the proposed random-forest regressor. [RDKit guide](https://www.rdkit.org/docs/GettingStartedInPython.html); [RandomForestRegressor documentation](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html).

## 4. The three data sources have different jobs

| Source | Purpose | Important distinction |
| --- | --- | --- |
| ChEMBL | Experimental human DPP-4 activity measurements for training and evaluation | A target-associated record is not automatically a usable training example |
| COCONUT | Natural-product structures and available provenance for screening | A database structure does not automatically have measured DPP-4 activity |
| PubChem | Cross-reference identifiers, structures, synonyms, and selected supporting records | Cross-listed measurements must not be counted as independent experiments |

Use a dated COCONUT bulk release and a reproducibly selected pilot of **5,000 eligible unique structures**, or all eligible structures if fewer. Record the selection rule and seed. A pilot is a sampled study, not a claim to have screened the full database. Bulk snapshots simplify reproducibility; the current official API documentation requires authentication. [COCONUT downloads](https://coconut.naturalproducts.net/download); [official API documentation](https://steinbeck-lab.github.io/coconut/api-documentation.html).

Use ChEMBL's documented data services or a versioned export. If using PubChem enrichment, cache results and obey its request limits; its tutorial requests no more than five requests per second. [ChEMBL web services](https://chembl.gitbook.io/chembl-interface-documentation/web-services/chembl-data-web-services); [PubChem PUG-REST tutorial](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest-tutorial).

**Feasibility still to verify:** A usable count of unique, comparable human DPP-4 IC50 compounds has not been established. Public target records support investigating the target, but a data audit must precede a firm commitment to modelling.

## 5. Step-by-step study design

### Step 1 — Write a one-page protocol

Specify human DPP-4, biochemical inhibition, the IC50 endpoint, the candidate-library selection, and the comparison methods before model evaluation. IC50 is the concentration producing 50% inhibition under the specified assay conditions.

Read three to five relevant original papers and inspect their methods. Record enzyme source, substrate, readout, and whether the reported effect is directly measured on the enzyme. Establish what an eventual confirming experiment would need.

**Output:** A fixed question, inclusion rules, intended metrics, and an initial evidence table.

### Step 2 — Audit experimental data

Start with exact, positive standardised IC50 values in nM for CHEMBL284. Keep molecule, assay, and document identifiers. Retrieve assay metadata and join it to activities by assay ID to inspect direct human single-protein assignment and biochemical context.

Prefer target-assignment confidence 9; this is confidence in the assay-to-target mapping, not a guarantee of experimental quality. Inspect validity and duplicate flags. Do not pool IC50 with Ki, EC50, percent inhibition, or cellular endpoints. These choices follow the distinctions documented by ChEMBL. [Official assay/activity documentation](https://chembl.gitbook.io/chembl-interface-documentation/frequently-asked-questions/chembl-data-questions); [ChEMBL data checks](https://chembl.blogspot.com/2020/10/data-checks.html).

Report raw rows, unique parent compounds, assays, documents, scaffold groups, potency range, and exclusions. As a planning preference, aim for several hundred or more usable independent compounds across multiple chemical series. This is not a universal adequacy threshold: diversity and assay comparability matter alongside sample size.

**Decision:** Continue only if the data can support meaningful grouped evaluation. If they cannot, narrow the assay context or write up the data limitation before considering another target. Do not rescue sample size by silently mixing incompatible measurements.

**Output:** Data-audit table and a documented decision to proceed or revise scope.

### Step 3 — Clean structures and define labels

Use one documented standardisation procedure for both datasets. Retain original structures; log invalid structures, mixtures, parent/salt handling, stereochemistry, and any tautomer policy. The official ChEMBL structure pipeline is an available starting point. [ChEMBL Structure Pipeline](https://github.com/chembl/ChEMBL_Structure_Pipeline).

Group duplicate structures before splitting. Keep stereochemical variants in the same evaluation group where needed to prevent near-identical structures crossing the split. Inspect repeated measurements in their assay context. Aggregate only comparable measurements, document the rule, and flag large disagreements; do not average incompatible assays without review.

For comparable IC50 measurements, define:

`pIC50 = 9 - log10(IC50 in nM)`

For example, 1,000 nM becomes 6 and 100 nM becomes 7. Higher pIC50 means stronger measured inhibition under the relevant conditions. The logarithm makes concentration ranges easier to model.

**Output:** A modelling table, a separate measurement/provenance table, and an exclusion log.

### Step 4 — Set up a fair comparison

Generate Morgan fingerprints with one recorded configuration, initially radius 2 and 2,048 bits. These encode local molecular patterns as numerical features. Compare:

1. A constant predictor using the training-set median pIC50.
2. A nearest-neighbour predictor using the measured activity of the most similar training molecule under Tanimoto similarity, with a fixed rule for ties.
3. A modest random-forest regressor using the fingerprints.

Reserve approximately 20% of compounds as an untouched scaffold-grouped test set. Tune on grouped cross-validation within the remaining data. Actual split proportions depend on group sizes; save the exact assignments. Avoid a large hyperparameter search.

Scaffold grouping is a practical starting point supported by molecular-ML benchmarking. It is not proof of chemical independence, because different scaffolds can still be similar. Report nearest-training-neighbour similarity for test compounds. A cluster-separated sensitivity analysis is a useful extension if time permits. [MoleculeNet](https://arxiv.org/abs/1703.00564); [Guo et al., 2024 preprint, studied on NCI-60 datasets](https://arxiv.org/abs/2406.00873).

**Output:** Reproducible baseline and ML training results using saved data groups.

### Step 5 — Evaluate reliability before screening

Make mean absolute error in pIC50 the primary prediction metric. Also report Spearman rank correlation, which asks whether stronger measured inhibitors tend to receive higher predictions. Compare methods on exactly the same held-out compounds.

Report variability across development folds and an uncertainty estimate for the final comparison, preferably resampling scaffold groups. Inspect error by similarity to training molecules and by assay/document where sample sizes permit. An error of one pIC50 unit corresponds to a tenfold concentration difference.

Use development data to define any reliability categories or abstention rules, then freeze them before final testing. Before opening the test set, record numerical go/no-go criteria for absolute prediction error, ranking performance, and the minimum supported coverage needed for a useful pilot. Justify those criteria using measurement disagreement, development results, and the intended prioritisation task; there is no universal acceptable error or similarity cutoff. Forest-to-forest or tree-to-tree variation is not automatically a calibrated confidence interval.

**Decision:** If ML fails to improve on the simple baselines, report that finding. A similarity-only prioritisation is an acceptable outcome if that method independently meets the predefined reliability criteria; otherwise restrict or stop candidate ranking. A shortlist should not be forced from an unreliable method. If you revise the method after inspecting test results, label that work exploratory and seek a new independent evaluation.

**Output:** Measured-versus-predicted plot, method-comparison table, similarity/error plot, and a statement of supported use.

### Step 6 — Screen the COCONUT pilot

Apply the identical structure handling and feature generation. Identify overlaps with the complete labelled dataset, including test compounds, and keep known measured molecules separate from prospective candidates. For the prospective run, the chosen model may be refitted on all curated labelled data after evaluation; retain the original evaluation results and record the refit.

For each candidate, record its prediction, nearest labelled analogue, similarity, relevant property ranges, and reliability category. Check whether candidate chemistry resembles the chemical space where performance was evaluated. Report unsupported predictions separately and count how many compounds fall outside supported space.

Compute molecular weight, calculated logP, TPSA, hydrogen-bond donors/acceptors, rotatable bonds, and structural alerts as review fields. Avoid presenting a property-rule pass as proof of safety or oral suitability. PAINS alerts should prompt investigation; a primary study cautions against treating them as automatic rejection rules. [Phantom PAINS](https://pmc.ncbi.nlm.nih.gov/articles/PMC5411023/).

**Output:** An annotated pilot-screen table with known compounds, supported predictions, and unsupported predictions clearly identified.

### Step 7 — Review up to five candidates

Inspect roughly the top 20 supported candidates, then choose up to five with distinct scaffolds where the evidence supports doing so. Keep prediction, similarity support, molecular properties, and experimental concerns as separate columns. Document the final selection rule and all human exclusions.

For each dossier include:

- COCONUT ID, structure, structure key, and verified PubChem cross-reference where available.
- Predicted activity, reliability category, and closest measured analogue with its original evidence.
- Molecular properties and specific structural or assay-interference concerns.
- Literature search result for existing DPP-4 evidence, with search date and checked references.
- Evidence for source-organism annotation where a plant-specific claim is made.
- Availability or procurement status, explicitly marked unknown unless checked.
- A proposed confirming experiment and the main reasons the prediction might fail.

No prior evidence found in a documented search does not establish global novelty. If a compound already has target measurements, present it as a known reference or rediscovery rather than a newly predicted hit.

**Output:** Zero to five justified candidate dossiers; fewer candidates can be the appropriate result.

### Step 8 — Specify experimental follow-up and report

Discuss a purified human DPP-4 concentration-response assay with an appropriate positive control and solvent controls. Include checks for fluorescence effects or other detection interference, and propose confirmation using an orthogonal readout, such as a suitable chromatographic substrate/product assay. Exact assay selection requires the experimental collaborator's expertise and resources.

After confirmed activity, selectivity against related enzymes such as DPP-8/9 and relevant cellular effects could become follow-up questions. These are beyond the first computational study. Human dosing conclusions would require substantial additional pharmacokinetic and safety evidence.

**Output:** A short report, figures, reproducible project files, candidate dossiers, and a proposed validation experiment. Computational candidates remain hypotheses until experimentally tested.

## 6. A six-week part-time schedule

This is a planning estimate of about five to eight hours per week, adjustable around coursework. Data access or curation problems may extend it.

| Week | Focus | Reviewable result |
| --- | --- | --- |
| 1 | Target reading, protocol, small data audit | One-page question; decision on usable data |
| 2 | Full selected data retrieval and curation | Clean table, exclusion log, data summary |
| 3 | Fingerprints, grouped splits, baselines and ML | Reproducible comparison on development data |
| 4 | Frozen evaluation and reliability analysis | Test metrics, plots, documented screening decision |
| 5 | COCONUT pilot and candidate literature review | Annotated screen; provisional dossiers if justified |
| 6 | Refine dossiers, discuss experiments, write report | Complete study package and five-minute explanation |

**First working session:** Read the human target entry and the original interference paper, draft a five-sentence protocol, and inspect a small sample of ChEMBL activity/assay records. The immediate goal is to understand the labels and their limitations.

## 7. Reproducibility checklist

Save data-release identifiers, retrieval dates and queries, raw-file checksums, source citations, exclusion reasons, structure-handling settings, library-sampling rule, fingerprint configuration, split assignments, random seeds, software versions, model settings, predictions, and metrics. Keep raw data separate from derived files.

The finished workflow should support a documented sequence from a saved data snapshot to the reported figures and tables. A notebook can explain the analysis, while reusable functions or scripts perform repeated steps. Record adaptations from existing projects and respect source licences and attribution requirements.

## 8. Learning resources and potential extensions

Start with the author's [TeachOpenCADD collections](https://projects.volkamerlab.org/teachopencadd/talktorials.html): T001 for ChEMBL acquisition, T004 for similarity, T007 for machine learning, and T013 for PubChem. Use these as learning material and cite adapted work. The scaffold grouping, assay audit, applicability analysis, and candidate reasoning are choices this study must document for its own data.

If inflammation is the preferred biological area, COX-2 is an alternative to investigate, with COX-1 selectivity and assay matching becoming central design questions. Changing target would require a new data audit; the DPP-4 plan should not be transferred without checking those details.

A hibiscus-only case study could be added after the general workflow works, provided species annotations are traceable and the eligible set is informative. Docking is another possible extension after suitable structures, reference ligands, and a validation protocol have been assessed. Neither extension is needed for the core benchmark.

## 9. What makes this useful for an application

The project can provide concrete evidence of formulating a research question, evaluating original literature, cleaning scientific data, comparing computational methods, recognising model limitations, and proposing an experiment. Its value depends on the work completed and how clearly it is explained; reviewer response cannot be guaranteed.

A defensible eventual claim would be: “I developed and evaluated a reproducible natural-product screening workflow for human DPP-4, compared prediction methods on held-out chemical frameworks, and documented where predictions were sufficiently supported for further investigation.” Use that wording only after completing the corresponding work.

Two useful points to discuss with Melinda are whether metabolic disease fits her interests and whether she or a collaborator has access to a suitable biochemical assay. Those answers can refine the biological context and experimental follow-up without expanding the initial computational scope.

## 10. Current evidence and access limits

Official database documentation, target records, original methods papers, and an original DPP-IV interference study informed this proposal. The supplied diagram was treated as an example workflow, not a validated description of the underlying unpublished methodology.

No bulk database has been downloaded and no clean activity count has been verified. A direct ChEMBL API data audit could not be completed in this session because the endpoint was inaccessible through the available routes. API access, final dataset size, compound availability, and any biological activity remain implementation-stage checks. All library sizes, timings, and shortlist counts in this document are proposed scope, not completed results.
