# Prompt 2 — Metaphor to Audible Sensation

The 100 held-out statements produced 300 generation records and 400 reference-metric records. All eight F1 means favor PanATone, and all pointwise paired family-cluster bootstrap intervals exclude zero. PanATone wins 792/800 correlated F1 comparisons (7 losses, 1 tie). Caption BERTScore rises from 0.492816 to 0.650021; extraction BERTScore from 0.531497 to 0.702693. Correct extraction structure improves from 5% to 100%; target caption length compliance from 0% to 79%; 7 tuned captions exceed 512 characters. Caption availability improves from 97% to 100%. Length and format differences may contribute to reference agreement; the very small baseline ROUGE-2 denominator inflates relative gains. Reference agreement does not demonstrate musical or perceptual superiority.

## Status
Automatic metrics complete. T1–T5 target rubric and S1–S5/M1–M6 semantic/musical rubric ratings remain pending; templates are blank. ACE captions are reused from Prompt 1, not independent replication. No human or audio validation in this run. Prompt 3 evaluation notebook included, not results. The original archive and its original inventory are retained as historical documentation; this update adds a separate inventory for the new files. Private keys are retained for reproducibility, not for blinded judging.

## F1 results
      part    metric  baseline_mean  panatone_mean  difference   ci_low  ci_high  panatone_higher  baseline_higher  equal_scores  relative_gain_percent
   caption rouge1_f1       0.144854       0.382126    0.237272 0.216370 0.258726              100                0             0             163.800978
extraction rouge1_f1       0.266445       0.457189    0.190744 0.171940 0.212426              100                0             0              71.588763
   caption rouge2_f1       0.005814       0.108225    0.102411 0.085272 0.121638               97                2             1            1761.426830
extraction rouge2_f1       0.088337       0.187114    0.098777 0.077178 0.123906               95                5             0             111.817923
   caption rougeL_f1       0.100216       0.264091    0.163874 0.146603 0.182854              100                0             0             163.520697
extraction rougeL_f1       0.181979       0.334789    0.152810 0.133101 0.175131              100                0             0              83.971545
   caption   bert_f1       0.492816       0.650021    0.157205 0.138885 0.179251              100                0             0              31.899431
extraction   bert_f1       0.531497       0.702693    0.171197 0.162319 0.180798              100                0             0              32.210309
