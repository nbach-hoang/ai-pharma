# Initial source-access audit

**Historical baseline:** this file records step 1.1. Step 1.2 subsequently obtained eight original PDF/XML files and transcribed 15 measurements / 10 compound IDs. See [the current literature review](LITERATURE_REVIEW_STEP_1_2.md), [source registry](../data/curation/sources.csv), and [snapshot manifest](../data/raw/source_manifest.json) for the updated evidence. The access limits below are not current dataset counts.

Checked 4 November 2026 using primary publisher/repository records. This is a preliminary discovery/access check, not completed literature review or numerical extraction. No experimental values or compound structures were extracted.

| Registry ID | Evidence accessible in this session | Implication and next action |
| --- | --- | --- |
| `ZHANG2017` | Publisher search preview with title, DOI, authors, highlights and abstract; direct article request returned 403 | Relevant flavonoid comparison lead. Preview describes 13 flavonoids in water/1-octanol. Obtain full methods, tables and supplement through legitimate access, then check aqueous conditions and units. No numerical values accepted. |
| `AQSOLDB2019` | Publisher text returned in search; direct page redirected to inaccessible authentication | Dataset-method overview available. The publication describes reliability groups and model-assisted selection for some duplicates. Audit those rules when choosing a modelling subset; numerical dataset not retrieved. |
| `MENG2022` | Full primary paper available on PubMed Central; Methods inspected | Confirms the importance of keeping kinetic/thermodynamic records and conditions distinct. Authors describe filtering, quality assessment and repeat handling. Do not automatically copy their inclusion rules. |
| `AQSOLDB_DATA` | Harvard Dataverse page returned a JavaScript/robot verification screen | Dataset download, version, file checksum and dataset licence remain unverified. Use a permissible versioned repository/download route in step 2.1; do not treat the article's row count as a local data audit. |

The [Zhang publisher record](https://www.sciencedirect.com/science/article/pii/S0167732216328628), [AqSolDB publication](https://www.nature.com/articles/s41597-019-0151-1), [Meng full paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC8894363/) and [Harvard dataset record](https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/OVHAW8) are registered in `data/curation/sources.csv`. Access failures describe this session, not a claim that the sources are unavailable to the user.

An additional original-paper lead is [Solubility of Luteolin and Other Polyphenolic Compounds in Water, Nonpolar, Polar Aprotic and Protic Solvents by Applying FTIR/HPLC](https://www.mdpi.com/2227-9717/9/11/1952). A publisher search preview was found, but direct retrieval returned 429. Review its actual compounds and methods before adding any measurement. No suitability or pair match has been established.

## Next action: step 1.2

Read and register 3–5 relevant original experimental/method papers, prioritising recoverable aqueous values for the proposed comparisons. For each usable source, retain permitted original files, date/version/licence and SHA-256; extract precise locations and all conditions. Unknown fields remain unknown. If primary tables remain inaccessible or measurements are not comparable, record the limitation and seek an accessible primary source before making the CP1 feasibility decision.
