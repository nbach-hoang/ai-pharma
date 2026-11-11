# AqSolDB standardisation audit: step 2.2

**Decision: standardisation complete; proceed to step 2.3 for duplicate grouping and case-study overlap review. No model-ready dataset is approved at this stage.**

Input candidate records from step 2.1: **7,235**.
Successfully standardised: **7,235**. Excluded: **0**.
Unique standardised isomeric SMILES: **7,235**. Unique standardised InChIKeys: **7,235**.
Unique 2D connectivity cores (InChIKey-14): **7,034**.
Stereoisomer groups identified: **183** (covering **384** rows, max group size 4).
Condition-verified / model-ready records: **0 / 0**.

## Standardisation transformations

- SMILES canonicalised or normalized: **4,984** / 7,235.
- InChIKey normalized from zwitterion to neutral: **2** records (B-1228, B-4603).
- All candidate structures remain single-component, neutral organic molecules containing exclusively H, C, N, O, P, S, F, Cl, Br, I.

## Replicate and provenance distribution

| Replicate classification | Rows | Description |
| --- | ---: | --- |
| G1_single_source | 4,940 | Unique source measurement in AqSolDB |
| G1_collapsed_multi_source | 1,734 | Present across multiple prepared tables, collapsed upstream due to rounded/identical values |
| G5_consistent_averaged | 561 | Consistent repeat measurements (Occurrences >= 3, SD <= 0.5) averaged upstream |

## Label and concentration ranges

- $\log_{10}(\text{mol/L})$ range: **-13.1719** to **2.1376816201**.
- Molar solubility range: **6.7313e-14** to **1.3730e+02** mol/L.
- Mass solubility range: **4.3600e-11** to **2.3636e+04** g/L (calculated from neutral parent molecular weight).

## Experimental condition status

All six primary condition fields (`endpoint`, `solvent`, `pH`, `temperature_C`, `method`, `solid_form`) remain explicitly marked `unknown` across all 7,235 records. No missing experimental metadata have been fabricated.

**Next: step 2.3**, group duplicate/related structures, evaluate stereoisomers, and complete cross-source and case-study overlap audits before deciding if an ML benchmark is defensible.
