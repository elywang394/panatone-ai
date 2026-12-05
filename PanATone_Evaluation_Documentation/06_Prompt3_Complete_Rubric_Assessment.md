# Prompt 3 — completed text evaluation

Human Experience → Musical Behavior. All 100 held-out statements in 25 families; 200 newly rated captions, 100 identical ACE captions reused after exact ID, statement and caption equality verification, 400 direct target comparisons. Missing outputs receive zero; S2 not applicable for 44 statements; musical fundamental reversal cap applied when flagged.

## Alignment means
| method | metric | n | mean | sd |
| --- | --- | --- | --- | --- |
| ace4b | semantic_score | 100 | 2.5090 | 0.4935 |
| ace4b | musical_score | 100 | 2.9800 | 0.4050 |
| ace4b | S1_score | 100 | 2.4700 | 0.5766 |
| ace4b | S2_score | 56 | 2.2500 | 0.6674 |
| ace4b | S3_score | 100 | 2.3300 | 0.4726 |
| ace4b | S4_score | 100 | 2.3600 | 0.5416 |
| ace4b | S5_score | 100 | 3.0000 | 0.5685 |
| ace4b | M1_score | 100 | 2.4700 | 0.5404 |
| ace4b | M2_score | 100 | 1.7800 | 0.9490 |
| ace4b | M3_score | 100 | 2.2900 | 0.4984 |
| ace4b | M4_score | 100 | 2.3700 | 0.5056 |
| ace4b | M5_score | 100 | 4.0000 | 0.0000 |
| ace4b | M6_score | 100 | 5.0000 | 0.0000 |
| base_qwen | semantic_score | 100 | 3.6520 | 0.9167 |
| base_qwen | musical_score | 100 | 3.6350 | 0.8364 |
| base_qwen | S1_score | 100 | 3.7500 | 0.9679 |
| base_qwen | S2_score | 56 | 3.6607 | 0.8372 |
| base_qwen | S3_score | 100 | 3.6000 | 1.0150 |
| base_qwen | S4_score | 100 | 3.5300 | 0.9370 |
| base_qwen | S5_score | 100 | 3.7400 | 0.9494 |
| base_qwen | M1_score | 100 | 3.6200 | 0.9296 |
| base_qwen | M2_score | 100 | 3.4200 | 0.9447 |
| base_qwen | M3_score | 100 | 3.4300 | 0.9975 |
| base_qwen | M4_score | 100 | 3.4800 | 0.9043 |
| base_qwen | M5_score | 100 | 3.8900 | 0.7233 |
| base_qwen | M6_score | 100 | 4.0700 | 0.8791 |
| panatone | semantic_score | 100 | 4.4430 | 0.6138 |
| panatone | musical_score | 100 | 4.6817 | 0.4703 |
| panatone | S1_score | 100 | 4.5600 | 0.6407 |
| panatone | S2_score | 56 | 3.9643 | 0.3797 |
| panatone | S3_score | 100 | 4.5000 | 0.7177 |
| panatone | S4_score | 100 | 4.4000 | 0.7107 |
| panatone | S5_score | 100 | 4.5300 | 0.6735 |
| panatone | M1_score | 100 | 4.5700 | 0.6237 |
| panatone | M2_score | 100 | 4.5400 | 0.6264 |
| panatone | M3_score | 100 | 4.5600 | 0.6247 |
| panatone | M4_score | 100 | 4.5300 | 0.6428 |
| panatone | M5_score | 100 | 4.9500 | 0.2611 |
| panatone | M6_score | 100 | 5.0000 | 0.0000 |

## Target means
| part | method | metric | n | mean | sd |
| --- | --- | --- | --- | --- | --- |
| caption | base_qwen | target_score | 100 | 3.0160 | 0.7679 |
| caption | base_qwen | T1_score | 100 | 3.0800 | 0.7612 |
| caption | base_qwen | T2_score | 100 | 3.1100 | 0.7640 |
| caption | base_qwen | T3_score | 100 | 3.1100 | 0.7640 |
| caption | base_qwen | T4_score | 100 | 2.6400 | 0.9484 |
| caption | base_qwen | T5_score | 100 | 3.1400 | 0.7657 |
| caption | panatone | target_score | 100 | 3.9860 | 0.6059 |
| caption | panatone | T1_score | 100 | 4.0300 | 0.5766 |
| caption | panatone | T2_score | 100 | 4.0300 | 0.5766 |
| caption | panatone | T3_score | 100 | 4.0400 | 0.5490 |
| caption | panatone | T4_score | 100 | 3.8100 | 0.8250 |
| caption | panatone | T5_score | 100 | 4.0200 | 0.6027 |
| extraction | base_qwen | target_score | 100 | 3.0980 | 0.5081 |
| extraction | base_qwen | T1_score | 100 | 3.1800 | 0.5001 |
| extraction | base_qwen | T2_score | 100 | 3.2100 | 0.4984 |
| extraction | base_qwen | T3_score | 100 | 3.2100 | 0.4984 |
| extraction | base_qwen | T4_score | 100 | 2.7000 | 0.7850 |
| extraction | base_qwen | T5_score | 100 | 3.1900 | 0.4648 |
| extraction | panatone | target_score | 100 | 3.9920 | 0.6188 |
| extraction | panatone | T1_score | 100 | 4.0400 | 0.5847 |
| extraction | panatone | T2_score | 100 | 4.0500 | 0.5752 |
| extraction | panatone | T3_score | 100 | 4.0500 | 0.5573 |
| extraction | panatone | T4_score | 100 | 3.8000 | 0.8646 |
| extraction | panatone | T5_score | 100 | 4.0200 | 0.6192 |

