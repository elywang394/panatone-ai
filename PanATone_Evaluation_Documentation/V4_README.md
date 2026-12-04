# PanATone master archive v4 — 2026-12-02

All three text-level evaluation protocols are complete, including target agreement (automatic and rubric), semantic alignment, musical alignment, and paired comparisons. This is an additive update: every previous v3 member is preserved byte-for-byte. Earlier READMEs and status files may describe previous stages; this V4 README and prompt3_rubric_results/evaluation_status.json supersede those snapshots.

Start with 07_All_Three_Strategies_Comparison.md, 06_Prompt3_Complete_Rubric_Assessment.md, then 01_Methodology_and_References.md. The raw user-uploaded Prompt 3 ZIPs are stored unchanged. Extracted automatic outputs, complete item-level ratings/evidence, completed templates, coverage, aggregate results, length sensitivity and an inventory are included. Original rubric and prior assessments retained. All three 760-row datasets and training/evaluation notebooks preserved. Model weights and audio are not included. No claim of independent human validation.

The compact judgment files use review indices and opaque a/b labels. review_mapping.json records the mapping to original blinded IDs and candidate texts. For reproducibility, aggregate_ratings.py rebuilds main ratings and paired means using the original uploaded raw Prompt 3 archive and v3 master archive (paths at top of script may need adjustment).
