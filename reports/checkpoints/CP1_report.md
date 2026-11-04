# Checkpoint 1 report for Melinda

Prepared 4 November 2026. **CP1 complete with a decision to narrow the study.** This is the project's evidence review; it does not record Melinda's approval. The report has not been sent to her.

The present evidence supports **three descriptive hydroxylation comparisons within the Ng et al. four-flavone study**. It does not support a controlled equilibrium-solubility or causal substituent-effect claim. O-methylation is deferred until comparable primary measurements are available. The [frozen protocol v1.0](../../docs/STUDY_PROTOCOL.md) and [checkpoint plan](../../CHECKPOINT_PLAN.md) record this decision.

## Completed work and evidence

Steps 1.1–1.3 established the protocol, reviewed five core full-text papers, transcribed 15 condition-specific measurements covering 10 compounds, and assessed their molecular identities and comparison limits.

Twelve named molecular reference graphs were checked against frozen PubChem property records: SMILES parsing, formula, InChIKey including stereochemistry, neutral single-component structure, and reviewed hydroxyl/methoxy counts. Ten correspond to measured pilot compounds; kaempferol and quercetin are reference-only entries and do not increase the measured count. The source paper explicitly identifies (S)-naringenin; the registry uses stereospecific CID 439246.

Reference graphs identify the named molecules. They do not certify experimental batch identity, stereochemical purity, crystal form, hydrate stoichiometry or calibration mass basis. In particular, the morin reference is the molecular parent, not a verified hydrate composition. All unverified mass bases remain unknown.

The original numerical transcription is preserved unchanged in [pilot_extraction.json](../../data/literature/pilot_extraction.json). Separate [measurement assessments](../../data/curation/measurement_reviews.json) add reference structures and scientific dispositions when rebuilding [the working CSV](../../data/curation/measurements.csv). Original values, units, conditions, uncertainties and source locations are retained.

## Comparison decisions

| Comparison | Verified molecular change | Measurement decision | Reported right/left ratio |
| --- | --- | --- | --- |
| Chrysin → apigenin | Add 4′-OH | Restricted descriptive use within NG2005 | 0.753 |
| Chrysin → baicalein | Add 6-OH | Restricted descriptive use within NG2005 | 6.32 |
| Apigenin → luteolin | Add 3′-OH | Restricted descriptive use within NG2005 | 18.3 |
| Apigenin → acacetin | Change 4′-OH to OCH3 | Blocked: different sources, methods/media/time and unresolved mass basis | Not calculated |
| Kaempferol → quercetin | Add 3′-OH | Blocked: neither has a pilot measurement | Not calculated |

The three ratios are arithmetic descriptions of the original reported µM concentrations, not controlled effects, significance tests or independent experimental replications. The first ratio is below one; an added OH must not be assumed to increase the reported concentration. No uncertainty interval or p-value has been invented from the paper's incompletely specified ± statistic.

![The added OH group is highlighted in green; drawings show the named molecular references.](../figures/CP1_hydroxylation_comparisons.png)

The graph checks require an exact one-step transformation. They reject positional-isomer exchanges or multiple changes even when formula/descriptor counts look similar. See the [comparison table](../../data/curation/comparison_review.csv), [compound registry](../../data/curation/compound_registry.csv) and [machine-readable review](../structure_pair_review.json).

## Why the scope is narrower

NG2005 uses a shared 24 h saturation protocol, but its solubility paragraph does not restate pH, solid forms are not characterised, and a separate stability experiment demonstrates degradation. Its reported intact-compound concentrations cannot establish unqualified intrinsic equilibrium solubility or a causal hydration/crystal-packing mechanism.

The remaining pilot evidence does not resolve those limits. Acacetin is measured by a different 48 h protocol and may also degrade. The morin paper conflicts about measurement temperature and has an unresolved hydrate/calibration basis. Four untreated flavonoid controls have an unspecified operational endpoint. These 11 records remain available for audit but are excluded from the primary comparisons.

There are **three restricted descriptive comparisons and zero validated equilibrium pairs**. This satisfies CP1 through the plan's explicit narrower-scope route; it is not a claim that the original matched-data ambitions were met.

## Verification

- **57 tests passed** on Python 3.14.6, including exact graph edits, stereospecific identity, preserved raw evidence, blocked cross-source ratios, and stale comparison decisions.
- All 12 PubChem property snapshots match their recorded hashes; all 12 molecular graphs pass the reference checks using RDKit 2026.03.6.
- The original-paper check still verifies eight local source hashes, 11 XML numerical cells and four documented visual PDF transcriptions.
- The working evidence audit has no input errors. Its conservative completeness guard still finds zero records ready for unrestricted primary comparison; CP1 completion does not override that guard.
- The annotated figure was inspected visually. No new measurements, model training or candidate ranking were performed.

Reproduce with `python -m ai_pharma.review check`, `python -m ai_pharma.literature build --check`, `python -m ai_pharma.literature verify --require-snapshots`, and `python -m ai_pharma audit`. Molecular-graph work requires the pinned optional dependency in `requirements-chemistry.txt`. The original full-text cache remains outside Git.

## Next action

**Step 2.1:** obtain and audit a dated broad solubility dataset, initially AqSolDB, before selecting any modelling subset. The four NG2005 compounds are explicitly [reserved from model development](../../data/curation/case_study_holdout.csv) if used as external case studies. Identity variants and source overlap still require a complete audit before independence can be claimed.

If the broad data cannot support a defensible benchmark for the narrowed endpoint, the project can remain a rigorous evidence/chemistry case study. A useful discussion for Melinda is whether controlled solubility measurements with degradation and solid-form checks are feasible for a small analogue set.
