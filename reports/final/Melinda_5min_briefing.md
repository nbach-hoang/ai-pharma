# Five-minute local briefing for Melinda

**0:00–0:50 — Question.** Can simple representations explain how hydroxylation position changes reported flavonoid aqueous concentration? The original O-methylation question remains deferred until conditions match. CP1 found 15 literature records across ten compound IDs, but just three reviewed within-study descriptive comparisons and zero validated equilibrium pairs.

**0:50–1:40 — Data.** Audit the author-pinned AqSolDB snapshot, 9,982 labels, retaining 7,235 after explicit exclusions. Preserve raw records and group 7,034 connectivity cores and cyclic scaffolds. Four main flavones have no connectivity overlap with development. Missing conditions mean empirical reported saturation only.

**1:40–2:45 — Model.** Five grouped development folds (5,828) and a frozen held-out test (1,407). Compare median, ridge and random forest. Forest test MAE 0.810 vs 2.198 median (63.2% reduction); six frozen gates pass. Only 760 test rows pass the structural screen. Coarse estimation, not pair ranking.

**2:45–3:45 — Chemistry.** Show CP4 panels. 4'-OH decreases reported concentration (4.34 to 3.27 uM); 6-OH increases it (4.34 to 27.42); and 3'-OH increases it (3.27 to 59.95). Apigenin and baicalein have identical nine descriptors and equal model predictions despite an 8.39-fold reported difference. Two directions agree, none support confident ordering; conditions/degradation prevent causal conclusions.

**3:45–4:35 — Next experiment.** No prospective model ranking. Five exact-edit proposals involving seven verified reference compounds; repeat the four-flavone measurements and add matched O-methylation and flavonol comparisons. Establish pH, temperature, solid form, parent stability, assay calibration and plateau. COCONUT source retrieval failed locally, and the 20–50-compound screen was not executed.

**4:35–5:00 — Takeaway.** 121 unit tests and 11 reproduction commands passed. The research contribution is a reproducible benchmark with a demonstrated descriptor degeneracy, and a defensible experiment design—not a validated predictive screening pipeline. Ask whether facilities and compound acquisition for a controlled pilot are feasible. No external approval or experimental results are claimed.
