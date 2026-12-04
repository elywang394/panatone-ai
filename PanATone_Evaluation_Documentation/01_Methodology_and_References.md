# PanATone — Evaluation methodology and research references

**Scope:** final three-check text-level protocol. Prompt 1 (Semantic Core) has completed ratings and metrics; Prompt 2 has a prepared notebook; Prompt 3 has a dataset and trained-model code, but no completed final three-check evaluation is included. References below support methodological principles; the project-specific choices and rubrics are original adaptations, not published validated instruments.

## 1. Dataset creation
- For each prompt strategy, a synthetic dataset of 760 instruction–response examples was created, with human editing and validation reported by the project author. [1–3] The available files verify corpus content and structural checks, but not the reviewer identities, review coverage, or independent expert agreement. Document these separately before claiming human validation in a publication.
- Three strategies: Semantic Core → Musical Identity; Metaphor → Audible Sensation; Human Experience → Musical Behavior.
- Split: 600 training (260 families), 60 validation (15 families), 100 test (25 families). All three datasets use identical statement IDs, wording, categories, families and splits; targets differ by strategy. No family crosses splits. The exact sample sizes are project choices, not prescribed by a cited paper. Related contrastive examples are motivated by [4].
- Every example includes: (a) user statement; (b) target extracted information (intended interpretation and musical reasoning); (c) target caption (intended musical style prompt). Metadata: id, family, category, split, strategy. Structured human-to-music reasoning has a related precedent in [14]; synthetic musical descriptions in [2].
- Captions target 431–512 characters. This is a project-level output specification, not a universal ACE-Step architectural limit. Original tune and lyrics are to be preserved by instructions, not proven by the text-level evaluation.

## 2. Models for comparison
- Pretrained baseline: Qwen2.5-3B-Instruct, chosen as a resource-feasible instruction-following backbone [5].
- PanATone: separate LoRA adapter per strategy, fine-tuned from the same Qwen backbone [6]. Original training scripts specify five epochs, rank 16, alpha 32, dropout 0.05, effective batch size 4, LR 2e-5 and seed 42. Checkpoint choice uses validation, not test scores. These hyperparameters are project choices, not recommended universally by the LoRA paper.
- External baseline: ACE-Step 5Hz LM 4B, native music-specific caption formatter [7]; prompt enhancement is directly relevant to prior music-prompt rewriting work [18]. We compare its captions, not its generated audio or intermediate extraction.

## 3. Evaluation process
- Independently generate outputs from the same 100 held-out statements. Base Qwen and PanATone receive the same strategy-specific system instructions; ACE-Step receives its native Format instruction and an instrumental lyrics placeholder. No reference answer is provided during generation. References are used only after generation for Check 1.
- Record raw outputs and failures, extract captions and anonymize candidates. Final Prompt 1 data contain 300 caption entries, 296 nonempty; 100 per model. Two Qwen configurations each have 100 extractions and 100 captions for reference comparison (400 entries).
- Assess three distinct questions rather than combine them into one overall score [11,12,14,19].

### 3.1 Check 1 — Target agreement
Compare generated extraction and caption separately with the corresponding held-out targets. This measures learned target correspondence, not unique musical correctness. Base Qwen and PanATone only; ACE-Step lacks an extraction task and is assessed primarily with reference-free checks. Caption reference metrics could be computed for ACE, but were deliberately omitted in this protocol because these are strategy-specific targets.

**Algorithmic checks**
- BERTScore: contextual token matching, precision, recall and F1 [8]. Actual encoder: microsoft/deberta-large-mnli [9], layer 18 (implementation link below), raw scores without IDF or baseline rescaling.
- ROUGE-1: unigram overlap; ROUGE-2: bigram overlap; ROUGE-L: longest common subsequence. F1 with stemming [10].
- Reference agreement alone is insufficient for music-semantic alignment [19].

