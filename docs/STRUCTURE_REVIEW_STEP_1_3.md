# Step 1.3 implementation and interpretation

The completed [CP1 report](../reports/checkpoints/CP1_report.md) explains the scientific decision. This file describes how to reproduce the structure and comparison review.

## Data lineage

1. `data/structures/pubchem/*.json`: original minimal PubChem PUG-REST property responses for 12 named references. URLs, name queries, CIDs and byte hashes are recorded in `pubchem_manifest.json`. These small factual property snapshots are versioned; full research papers remain in the ignored cache.
2. `data/structures/identity_review.json`: reviewed reference identities, expected formula/substituent counts, source identity evidence and explicit limitations. A parent reference is not a certificate for an experimental solid or hydrate.
3. `data/structures/verified_structures.json` and `data/curation/compound_registry.csv`: generated graph checks and canonical isomeric reference SMILES.
4. `data/literature/pilot_extraction.json`: unchanged source transcription. `data/curation/measurement_reviews.json` supplies separate dispositions. The working measurement CSV merges them; only structure/review fields change.
5. `data/curation/pair_review.json`: five reviewed prospective pairs. `comparison_review.csv` and `reports/structure_pair_review.json` are generated checks/results.
6. `data/curation/cp1_decision.json`: explicit narrow-scope decision. It must match the three retained pair IDs and zero validated equilibrium pairs.

PubChem property definitions and access are documented by [PubChem PUG-REST](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest). Reference SMILES/InChIKey values include stereochemical information; formula matching alone is insufficient. The implementation uses the existing RDKit installation and its documented [molecular graph APIs](https://www.rdkit.org/docs/GettingStartedInPython.html).

## Run

```powershell
python -m pip install -r requirements-chemistry.txt
python -m ai_pharma.review build
python -m ai_pharma.review check
python -m ai_pharma.literature build --check
python -m ai_pharma audit
python -m unittest discover -s tests -v
```

The optional dependency is pinned to the verified RDKit distribution version, 2026.3.6. It was already installed in this workspace; no package installation was needed for this step. Standard-library evidence and transcription commands still run without RDKit. Molecular-graph tests are explicitly skipped if it is absent; they were all executed here.

`build` checks the 12 property snapshots and identity annotations, generates reference/pair tables, rebuilds the working CSV through the review overlay, and draws three annotated comparisons. `check` recomputes and compares generated data without rewriting it. Source files are not fetched or changed by these commands. The original-paper verification remains separate.

## Conservative interpretation

`structure_status = verified` in the working CSV means that the documented named molecular reference graph was checked. It does not certify the batch, solid state or mass basis. The original source supplied no SMILES; the frozen source transcription keeps that unknown value, and the working CSV clearly identifies its added PubChem reference in the notes.

`review_status = verified` for the four NG2005 rows means the source transcription and limitations were reviewed for restricted descriptive use. The other 11 rows are `excluded` from the primary comparisons but remain in the evidence file. The independent `ready_for_pair_review` completeness flag still remains false for all records because required conditions/forms or mass bases are unresolved. No reviewed status grants permission to train a model on this pilot.

The exact graph-edit check adds one phenolic OH or methylates one existing phenolic OH and requires the resulting complete graph to equal the target. It does not equate descriptor-count differences with matched chemistry. Symmetry-equivalent edit sites can map to the same target and are reported rather than counted as independent changes.

Only three same-source µM comparisons receive a numerical ratio. Cross-study O-methylation and absent-measurement comparisons receive no numerical difference. The ratios describe the source's reported operational concentrations; there is no causal, equilibrium-validity, independence or significance claim.

CP1 is complete via the documented **narrow** decision. Numerical predictive criteria remain unset until development work at step 3.3; no held-out results have been inspected.
