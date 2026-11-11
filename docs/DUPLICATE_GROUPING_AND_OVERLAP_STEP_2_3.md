# Step 2.3: Duplicate & Stereoisomer Grouping, Case-Study Overlap Audit, and CP2 Feasibility Decision

Completed 11 November 2026. **Checkpoint 2 complete with a Restricted Go decision; proceed to Checkpoint 3 (step 3.1). No model fitting is approved yet.**

## Objectives and methodology

Following standardisation of 7,235 candidates in Step 2.2, Step 2.3 concludes Checkpoint 2 by addressing three core scientific questions:
1. **Can we group related and stereoisomeric structures to prevent data leakage in ML evaluation?**
2. **What is the baseline empirical disagreement in solubility labels attributable purely to 3D stereochemistry?**
3. **Are external case-study compounds strictly unexposed and independent from development data?**

```mermaid
flowchart TD
    A["7,235 Standardised Records"] --> B["Bemis-Murcko Scaffold Clustering"]
    A --> C["2D Connectivity Core Grouping"]
    A --> D["Case-Study Exposure Cross-Reference"]
    B --> E["1,610 Cyclic Scaffolds + 1,753 Acyclics"]
    C --> F["183 Stereoisomer Groups (384 Rows)"]
    D --> G["4 / 4 Case Studies 100% Unexposed"]
    E & F & G --> H["CP2 Decision: Restricted Go for Empirical Saturation Benchmark"]
```

## 1. Duplicate and related structure grouping

Every candidate molecule was analyzed for structural hierarchies:
- **2D Connectivity Core (`connectivity_inchikey_14`):** The first 14 characters of InChIKey, representing atom connectivity, bond topologies, and elemental composition irrespective of stereochemistry or isotopic substitution. There are **7,034 unique connectivity cores** across 7,235 candidates.
- **Bemis-Murcko Scaffolds:** Extracted via `rdkit.Chem.Scaffolds.MurckoScaffold.GetScaffoldForMol`.
  - **1,610 unique cyclic scaffolds** covering 5,482 cyclic molecules.
  - **1,753 acyclic molecules** (classified as `SCAFFOLD_ACYCLIC`).
  - **1,149 singleton scaffolds** (containing only 1 molecule).
  - Largest scaffold family: `c1ccccc1` (benzene core) with 1,360 molecules, followed by biphenyl (170), naphthalene (127), diphenyl ether (124), and cyclohexane (97).

## 2. Stereoisomer label divergence analysis

Across the **183 stereoisomer collision groups** (covering 384 rows sharing identical 2D connectivity cores):
- **Maximum label divergence ($|\Delta \log S|$):** **2.3997** log units (~250-fold solubility difference).
- **Mean label divergence:** **0.2004** log units (~1.6-fold concentration difference).
- **Median label divergence:** **0.0053** log units.
- **Zero divergence ($\Delta = 0$):** **18 groups** had identical reported solubilities across stereoisomers.
- **Large divergence ($\Delta > 1.0$ log unit):** **9 groups** showed greater than a 10-fold difference between stereoisomers.

> [!IMPORTANT]
> **Implication for 2D Molecular Modeling:**
> Standard 2D topological and physicochemical descriptors (e.g. MolWt, MolLogP, TPSA, HBD, HBA) compute identical feature representations for enantiomers. Assigning stereoisomers of the same core to different cross-validation folds would create artificial train/test leakage and impose impossible demands on 2D models. Therefore, grouped cross-validation clustering by `connectivity_group_id` or `scaffold_group_id` is mandatory.

## 3. Case-study exposure and independence register

All 12 compounds from the pilot study registry ([`compound_registry.csv`](../data/curation/compound_registry.csv)) were audited against the 7,235 candidate set, the 9,982 raw AqSolDB export, and all 19,795 prepared source rows ($A$–$I$):

| Compound | Role | AqSolDB Curated | Candidate Pool | Exposure Status | Independence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **apigenin** | Case Study Holdout | Absent | Absent | `unexposed_held_out` | **True** |
| **baicalein** | Case Study Holdout | Absent | Absent | `unexposed_held_out` | **True** |
| **chrysin** | Case Study Holdout | Absent | Absent | `unexposed_held_out` | **True** |
| **luteolin** | Case Study Holdout | `C-2398` | Absent (Quarantined) | `unexposed_held_out` | **True** |
| **acacetin** | Contextual Reference | Absent | Absent | `unexposed_absent` | True |
| **rutin** | Contextual Reference | Absent | Absent | `unexposed_absent` | True |
| **naringenin** | Contextual Reference | Absent | Absent | `unexposed_absent` | True |
| **catechin** | Contextual Reference | Absent | Absent | `unexposed_absent` | True |
| **hesperidin** | Contextual Reference | `A-675` | `A-675` | `candidate_member` | Documented |
| **morin_hydrate** | Contextual Reference | `A-1247` | `A-1247` | `candidate_member` | Documented |
| **kaempferol** | Contextual Reference | Absent | Absent | `unexposed_absent` | True |
| **quercetin** | Contextual Reference | `C-2442` | `C-2442` | `candidate_member` | Documented |

- **100% of case-study holdout compounds** are verified as unexposed and independent from development data.
- The full exposure register is recorded in [`case_study_exposure_register.csv`](../data/curation/case_study_exposure_register.csv).

## 4. Checkpoint 2 feasibility decision

**Decision: Restricted Go.**
- We can build a defensible, reproducible, standardized curation table (7,235 single-component neutral organic compounds) with complete provenance to source tables, no model-assisted or discordant labels, and verified unexposed case-study holdouts.
- However, because the source datasets do not supply pH, temperature, analytical method, or solid-form metadata, this dataset **cannot** be treated as certified intrinsic equilibrium solubility.
- Any model benchmark in CP3 must be framed strictly as:
  *An empirical benchmark predicting reported room-temperature aqueous saturation concentration under heterogeneous conditions, evaluated using grouped splits to prevent leakage.*

## Reproduction

```powershell
& 'D:\Researches\PythonProject\.venv\Scripts\python.exe' -m ai_pharma.grouping build
& 'D:\Researches\PythonProject\.venv\Scripts\python.exe' -m ai_pharma.grouping check
& 'D:\Researches\PythonProject\.venv\Scripts\python.exe' -m unittest discover -s tests -v
```