**LLM-based criteria** (original PanATone rubric; informed by [11–14,19]):
- T1 Information coverage — central reference content, details and qualifications.
- T2 Interpretive correspondence — comparable interpretation, not shared wording alone.
- T3 Musical feature correspondence — equivalent or functionally comparable musical decisions.
- T4 Relational correspondence — preserve reference relationships, direction and development.
- T5 Information accuracy — avoid contradictions, reversals and incompatible additions.

Each applicable criterion receives 1–5 with evidence; missing output receives 0. Full 400 comparisons completed for Prompt 1. Report extraction and caption scores separately.

### 3.2 Check 2 — Semantic alignment
Give the judge the original statement and final caption only. No target answer or intermediate extraction. Assess whether the caption preserves intended meaning, independent of a particular reference. Multi-dimensional LLM evaluation [11,12], source fidelity [13] and cross-domain inference [14] motivate the design. The five criteria are task-specific, not a previously validated scale.
- S1 Central meaning — captures the main experience.
- S2 Emotional nuance — preserves mixed affect, intensity and restraint when relevant.
- S3 Relational understanding — preserves relationships among feelings, people, forces or circumstances.
- S4 Temporal and conditional meaning — preserves changes, constants, simultaneity and dependencies.
- S5 Semantic fidelity — avoids unsupported assumptions, invented outcomes and contradictions.

All three models; 300 caption entries. Score semantic fidelity even when communicated implicitly through clear musical mechanisms; do not reward musical jargon by itself.

### 3.3 Check 3 — Musical alignment
Give the judge the same statement and final caption, without a target. Assess whether proposed musical instructions plausibly express the intended experience. Empirical studies on musical cues [15,16], metaphor and musical motion [17], and human-to-musical reasoning [14] support the conceptual dimensions. Prompt rewriting [18] motivates concrete music-conditioning language. These sources do not validate any one required musical mapping.
- M1 Musical feature selection — suitable melody, harmony, rhythm, bass, instrumentation, timbre, dynamics, arrangement, production or performance [15,16].
- M2 Specific correspondence — communicate the distinctive experience rather than broad mood [14,17,19].
- M3 Musical interaction — relationships among musical elements represent the relevant semantic relationships [16,17].
- M4 Musical development — changes and persistence match the intended temporal meaning [17].
- M5 Musical coherence — instructions plausibly coexist in one arrangement [12,14]; coherence is adapted to musical instructions.
- M6 Musical actionability — specific, usable instructions rather than abstract emotion labels [18].

All three models; 300 caption entries. Musical score measures textual plausibility, not actual audio realization or listener response. No mandatory genre or instrument. A fundamental reversal caps the musical mean at 2 (our own rule).

### 3.4 Judge and scoring
- GPT-6.2 in ChatGPT performed the final Prompt 1 rubric assessments, without an API. We created detailed T1–T5, S1–S5 and M1–M6 criteria, anchors and evidence requirements [11,12,14,20]. These are G-Eval-inspired integer ratings, not the original G-Eval algorithm or a previously validated GPT-6.2 musical evaluation.
- Scale: 5 excellent, 4 strong, 3 partial, 2 weak, 1 incorrect, 0 missing. Apply the original dimension-specific anchors in rubric.json. Average applicable criteria per dimension; omit inapplicable criteria consistently across models. Preserve failures; do not reward length, jargon or exact reference instrumentation.
- Initial scoring files anonymized model labels; style could reveal identities. Model identities were already known during the later target-rating continuation. Not an independently blinded study. Written evidence accompanies scores. Final judge not independently calibrated against human ratings. Earlier attempted automatic judges failed calibration; they are not part of the reported final results. [20,22]

## 4. Generation checks and statistical analysis
- Report completion, caption availability, format compliance (Qwen only), single-line status, maximum 512-character compliance, 431–512 training-range compliance, length and exact duplicate captions. These are project specifications and descriptive diagnostics.
- Compare matched statements with PanATone-minus-baseline differences, means, SDs and higher/equal/lower rubric-score counts. Final reported Prompt 1 intervals use 10,000 family-cluster bootstrap resamples (25 test families, seed 20261202) [21]. Pointwise 95% percentile intervals reflect family sampling, not judge reliability or multiple-testing adjustment. Both-caption-compliant subsets are sensitivity checks, not randomized length controls.
- Actual final ACE baseline: native constrained Format FSM, FP32, greedy temperature 0, 768-token cap, two GPUs, instrumental placeholder. Qwen: FP16, greedy, 384-token cap. Different prompting and generation settings matter. Initial ACE FP16 run failed and was repaired; failed raw responses are retained. ACE captions are scored raw, not truncated. Prompt 2 notebook reuses the same successful ACE outputs by matching statements.

