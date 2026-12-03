# Model preparation and grouped splits (step 3.1)

The current implementation addendum is [model_split_policy.json](../config/model_split_policy.json), dated 3 December 2026. It supersedes the *conditional modelling status* of the historical CP1 protocol only: CP2 permits a restricted empirical benchmark. It does not change the frozen CP1 chemical question or measurement evidence.

## Reproduce

```powershell
python -m ai_pharma.model_split build
python -m ai_pharma.model_split check
python -m unittest discover -s tests
```

Run with the pinned RDKit version in requirements-chemistry.txt. The build refuses to overwrite changed frozen outputs; check rebuilds all bytes for comparison. Source and output hashes are stored in reports/model_split_audit.json.

## Method and boundaries

- Compute nine fixed descriptors from standardized molecular graphs, with hydroxyl and methoxy groups counted by unique oxygen matches. No data-fitted transformation or selection is used here. The definitions (including excluded acyl groups) are in the policy.
- Use connected components of shared 14-character connectivity keys and shared nonempty Bemis-Murcko scaffolds. Acyclic compounds are grouped by connectivity; an absent ring scaffold is not an equivalent framework. Allocate the largest component to development fold 0, then assign other components in size order to the partition with greatest row-count deficit using deterministic SHA-256 seed ties. No labels inform assignments.
- Use five validation folds, each against the other four development folds. The test structures are compared to all development structures; their labels are not evaluated. The reserved case compounds are independently checked by reference connectivity and compared against development fingerprints.
- Similarity is an audit, not a hard novelty guarantee. A fixed bit fingerprint can be identical for different homologues. Cyclic scaffold and connectivity exclusion do not guarantee dissimilar chemistry or independent experimental sources.
- All 7,235 benchmark feature rows have a frozen assignment; no model results or per-record experimental-condition validation is implied. The split geometry is intentionally imperfect: one full benzene-scaffold fold, no benzene scaffold in the test, and some highly similar cross-partition analogues.

See [CP3 progress](../reports/checkpoints/CP3_progress.md) for the exact counts and verification.
