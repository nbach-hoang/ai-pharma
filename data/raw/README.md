# Original source files

Step 2.1 added the committed, unchanged CC0 AqSolDB author snapshot under `aqsoldb/`, with eighteen source/provenance artifacts in `aqsoldb_manifest.json`. Its data licence and the upstream code's MIT notice are retained. See `docs/DATASET_AUDIT_STEP_2_1.md` and `THIRD_PARTY_NOTICES.md`. This dataset acquisition is separate from the ignored full-paper cache described below.

The eight original pilot-paper PDF/XML files are pinned in `source_manifest.json` and cached locally under `snapshots/`. Step 2.1 also cached the AqSolDB paper XML, described separately in `aqsoldb_manifest.json`. The fixed broad dataset is present under `aqsoldb/`; its provisional intake is not yet a modelling dataset.

The complete `snapshots/` cache, including extracted article text, is excluded from Git. The repository contains the manifest and the small, attributed factual measurement transcription. Retrieve permissible original files in a new checkout with `python -m ai_pharma.literature snapshots --fetch`; check cached hashes with `python -m ai_pharma.literature snapshots`.

Keep future source files unchanged. Record their project-relative path and SHA-256 in the registry or linked manifest, with retrieval date, release/version, original URL and licence. Keep extracted/cleaned tables separately. Respect source access conditions and do not redistribute restricted full-text papers. A changed download checksum requires a source-version review.
