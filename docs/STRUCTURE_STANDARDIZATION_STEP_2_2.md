# Step 2.2: Consistent Structure Standardisation and Traceable Label Handling

Completed 11 November 2026. **Standardisation complete; proceed to duplicate grouping and case-study overlap at step 2.3. No model fitting is approved. CP2 remains in progress.**

## Methodology and standardisation pipeline

Step 2.2 takes the **7,235 neutral single-component organic compounds** selected during the Step 2.1 audit of the pinned AqSolDB author snapshot (`8e02b548fd9a78778ff89a5aa9a460d1a289cc3a`) and applies consistent, reproducible structure standardisation and concentration conversions without fabricating missing experimental metadata.

The standardisation protocol uses RDKit (2026.03.6) `rdMolStandardize`:
1. **`Cleanup`:** Resolves drawing quirks, normalizes bond representations, and sanitizes molecular valence structures.
2. **`Normalizer`:** Converts functional groups to standard resonance representations (e.g., standard nitro group coordinates, neutralisation of separated charges in zwitterionic phenol/heteroaromatic systems).
3. **`Chem.AssignStereochemistry(cleanIt=True, force=True)`:** Fully assigns tetrahedral and double-bond stereocenters, preserving explicit stereoisomerism.

```mermaid
flowchart LR
    A["Raw Input SMILES (7,235 Candidates)"] --> B["rdMolStandardize.Cleanup"]
    B --> C["rdMolStandardize.Normalizer"]
    C --> D["Assign Stereochemistry"]
    D --> E["Standard Isomeric SMILES & InChIKey"]
    D --> F["Connectivity InChIKey-14 & Stereoisomer Grouping"]
```

## Summary of findings

| Check | Count | Description |
| :--- | ---: | :--- |
| Candidate input rows | 7,235 | Filtered from Step 2.1 provisional intake |
| Standardised records | 7,235 | 100% successfully processed |
| Excluded records | 0 | All 7,235 satisfy single-component neutral organic rules |
| Unique standardised SMILES | 7,235 | Every record has a unique isomeric SMILES |
| Unique standardised InChIKeys | 7,235 | Full 27-character InChIKeys are unique |
| Unique 2D connectivity cores | 7,034 | First 14 characters of InChIKey (carbon/heteroatom skeleton) |
| Stereoisomer collision groups | 183 | Groups sharing identical 2D connectivity with differing stereocenters |
| Total rows in stereoisomer groups | 384 | Covered by `stereoisomer_group_id` (`STEREO_GROUP_001` .. `_183`) |
| Zwitterion-to-neutral InChIKey changes | 2 | `B-1228` and `B-4603` (zwitterions converted to neutral forms) |
| Canonicalised/normalized SMILES | 4,984 | Difference between raw SMILES string and standard isomeric SMILES |
| Condition-verified / model-ready records | 0 / 0 | Heterogeneous labels; no intrinsic-solubility certification |

### Zwitterion normalisation
Two candidate compounds in the raw AqSolDB export were represented with charge-separated zwitterionic forms:
- `B-1228` (`[O-]c1ccc2ccc[nH+]c2c1`): raw InChIKey `XCRPPAPDRUBKRJ-UHFFFAOYSA-N` normalised to neutral `QUUFTOGCVYWGNK-UHFFFAOYSA-N`.
- `B-4603` (`[O-]c1cccc2[nH+]cccc12`): raw InChIKey `GYESAYHWISMZOK-UHFFFAOYSA-N` normalised to neutral `GVNQVWJYDXOLST-UHFFFAOYSA-N`.

Both original and standardised InChIKeys are preserved side-by-side in `aqsoldb_standardised.csv` to ensure complete provenance traceability.

### Stereoisomer and connectivity tracking
All 7,235 candidates possess distinct isomeric SMILES and full 27-character InChIKeys. However, 183 connectivity cores correspond to multiple stereoisomers (384 rows total; max group size 4). Rather than collapsing these stereoisomers during standardisation, they are explicitly catalogued with a `stereoisomer_group_id` (`STEREO_GROUP_001` to `STEREO_GROUP_183`) and `connectivity_inchikey_14`. This ensures that Step 2.3 can group related stereoisomers and prevent cross-split structural leakage.

### Replicate and provenance distribution
AqSolDB's `Occurrences` and `SD` reflect upstream database merges, not independent experimental replicates. We categorize candidate rows by their actual provenance:
- **`G1_single_source` (4,940 rows):** Compound was present in only one of the nine prepared source tables ($A$–$I$).
- **`G1_collapsed_multi_source` (1,734 rows):** Compound appeared across multiple source datasets (e.g. `A-10`, `B-446`, `D-1470`) with rounded/near-identical values that the AqSolDB authors collapsed upstream into an `Occurrences=1, SD=0` record.
- **`G5_consistent_averaged` (561 rows):** Compound with $\ge 3$ occurrences and $\text{SD} \le 0.5$ averaged upstream.

### Concentration conversions and mass basis note
Labels are converted arithmetically without modifying raw values:
- $\log_{10}(\text{mol/L})$: verified finite values ranging from -13.1719 to +2.1377.
- Molar concentration ($\text{mol/L}$): $10^{\text{logS}}$, ranging from $6.73 \times 10^{-14}$ to $1.37 \times 10^{2}$ mol/L.
- Mass concentration ($\text{g/L}$): $10^{\text{logS}} \times M_w$, ranging from $4.36 \times 10^{-11}$ to $2.36 \times 10^{4}$ g/L.

> [!WARNING]
> Because AqSolDB does not supply experimental salt or hydrate stoichiometry, mass concentrations are explicitly annotated as calculated from the *neutral parent molecular weight*.

### Experimental conditions status
All primary condition columns (`endpoint`, `solvent`, `pH`, `temperature_C`, `method`, `solid_form`) remain explicitly marked `"unknown"`. No unmeasured conditions or intrinsic solubility attributes are fabricated.

## Reproduction

```powershell
& 'D:\Researches\PythonProject\.venv\Scripts\python.exe' -m ai_pharma.curation build
& 'D:\Researches\PythonProject\.venv\Scripts\python.exe' -m ai_pharma.curation check
& 'D:\Researches\PythonProject\.venv\Scripts\python.exe' -m unittest discover -s tests -v
```

Outputs generated:
- `data/curation/aqsoldb_standardised.csv`: 7,235 standardised records with provenance, calculated descriptors, and conversions.
- `data/curation/standardisation_exclusions.csv`: zero candidate exclusions.
- `reports/standardisation_audit.json`: machine-readable audit report and checksums.
- `reports/standardisation_audit.md`: rendered human-readable summary.
