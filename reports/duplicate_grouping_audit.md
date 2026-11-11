# Duplicate & stereoisomer grouping audit: step 2.3

**Decision: Checkpoint 2 complete with a Restricted Go decision. Proceed to CP3 with empirical room-temperature saturation benchmark scope.**

Standardised candidate records grouped: **7,235**.
Unique 2D connectivity cores (`connectivity_inchikey_14`): **7,034**.
Unique Bemis-Murcko cyclic scaffolds: **1,610** (covering **5,482** molecules).
Acyclic molecules (no ring framework): **1,753**.

## Stereoisomer label divergence analysis

Across the **183** stereoisomer collision groups (384 rows sharing identical 2D connectivity):
- Maximum label difference ($|\Delta \log S|$): **2.3997** log units.
- Mean label difference: **0.2004** log units (~1.6-fold concentration difference).
- Median label difference: **0.0053** log units.
- Groups with identical reported solubility ($\Delta = 0$): **19**.
- Groups with large divergence ($\Delta > 1.0$ log unit, >10-fold): **9**.

> [!IMPORTANT]
> Because standard 2D topological descriptors cannot distinguish enantiomers, stereoisomers must be clustered within the same fold during CP3 evaluation to avoid assigning identical descriptor vectors to conflicting train/test splits.

## Bemis-Murcko scaffold distribution

- Singleton scaffolds (only 1 molecule): **1,149**.
- Largest scaffold family: `c1ccccc1` (benzene core) with **1,360** compounds.
- Top cyclic scaffold families: benzene (1,360), biphenyl (170), naphthalene (127), diphenyl ether (124), cyclohexane (97).

## External case-study exposure and independence

| Compound | Role | Exposure status | Candidate matches | Curated matches | Independence |
| --- | --- | --- | --- | --- | --- |
| apigenin | case_study_holdout | unexposed_held_out | none | none | Verified independent |
| baicalein | case_study_holdout | unexposed_held_out | none | none | Verified independent |
| chrysin | case_study_holdout | unexposed_held_out | none | none | Verified independent |
| luteolin | case_study_holdout | unexposed_held_out | none | C-2398 | Verified independent |
| acacetin | contextual_reference | unexposed_absent | none | none | Verified independent |
| rutin | contextual_reference | unexposed_absent | none | none | Verified independent |
| naringenin | contextual_reference | unexposed_absent | none | none | Verified independent |
| catechin | contextual_reference | unexposed_absent | none | none | Verified independent |
| hesperidin | contextual_reference | candidate_member | A-675 | A-675 | Present in candidates |
| morin_hydrate | contextual_reference | candidate_member | A-1247 | A-1247 | Present in candidates |
| kaempferol | contextual_reference | unexposed_absent | none | none | Verified independent |
| quercetin | contextual_reference | candidate_member | C-2442 | C-2442 | Present in candidates |

- **All 4 case-study holdout compounds** (`apigenin`, `baicalein`, `chrysin`, `luteolin`) are **100% unexposed** from candidate development data.
- Three contextual flavonoids (`hesperidin` A-675, `morin` A-1247, `quercetin` C-2442) are documented in the candidate pool for tracking.

## Milestone CP2 decision

**Decision: restricted_go_for_empirical_saturation_benchmarking**

*The 7,235 candidates form a clean, standardised, neutral organic set with traceable provenance and unexposed case-study holdouts. Because experimental conditions remain uncharacterised literature values, CP3 modeling must be framed strictly as an empirical benchmark of reported room-temperature aqueous saturation concentration with mandatory grouped evaluation, not thermodynamic intrinsic equilibrium solubility.*

Approved model-ready records: **0**. No models have been fitted.

**Next:** Proceed to Checkpoint 3, Step 3.1: calculate fixed molecular descriptors and freeze grouped cross-validation splits.
