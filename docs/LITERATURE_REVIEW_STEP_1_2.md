# Step 1.2: experimental evidence pilot

**Historical step 1.2 state:** step 1.3 subsequently completed the structure/comparison review and narrowed CP1. See [the completed CP1 report](../reports/checkpoints/CP1_report.md). The numerical transcription described below remains unchanged; the working CSV now includes a separate review overlay.

Completed 4 November 2026. **Numerical transcription completed; scientific pair review remains pending step 1.3.** No model has been trained and no new laboratory experiment has been performed.

The pilot contains **15 separate records for 10 provisional compound IDs** from four experimental papers. A fifth full paper informed endpoint/method review without supplying a defensible numerical label. Seven compounds are aglycones or an aglycone hydrate; rutin, hesperidin and catechin provide contextual flavonoid records. This is not a set of ten condition-matched aglycones.

The authoritative transcription is [pilot_extraction.json](../data/literature/pilot_extraction.json), from which [measurements.csv](../data/curation/measurements.csv) is rebuilt. Preserve individual media and original units. All structure and scientific review flags remain pending; none of these rows is model-ready.

## Five full-text papers reviewed

### 1. Ng et al., J Pharm Pharmaceut Sci 8(1):1–9 (2005)

[Original journal PDF](https://sites.ualberta.ca/~csps/JPPS8%281%29/Z.Zuo/flavones.pdf). Online publication is dated 20 December 2004; this project uses the 2005 issue year and the first author's name. The cached filename `ZUO2005.pdf` reflects its URL, not first-author attribution.

Methods pp.2–3 describe excess flavone in PBS+, 24 h at 37 °C, separation/filtration and HPLC. Results p.5 reports apigenin **3.27 ± 0.06**, baicalein **27.42 ± 0.21**, chrysin **4.34 ± 0.12**, and luteolin **59.95 ± 1.89 µM**. Three mixtures are described; the result paragraph does not explicitly name the ± statistic. The values and methods were checked visually in rendered PDF pp.3 and 5.

The solubility paragraph does not restate pH; pH 7.4 is given for the paper's stability/transport experiments. The intake therefore leaves solubility pH unknown rather than assuming it. Separate stability results show substantial degradation, a potential problem for interpreting a 24 h intact-compound concentration. These are promising within-study comparison leads, not validated intrinsic-solubility measurements.

### 2. Han et al., Pharmaceutics 13:175 (2021)

[Original paper](https://doi.org/10.3390/pharmaceutics13020175). Section 2.3 describes excess acacetin, 48 h at 37 °C, separation, filtration and LC-MS/MS. Table 2 (PDF p.7) reports water **40.1 ± 7.3 ng/mL** and pH 7.4 phosphate buffer **12.1 ± 1.1 ng/mL**, n = 3. Both were checked against the PDF and deposited XML. Water pH and the exact solid form remain unknown.

The SGF/SIF arms contain additional components, so they were not pooled into this pilot. Section 3.3 explicitly raises degradation as a possible source of underestimated solubility. Acacetin supplies a useful O-methylated lead, but comparing it with apigenin across these papers would confound methods and conditions. A matched O-methylation comparison is not yet established.

### 3. Rashidinejad et al., Molecules 28:3573 (2023)

[Original paper](https://doi.org/10.3390/molecules28083573). Table 1 (PDF p.11), **untreated** column: rutin **110**, naringenin **2**, catechin **1.5**, hesperidin **2 mg/L**. Footnote a specifies phosphate buffer, pH 7.0, 25 °C. Sections 3.6–3.7 describe the medium, 24 h stirring, separation/filtration and HPLC. These four cells were checked in both PDF and XML. Table 1 does not give per-cell experimental uncertainty.

Only untreated flavonoids were retained. Protein/trehalose co-precipitates and curcumin are excluded. Rutin's commercial trihydrate and catechin's commercial monohydrate are identified in footnotes, but the batch/calibration mass basis has not been reconciled. The table's molecular-weight column must not be substituted blindly for that basis. Because an excess-solid/plateau check is not established here, the endpoint stays `unspecified`; no automatic thermodynamic label is assigned.

### 4. Jangid et al., RSC Advances 8:28836–28842 (2018)

[Original paper](https://doi.org/10.1039/C8RA04139C); [deposited full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC9084450/). Table 1 reports morin hydrate in five media: HCl **32.69 ± 1.63**, acetate **14.88 ± 2.43**, water **28.72 ± 0.97**, PBS **54.86 ± 2.05**, and tris **505.09 ± 14.61 µg/mL**. Each cell was checked against the frozen deposited XML. The paper states triplicate experiments and mean ± SD.

Two discrepancies are retained explicitly. Methods specify 37 °C for 12 h, while Results describe Table 1 as room-temperature measurements; intake temperature is therefore unknown. The tris mean is **505.09** in the table but **505.9** in prose; the transcription preserves the table value. Hydrate stoichiometry/calibration basis remains unverified, so molar conversion is deferred. These five media are separate records, not five independent compounds or a substitute for analogue comparisons.

### 5. Rajhard et al., Processes 9:1952 (2021)

[Original paper](https://doi.org/10.3390/pr9111952). Full PDF Sections 2.2, 2.4 and 3.2 were inspected. Dissolution experiments use 27 °C and 60 min of stirring; HPLC is used to assess dissolved luteolin after different starting loads. The initial concentrations and spectroscopic calibration levels are not automatically saturation solubilities.

No numerical aqueous label was taken from those starting loads, from visually estimated bars, or from supplementary tables that were not inspected. This paper contributes a method/endpoint caution rather than another compound count. Its PDF is pinned in the local source manifest.

## Additional screening and exclusions

| Source | Decision |
| --- | --- |
| [Tungjai et al. (2008)](https://doi.org/10.2174/1874126600802010010) | Full PDF screened. Qualitative aggregation, pKa/logP and cytotoxicity values do not supply an exact saturation-concentration table. Do not relabel them as measured solubility. |
| [Cao et al. (2020)](https://doi.org/10.1155/2020/6235284) | Publisher full text screened online. Table 1 has no explicit concentration unit and later discussion uses peak-area ratios. Do not interpret the large water-row numbers as µg/mL or use calibration inversion without resolving the measurement/dilution basis. No numerical labels accepted. |
| [Zhang et al. (2017)](https://doi.org/10.1016/j.molliq.2016.11.036) | Still a promising primary lead, but original numerical tables remain inaccessible in this session. No labels accepted from its abstract or secondary summaries. |

## Verification and next step

Eight original PDF/XML snapshots are cached locally and pinned by URL, size and SHA-256 in [the source manifest](../data/raw/source_manifest.json). Full papers are excluded from Git. [The verification record](../reports/literature_verification.json) separates 11 XML cell checks from four visual PDF checks. See the [entry guide](EVIDENCE_GUIDE.md) for reproduction commands.

The audit now permits an original mass concentration with an unverified molar-mass basis to remain in the evidence table while withholding logS. It also supports original `ng/mL` units. Four µM records can be converted arithmetically; this does not approve their scientific use. Eleven mass-concentration records await a verified basis.

Step 1.3 must verify structures, reconcile endpoint/condition limitations and assess candidate pairs. The apigenin/luteolin and chrysin/baicalein leads share one reported protocol, but degradation and missing pH/solid-form evidence still need review. Kaempferol/quercetin and a defensible matched O-methylation pair are not established by this pilot. CP1 remains open.