## Paired rubric effects
| part | metric | baseline | n | families | panatone_mean | baseline_mean | difference | ci_low | ci_high | higher | equal | lower |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| caption | semantic_score | base_qwen | 100 | 25 | 4.4430 | 3.6520 | 0.7910 | 0.5625 | 1.0205 | 72 | 15 | 13 |
| caption | semantic_score | ace4b | 100 | 25 | 4.4430 | 2.5090 | 1.9340 | 1.7595 | 2.1085 | 98 | 1 | 1 |
| caption | musical_score | base_qwen | 100 | 25 | 4.6817 | 3.6350 | 1.0467 | 0.8150 | 1.2683 | 95 | 1 | 4 |
| caption | musical_score | ace4b | 100 | 25 | 4.6817 | 2.9800 | 1.7017 | 1.5467 | 1.8450 | 99 | 0 | 1 |
| caption | target_score | base_qwen | 100 | 25 | 3.9860 | 3.0160 | 0.9700 | 0.7820 | 1.1540 | 84 | 9 | 7 |
| extraction | target_score | base_qwen | 100 | 25 | 3.9920 | 3.0980 | 0.8940 | 0.7440 | 1.0420 | 84 | 8 | 8 |

## Automatic reference metric effects
| kind | part | metric | baseline | paired_n | expected_n | panatone_mean | baseline_mean | difference | ci_low | ci_high | panatone_higher | baseline_higher | equal_scores | relative_gain_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reference_metrics | caption | rouge1_f1 | base_qwen | 100 | 100 | 0.3913 | 0.1841 | 0.2071 | 0.1830 | 0.2330 | 99 | 1 | 0 | 112.4674 |
| reference_metrics | extraction | rouge1_f1 | base_qwen | 100 | 100 | 0.4777 | 0.2880 | 0.1897 | 0.1712 | 0.2102 | 100 | 0 | 0 | 65.8635 |
| reference_metrics | caption | rouge2_f1 | base_qwen | 100 | 100 | 0.1131 | 0.0119 | 0.1012 | 0.0807 | 0.1254 | 88 | 9 | 3 | 852.9305 |
| reference_metrics | extraction | rouge2_f1 | base_qwen | 100 | 100 | 0.1964 | 0.0890 | 0.1074 | 0.0832 | 0.1345 | 99 | 1 | 0 | 120.5699 |
| reference_metrics | caption | rougeL_f1 | base_qwen | 100 | 100 | 0.2846 | 0.1199 | 0.1647 | 0.1452 | 0.1884 | 98 | 2 | 0 | 137.3045 |
| reference_metrics | extraction | rougeL_f1 | base_qwen | 100 | 100 | 0.3478 | 0.2006 | 0.1472 | 0.1266 | 0.1703 | 99 | 1 | 0 | 73.3466 |
| reference_metrics | caption | bert_f1 | base_qwen | 100 | 100 | 0.6605 | 0.5032 | 0.1573 | 0.1385 | 0.1805 | 100 | 0 | 0 | 31.2708 |
| reference_metrics | extraction | bert_f1 | base_qwen | 100 | 100 | 0.7080 | 0.5649 | 0.1431 | 0.1337 | 0.1536 | 100 | 0 | 0 | 25.3268 |

## Length sensitivity (both outputs 1–512 characters)
| baseline | metric | n | families | panatone_mean | baseline_mean | difference | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base_qwen | semantic_score | 87 | 25 | 4.4213 | 3.7230 | 0.6983 | 0.5344 | 0.8511 |
| base_qwen | musical_score | 87 | 25 | 4.6648 | 3.7011 | 0.9636 | 0.8041 | 1.1049 |
| ace4b | semantic_score | 36 | 18 | 4.4611 | 2.3556 | 2.1056 | 1.9106 | 2.2934 |
| ace4b | musical_score | 36 | 18 | 4.6852 | 2.8333 | 1.8519 | 1.6966 | 2.0042 |

## Interpretation and limitations
Fine-tuned outputs improve target correspondence and reference-free semantic and musical ratings. Examples of shortcomings include missing a sudden collective stop, reversing causal or temporal order, and generic emotional representations that omit a specific mechanism. These are direct single-ChatGPT-judge textual ratings, not a blinded independent expert evaluation, and model keys were available. Short per-criterion evidence is retained. Pointwise percentile CIs use 10,000 paired family-cluster resamples, seed 20261202, and quantify test-family variation only. ACE alignment ratings reused across strategies are not independent. Differences in output length and reference complexity affect interpretation. Text evaluation cannot establish audio fidelity, perceptual superiority, lyric or melody preservation. The 431–512 target is project-specific. Adapter weights are not included.
