# Across-strategy comparison — all three text evaluations complete

## Rubric results
| prompt | method | metric | n | mean | sd |
| --- | --- | --- | --- | --- | --- |
| 1 | ace4b | semantic_score | 100 | 2.5090 | 0.4935 |
| 1 | ace4b | musical_score | 100 | 2.9800 | 0.4050 |
| 1 | base_qwen | semantic_score | 100 | 3.9720 | 1.0616 |
| 1 | base_qwen | musical_score | 100 | 3.7867 | 0.9027 |
| 1 | panatone | semantic_score | 100 | 4.5425 | 0.6301 |
| 1 | panatone | musical_score | 100 | 4.6117 | 0.5098 |
| 1 | base_qwen | target_caption | 100 | 2.9460 | 0.8389 |
| 1 | base_qwen | target_extraction | 100 | 3.0900 | 0.6282 |
| 1 | panatone | target_caption | 100 | 3.7520 | 0.5750 |
| 1 | panatone | target_extraction | 100 | 3.7920 | 0.5519 |
| 2 | ace4b | semantic_score | 100 | 2.5090 | 0.4935 |
| 2 | ace4b | musical_score | 100 | 2.9800 | 0.4050 |
| 2 | base_qwen | semantic_score | 100 | 3.5205 | 0.9187 |
| 2 | base_qwen | musical_score | 100 | 3.4533 | 0.8247 |
| 2 | panatone | semantic_score | 100 | 4.6000 | 0.5623 |
| 2 | panatone | musical_score | 100 | 4.8133 | 0.2806 |
| 2 | base_qwen | target_caption | 100 | 3.0520 | 0.7636 |
| 2 | base_qwen | target_extraction | 100 | 3.1860 | 0.5373 |
| 2 | panatone | target_caption | 100 | 4.2340 | 0.5868 |
| 2 | panatone | target_extraction | 100 | 4.2720 | 0.5390 |
| 3 | ace4b | semantic_score | 100 | 2.5090 | 0.4935 |
| 3 | ace4b | musical_score | 100 | 2.9800 | 0.4050 |
| 3 | base_qwen | semantic_score | 100 | 3.6520 | 0.9167 |
| 3 | base_qwen | musical_score | 100 | 3.6350 | 0.8364 |
| 3 | panatone | semantic_score | 100 | 4.4430 | 0.6138 |
| 3 | panatone | musical_score | 100 | 4.6817 | 0.4703 |
| 3 | base_qwen | target_caption | 100 | 3.0160 | 0.7679 |
| 3 | base_qwen | target_extraction | 100 | 3.0980 | 0.5081 |
| 3 | panatone | target_caption | 100 | 3.9860 | 0.6059 |
| 3 | panatone | target_extraction | 100 | 3.9920 | 0.6188 |

## Reference metrics
| prompt | part | method | bert_f1_mean | rouge1_f1_mean | rouge2_f1_mean | rougeL_f1_mean |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | caption | base_qwen | 0.4957 | 0.1355 | 0.0077 | 0.0973 |
| 1 | extraction | base_qwen | 0.5232 | 0.2248 | 0.0694 | 0.1590 |
| 1 | caption | panatone | 0.6147 | 0.3353 | 0.0701 | 0.2244 |
| 1 | extraction | panatone | 0.6655 | 0.4152 | 0.1424 | 0.2910 |
| 2 | caption | base_qwen | 0.4928 | 0.1449 | 0.0058 | 0.1002 |
| 2 | extraction | base_qwen | 0.5315 | 0.2664 | 0.0883 | 0.1820 |
| 2 | caption | panatone | 0.6500 | 0.3821 | 0.1082 | 0.2641 |
| 2 | extraction | panatone | 0.7027 | 0.4572 | 0.1871 | 0.3348 |
| 3 | caption | base_qwen | 0.5032 | 0.1841 | 0.0119 | 0.1199 |
| 3 | extraction | base_qwen | 0.5649 | 0.2880 | 0.0890 | 0.2006 |
| 3 | caption | panatone | 0.6605 | 0.3913 | 0.1131 | 0.2846 |
| 3 | extraction | panatone | 0.7080 | 0.4777 | 0.1964 | 0.3478 |

## Generation reliability
| prompt | method | finished | caption_present | max512 | single_line | strict_431_512 | caption_chars | structure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ace4b | 1.0000 | 1.0000 | 0.3900 | 1.0000 | 0.3800 | 596.4300 | nan |
| 1 | base_qwen | 0.9100 | 0.9600 | 0.9600 | 0.9600 | 0.0000 | 212.3200 | 0.0000 |
| 1 | panatone | 1.0000 | 1.0000 | 0.9900 | 1.0000 | 0.8000 | 458.1500 | 1.0000 |
| 2 | ace4b | 1.0000 | 1.0000 | 0.3900 | 1.0000 | 0.3800 | 596.4300 | nan |
| 2 | base_qwen | 0.9400 | 0.9700 | 0.9700 | 0.9700 | 0.0000 | 211.8300 | 0.0500 |
| 2 | panatone | 1.0000 | 1.0000 | 0.9300 | 1.0000 | 0.7900 | 470.0000 | 1.0000 |
| 3 | ace4b | 1.0000 | 1.0000 | 0.3900 | 1.0000 | 0.3800 | 596.4300 | nan |
| 3 | base_qwen | 0.9700 | 0.9700 | 0.9200 | 0.9700 | 0.0200 | 290.2500 | 0.9700 |
| 3 | panatone | 1.0000 | 1.0000 | 0.9400 | 1.0000 | 0.8500 | 468.3500 | 1.0000 |

Prompt 3 has the highest absolute reference-similarity F1 values and strict target-length compliance of the tuned models. Prompt 2 has the highest observed semantic and musical rubric means. Reference targets differ by strategy and judge sessions are not independently calibrated; these rankings are descriptive, not proof of superiority or statistical cross-strategy differences. All three outperform their own pretrained baseline in mean target agreement and alignment. The common ACE outputs and scores are reused, not independent replicates. No audio evaluation is established by this archive.
