# Third-party data and source material

## AqSolDB

Dataset: Sorkun, M. C., Khetan, A. & Er, S. (2019), *AqSolDB, a curated reference set of aqueous solubility and 2D descriptors for a diverse set of compounds*, Scientific Data 6, 143. [Paper](https://doi.org/10.1038/s41597-019-0151-1); [dataset DOI](https://doi.org/10.7910/DVN/OVHAW8).

The snapshot here comes from the [authors' repository at commit 8e02b548fd9a78778ff89a5aa9a460d1a289cc3a](https://github.com/mcsorkun/AqSolDB/tree/8e02b548fd9a78778ff89a5aa9a460d1a289cc3a), not a verified Harvard Dataverse file download. Original files are kept under `data/raw/aqsoldb/`, with source paths, URLs, sizes and checksums in `data/raw/aqsoldb_manifest.json`.

The upstream dataset directory carries **CC0 1.0 Universal**, preserved verbatim in [data/raw/aqsoldb/data/LICENSE](data/raw/aqsoldb/data/LICENSE). The archived DOI registration metadata also identifies CC0-1.0. Upstream source code and documentation carry **MIT**, with Copyright (c) 2019 Murat Cihan Sorkun; the original notice and full licence are retained in [data/raw/aqsoldb/LICENSE](data/raw/aqsoldb/LICENSE). The copied `merge.py` is reviewed as provenance documentation and is not executed by this project's audit.

The numerical data, structures and original descriptors remain unchanged. Our row diagnostics, provisional intake policy and reports are separate derived artifacts. Dataset citation, licence and original provenance do not establish measurement quality, uniform experimental conditions or independent experiments.

## Other sources

PubChem molecular-property snapshots retain provider URLs and hashes under `data/structures/`. Full-text research papers are cached locally in the ignored `data/raw/snapshots/` directory and are not included in Git. Source-specific licence and access notes remain in `data/curation/sources.csv` and the relevant manifests. This file does not assign an overall licence to the project's own code.
