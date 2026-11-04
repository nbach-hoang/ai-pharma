# Original source files

Eight original paper PDF/XML files are cached locally under `snapshots/`. Their URLs, hashes and licences (where verified) are recorded in `source_manifest.json`. No broad modelling dataset has been downloaded.

The complete `snapshots/` cache, including extracted article text, is excluded from Git. The repository contains the manifest and the small, attributed factual measurement transcription. Retrieve permissible original files in a new checkout with `python -m ai_pharma.literature snapshots --fetch`; check cached hashes with `python -m ai_pharma.literature snapshots`.

Keep future source files unchanged. Record their project-relative path and SHA-256 in the registry or linked manifest, with retrieval date, release/version, original URL and licence. Keep extracted/cleaned tables separately. Respect source access conditions and do not redistribute restricted full-text papers. A changed download checksum requires a source-version review.
