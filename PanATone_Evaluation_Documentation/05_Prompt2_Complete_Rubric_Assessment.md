# Prompt 2 — Complete evaluation results

**Metaphor → Audible Sensation.** 100 held-out statements across 25 families. All three text-level evaluation checks complete. This report supersedes the pending-rubric status in the earlier update and original generation archive.

## Check 1: target agreement

Automatic metrics: original supplied results, not recomputed. Missing outputs included in the original analysis.

| part       | metric    |   baseline_mean |   panatone_mean |   difference |   ci_low |   ci_high |   panatone_higher |   equal_scores |   baseline_higher |
|:-----------|:----------|----------------:|----------------:|-------------:|---------:|----------:|------------------:|---------------:|------------------:|
| caption    | rouge1_f1 |          0.1449 |          0.3821 |       0.2373 |   0.2164 |    0.2587 |               100 |              0 |                 0 |
| extraction | rouge1_f1 |          0.2664 |          0.4572 |       0.1907 |   0.1719 |    0.2124 |               100 |              0 |                 0 |
| caption    | rouge2_f1 |          0.0058 |          0.1082 |       0.1024 |   0.0853 |    0.1216 |                97 |              1 |                 2 |
| extraction | rouge2_f1 |          0.0883 |          0.1871 |       0.0988 |   0.0772 |    0.1239 |                95 |              0 |                 5 |
| caption    | rougeL_f1 |          0.1002 |          0.2641 |       0.1639 |   0.1466 |    0.1829 |               100 |              0 |                 0 |
| extraction | rougeL_f1 |          0.1820 |          0.3348 |       0.1528 |   0.1331 |    0.1751 |               100 |              0 |                 0 |
| caption    | bert_f1   |          0.4928 |          0.6500 |       0.1572 |   0.1389 |    0.1793 |               100 |              0 |                 0 |
| extraction | bert_f1   |          0.5315 |          0.7027 |       0.1712 |   0.1623 |    0.1808 |               100 |              0 |                 0 |

Direct target rubric (all 400 comparisons; three absent base captions receive zero):

| part       | metric       |   base_qwen |   panatone |
|:-----------|:-------------|------------:|-----------:|
| caption    | T1_score     |      2.7500 |     3.9500 |
| caption    | T2_score     |      2.9900 |     4.3000 |
| caption    | T3_score     |      2.9800 |     4.3200 |
| caption    | T4_score     |      2.9000 |     4.0200 |
| caption    | T5_score     |      3.6400 |     4.5800 |
| caption    | target_score |      3.0520 |     4.2340 |
| extraction | T1_score     |      2.9200 |     3.9900 |
| extraction | T2_score     |      3.1100 |     4.3900 |
| extraction | T3_score     |      3.1500 |     4.3800 |
| extraction | T4_score     |      2.9800 |     4.0300 |
| extraction | T5_score     |      3.7700 |     4.5700 |
| extraction | target_score |      3.1860 |     4.2720 |

| part       | metric       |   panatone |   baseline_mean |   delta |   higher |   equal |   lower |   n |   families |   ci_low |   ci_high |
|:-----------|:-------------|-----------:|----------------:|--------:|---------:|--------:|--------:|----:|-----------:|---------:|----------:|
| caption    | target_score |     4.2340 |          3.0520 |  1.1820 |       92 |       1 |       7 | 100 |         25 |   1.0000 |    1.3900 |
| extraction | target_score |     4.2720 |          3.1860 |  1.0860 |       92 |       2 |       6 | 100 |         25 |   0.9460 |    1.2400 |

## Checks 2–3: semantic and musical alignment

| method    |   semantic_score |   musical_score |
|:----------|-----------------:|----------------:|
| ace4b     |           2.5090 |          2.9800 |
| base_qwen |           3.5205 |          3.4533 |
| panatone  |           4.6000 |          4.8133 |

| method    |   S1_score |   S2_score |   S3_score |   S4_score |   S5_score |   M1_score |   M2_score |   M3_score |   M4_score |   M5_score |   M6_score |
|:----------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| ace4b     |     2.4700 |     2.2500 |     2.3300 |     2.3600 |     3.0000 |     2.4700 |     1.7800 |     2.2900 |     2.3700 |     4.0000 |     5.0000 |
| base_qwen |     3.6100 |     3.5536 |     3.4800 |     3.2800 |     3.6400 |     3.9400 |     3.2700 |     3.1400 |     3.0800 |     3.7200 |     3.6200 |
| panatone  |     4.5900 |     4.4107 |     4.5500 |     4.5700 |     4.7400 |     4.9000 |     4.6700 |     4.6700 |     4.7400 |     4.9000 |     5.0000 |

| baseline   | metric         |   panatone |   baseline_mean |   delta |   higher |   equal |   lower |   n |   families |   ci_low |   ci_high |
|:-----------|:---------------|-----------:|----------------:|--------:|---------:|--------:|--------:|----:|-----------:|---------:|----------:|
| base_qwen  | semantic_score |     4.6000 |          3.5205 |  1.0795 |       84 |       9 |       7 | 100 |         25 |   0.8445 |    1.3420 |
| base_qwen  | musical_score  |     4.8133 |          3.4533 |  1.3600 |       99 |       1 |       0 | 100 |         25 |   1.1967 |    1.5450 |
| ace4b      | semantic_score |     4.6000 |          2.5090 |  2.0910 |       98 |       1 |       1 | 100 |         25 |   1.9250 |    2.2655 |
| ace4b      | musical_score  |     4.8133 |          2.9800 |  1.8333 |      100 |       0 |       0 | 100 |         25 |   1.7150 |    1.9550 |

## Qualitative findings

- For lowering expectations and finding life richer, the detailed candidate removes dense guitar/bass layers to reveal a fuller harmonic field; this concretely maps the paradox instead of merely naming richness.
- For clocks that briefly disagree and synchronize, the sequencer-based candidate gradually aligns distinct subdivisions over a fixed bass, conveying the requested temporal mechanism.
- For recognizing previously provided support, a detailed acoustic candidate instead introduces a mandolin response after a gap. This reverses the intended prior presence and is penalized on reference relational correspondence and accuracy.
- For a predictable arrival with uncertain readiness, one candidate mutes the arrival and its extraction describes delay, rather than retaining an independent fixed arrival. Target judgments penalize this mismatch.

## Interpretation and limitations

The fine-tuned model improves both extraction and caption reference agreement, and obtains higher semantic and musical rubric ratings on this held-out benchmark. Reference scores are not proof of unique musical correctness. Rubric scores are direct text assessments by one chat judge, not expert ratings or listening tests. Model names were absent from the scoring view but prior identities were known; style may reveal identity. Applicable semantic axes are averaged; missing outputs receive zero, and fundamental musical reversals are capped per the rubric. The 100 ACE-Step alignment ratings are reused from Prompt 1 after exact statement/caption matching; they are not independent observations. Pointwise paired family-cluster bootstrap intervals (10,000 draws, seed 20261202) quantify statement-family sampling, not judge reliability or multiple-testing-adjusted uncertainty. Particularly high musical scores, including actionability, need independent validation. Caption length sensitivity is descriptive, not a causal adjustment. No audio-generation quality or source melody/lyric preservation is established by these text assessments.

## Audit trail

All 400 target rows and 300 alignment rows, criterion evidence, anonymous review order, raw judgment notes, ACE reuse records, summaries, comparisons, and source rubric are in `prompt2_rubric_results/`. Original generation outputs and automatic metrics are preserved separately. Prompt 3 has an evaluation notebook but no final results.
