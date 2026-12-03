# Checkpoint 6 report — 3 December 2026

**Complete: final computational study, local handoff and report.** CP1–CP6 are closed through their documented decisions, including CP5's no-go fallback. No laboratory result or prospective ranking validation is implied.

- Final manuscript: [Flavonoid_Solubility_Final_Report.pdf](../final/Flavonoid_Solubility_Final_Report.pdf), nine A4 pages; SHA-256 `d6d0af73b4681b36e3b30c6333fcb4f1c71f892048bd0d160f7e67cc938a4af4`.
- Editable source: [main.tex](../final/main.tex), [references.tex](../final/references.tex), figure assets in final/figures; [QA note](../final/QA.md).
- [Proposed controlled-solubility validation](../../docs/PROPOSED_CONTROLLED_SOLUBILITY.md) and [five-minute briefing](../final/Melinda_5min_briefing.md).
- [Full reproduction log](../reproduction_final.json): 121/121 unit tests, zero skipped, 11/11 commands pass. Original source snapshot checks, structure review, dataset, curation, grouping, split, exact benchmark/case/figure regeneration and CP5 audit passed.
- Final result: random forest held-out MAE 0.810 (63.2% improvement over median), six gates passed; 2/3 descriptive direction matches, 0/3 confident rankings. Five evidence-led experiments covering seven compounds proposed. COCONUT acquisition failed and the 20–50-compound screen was not performed.

The final handoff is prepared locally and has not been sent to Melinda. No GitHub push requested/performed. Next scientific action is facility/compound feasibility review and controlled measurements; it is outside the completed computational scope.