## 5. Interpretation and limitations
- Target metrics establish reference correspondence; semantic ratings establish estimated fidelity; musical ratings establish estimated plausibility of musical mapping. None alone proves perceptually superior audio.
- Synthetic data and project-authored references, single chat judge, no independent judge validation, no repeated-seed analysis, no fully blinded assessment, and configuration-specific ACE behavior limit generalization. Human editing of training data is distinct from human evaluation of outputs.
- The references listed here are methodological support (some added retrospectively). Do not claim that every cited method was executed or that published studies validate the exact PanATone rubric.

## References and links

1. [Wang et al. (2023). Self-Instruct: Aligning Language Models with Self-Generated Instructions. ACL.](https://aclanthology.org/2023.acl-long.754/) — Precedent for synthetic instruction–response examples; not the source of PanATone’s exact corpus or split.

2. [Doh et al. (2023). LP-MusicCaps: LLM-Based Pseudo Music Captioning. ISMIR.](https://zenodo.org/records/10265311) — Music-specific precedent for LLM-generated descriptive captions; not a source of our training rows.

3. [Gebru et al. (2021). Datasheets for Datasets. Communications of the ACM.](https://doi.org/10.1145/3458723) — Document dataset origin, review, splits, limitations and intended use.

4. [Gardner et al. (2020). Evaluating Models’ Local Decision Boundaries via Contrast Sets. Findings of EMNLP.](https://aclanthology.org/2020.findings-emnlp.117/) — Motivates meaning-sensitive related examples; family-disjoint splitting is our own safeguard, not their prescribed split.

5. [Qwen Team (2024). Qwen2.5 Technical Report.](https://arxiv.org/abs/2412.15115) — Backbone family and instruction-following capabilities; resource-constrained 3B selection is a project decision.

6. [Hu et al. (2022). LoRA: Low-Rank Adaptation of Large Language Models. ICLR.](https://arxiv.org/abs/2106.09685) — Parameter-efficient fine-tuning of a frozen backbone.

7. [Gong et al. (2026). ACE-Step 1.5: Pushing the Boundaries of Open-Source Music Generation. Technical report.](https://arxiv.org/abs/2602.00744) — Music generation architecture and music-specialized language model.

8. [Zhang et al. (2020). BERTScore: Evaluating Text Generation with BERT. ICLR.](https://arxiv.org/abs/1904.09675) — Contextual token matching for reference-based precision, recall and F1.

9. [He et al. (2021). DeBERTa: Decoding-enhanced BERT with Disentangled Attention. ICLR.](https://arxiv.org/abs/2006.03654) — Encoder architecture used for BERTScore; see implementation link for 18-layer setting.

10. [Lin (2004). ROUGE: A Package for Automatic Evaluation of Summaries.](https://aclanthology.org/W04-1013/) — N-gram and longest common subsequence reference metrics.

11. [Liu et al. (2023). G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment. EMNLP.](https://aclanthology.org/2023.emnlp-main.153/) — Criterion-based LLM evaluation. Our integer rubric and chat procedure are adaptations, not an exact reproduction of G-Eval.

12. [Zhong et al. (2022). Towards a Unified Multi-Dimensional Evaluator for Text Generation. EMNLP.](https://aclanthology.org/2022.emnlp-main.131/) — Separating evaluation dimensions such as relevance and coherence; UniEval is not the final judge.

13. [Honovich et al. (2022). TRUE: Re-evaluating Factual Consistency Evaluation. NAACL.](https://aclanthology.org/2022.naacl-main.287/) — Motivates separate fidelity/contradiction checks; does not validate our metaphor rubric or imply use of TRUE in the final experiment.

14. [Pal, Das and Srihari (2025). Harmonious Minds: Benchmarking Intertwined Reasoning of Human Personality and Musical Preference. IJCNLP-AACL Findings.](https://aclanthology.org/2025.findings-ijcnlp.126/) — Closest precedent for evaluating inference about humans and appropriate musical choices as separate tasks, using rubric-based explanation assessment.

15. [Eerola, Friberg and Bresin (2013). Emotional expression in music: contribution, linearity, and additivity of primary musical cues. Frontiers in Psychology.](https://doi.org/10.3389/fpsyg.2013.00487) — Empirical support for relevance of mode, tempo, dynamics, articulation, timbre and register to expressed emotion.

16. [Juslin and Lindström (2010/2011). Musical Expression of Emotions: Modelling Listeners’ Judgements of Composed and Performed Features. Music Analysis.](https://doi.org/10.1111/j.1468-2249.2011.00323.x) — Evidence on melody, rhythm, tempo, mode, pitch, sound level, articulation and timbre; no deterministic metaphor-to-music mapping.

17. [Johnson and Larson (2003). “Something in the Way She Moves”—Metaphors of Musical Motion. Metaphor and Symbol.](https://doi.org/10.1207/S15327868MS1802_1) — Conceptual grounding for motion, force, direction and landscape metaphors in musical meaning.

18. [Ding et al. (2025). Enhancing Text-to-Music Generation through Retrieval-Augmented Prompt Rewrite. ISMIR late-breaking demo.](https://ismir2025program.ismir.net/lbd_443.html) — Direct precedent for novice-to-expert music prompt enhancement; not a method implemented in the final experiment.

19. [Lee and Lee (2024). Do Captioning Metrics Reflect Music Semantic Alignment?](https://arxiv.org/abs/2411.11692) — Why text overlap alone is insufficient for judging musical meaning; study concerns music captioning, not our exact task.

20. [Zheng et al. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. NeurIPS.](https://arxiv.org/abs/2306.05685) — LLM judgments and risks of verbosity, position and self-preference bias; motivates anonymization and reporting limitations.

21. [Field and Welsh (2007). Bootstrapping Clustered Data. JRSS Series B.](https://doi.org/10.1111/j.1467-9868.2007.00593.x) — Resampling whole related-item families rather than treating every statement as independent.

22. [Ribeiro et al. (2020). Beyond Accuracy: Behavioral Testing of NLP Models with CheckList. ACL.](https://aclanthology.org/2020.acl-main.442/) — Rationale for evaluating multiple capabilities and testing evaluators with controlled examples; final chat judge was not independently calibrated.

### Implementation links
- [Qwen2.5-3B-Instruct model card](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct)
- [ACE-Step 4B checkpoint](https://huggingface.co/ACE-Music/acestep-5Hz-lm-4B)
- [ACE-Step native formatting guide](https://github.com/ace-step/ACE-Step-1.5/blob/main/docs/en/GRADIO_GUIDE.md)
- [ACE-Step source repository](https://github.com/ace-step/ACE-Step-1.5)
- [BERTScore implementation / encoder-layer mapping](https://github.com/Tiiiger/bert_score/blob/master/bert_score/utils.py)
- [DeBERTa-large-MNLI model card](https://huggingface.co/microsoft/deberta-large-mnli)

The full package contains the exact original rubric, generation prompts, datasets, code, raw generations, completed scores and manifests. Model weights, private cloud files, human-review records and audio-study data are not bundled.

## Prompt 2 completion addendum (2026-12-02)

The same rubric was applied directly in chat to 400 reference comparisons and 200 new caption candidates. The 100 identical ACE captions reuse the Prompt 1 ratings. See `05_Prompt2_Complete_Rubric_Assessment.md` and `prompt2_rubric_results/`. These are single-judge text ratings, not independently validated human or audio measurements. Earlier pending-status descriptions are historical.
