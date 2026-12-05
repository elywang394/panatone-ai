# PanATone

**Semantic Style to Musical Translation and Algorithmic Approaches to Style Transfer**
Stanford CS230 project by Shivani Mruthyunjaya and Erin Wang.

Existing music generation systems mostly condition on explicit musical attributes such as genre, instrumentation, and tempo. PanATone explores two ways of going beyond that:

1. **Semantic-to-musical translation.** Three independently fine-tuned Qwen2.5-3B-Instruct models turn a subjective statement (for example, "like it is being played in an old library") into a musical style prompt. Each model uses a different interpretation approach:
   - **Semantic Core (SC):** emotional meaning
   - **Audible Sensation (AS):** sensory perception
   - **Musical Behavior (MB):** behavioral dynamics
2. **Music generation without learning.** An algorithmic pipeline takes a content audio and a style audio, extracts the content melody, and re-renders it with the style audio's key, instrumentation, and tempo while keeping the content recognizable.

## Repository structure

```
panatone-ai/
├── PanATone_Evaluation_Documentation/   # Text-level models: data, training, evaluation
│   ├── datasets/                        # Three 760-example datasets (SC, AS, MB)
│   ├── training_code/                   # LoRA fine-tuning notebooks and scripts
│   ├── evaluation_code/                 # Evaluation notebooks and scripts
│   ├── prompt{1,2,3}_*/                 # Raw outputs, blinded files, and results per strategy
│   ├── 01_Methodology_and_References.md
│   ├── 02_Rubric_and_Judging_Guidelines.md
│   ├── 03_Original_Generation_Prompts.md
│   ├── 06_Prompt3_Complete_Rubric_Assessment.md
│   ├── 07_All_Three_Strategies_Comparison.md
│   └── V4_README.md                     # Archive notes and status (supersedes older READMEs)
└── Music Generation/                    # Audio pipeline and its evaluation
    ├── MusicGeneration_StyleTransfer.ipynb       # Pipeline notebook
    ├── MusicGeneration_Style_Comparison.ipynb    # CLAP / harmony / minor-ness comparison
    └── Music Generation Audios/
        ├── Evaluations/                 # Per-audio scorecards (CSV)
        └── *.mp3, *.wav                 # Style audios, content audio, pipeline and ACE outputs
```

## 1. Semantic-to-musical translation

**Data.** Three synthetic datasets of 760 examples each (15 semantic categories, contrastive statement families), split 600 train / 60 validation / 100 test per approach. Each example has a user statement, extracted interpretation, and a target musical caption. They were generated with an LLM and reviewed and structurally validated by the team. See `datasets/dataset_structural_verification.json`.

**Training.** Qwen2.5-3B-Instruct fine-tuned with LoRA (rank 16, alpha 32, dropout 0.05) on the attention and feed-forward projections. Loss is cross-entropy over response tokens only. Training uses AdamW, a learning rate of 2e-5 with 5% warmup and linear decay, five epochs, batch size 4 with gradient accumulation, weight decay 0.01, and gradient clipping at 1.0. Code is in `training_code/` (Colab and Kaggle notebooks, plus `.py` scripts).

**Evaluation.** Each PanATone model was evaluated on the same 100 test statements against pretrained Qwen2.5-3B-Instruct and ACE-Step 5Hz LM 4B:

| Aspect | Method |
| --- | --- |
| Target Agreement | BERTScore, ROUGE-1/2/L, and a five-criterion rubric (ACE-Step excluded) |
| Semantic Alignment | Five-criterion rubric on style prompts against user statements |
| Musical Alignment | Six-criterion rubric |

Rubric scores are 1 to 5, assigned by an LLM judge. The rubric is in `rubric.json` and `02_Rubric_and_Judging_Guidelines.md`. Aggregate numbers are in `07_All_Three_Strategies_Comparison.md`.

| Approach | Model | Semantic | Musical |
| --- | --- | --- | --- |
| – | ACE-Step | 2.51 | 2.98 |
| SC | Qwen / PanATone | 3.97 / **4.54** | 3.79 / **4.61** |
| AS | Qwen / PanATone | 3.52 / **4.60** | 3.45 / **4.81** |
| MB | Qwen / PanATone | 3.65 / **4.44** | 3.64 / **4.68** |

## 2. Music generation without learning

**Pipeline.** Built from scratch after Neural Style Transfer for music mixing did not give audibly accurate or aesthetic results. It uses `librosa`, `pretty_midi`, `Demucs`, `Basic Pitch`, and `Beat This`:

1. Measure style-audio features (tempo, spectral contrast, brightness, percussive balance).
2. Split the content song into stems with Demucs and pass the stems and full mix to Basic Pitch for note candidates.
3. Decode the melody from local pulse and pitch range, and correct large octave jumps against the previous three notes.
4. Extract tempo, bar grid, and key with Beat This, refined with downbeat estimates and surrounding-measure matching.
5. Render the melody with sounds sampled from the style audio (converted to minor if the style audio is minor).
6. Generate the backing from the content song's beats and stylized chords plus the style audio's pulse and groove, and mix it with the melody.

**Baseline.** ACE-Step 1.5, given the same content and style audio and prompted to produce audio in the style of the reference that keeps the content melody recognizable.

**Evaluation.** Eight style audios from [Pixabay](https://pixabay.com/music/) (cutecats, disco, jinglebells, lofi2, mistletoe, poppin, rock, spooky). The content audio is a recording of *Happy Birthday*. Audio is level-matched, cut into 10 s windows with a 5 s hop, and scored against the style audio with:

- **CLAP similarity:** cosine similarity of CLAP embeddings (`laion/clap-htsat-unfused`) to the style audio's average embedding.
- **Harmony:** correlation of pitch-class (chroma) profiles with the style audio, maximized over all 12 key shifts so transposition is ignored.
- **Minor-ness gap:** absolute difference between the candidate's and style audio's minor-ness (best minor key-profile fit minus best major fit).
- **CLAP bootstrap:** a stability summary of the CLAP comparison across window resamples. It is **not** a separate metric and is not used to decide winners.

A **control** scores the first half of the style audio against its second half and gives a rough upper bound. An audio counts as a win for the pipeline if it is closer than ACE-Step on at least two of the three metrics. The pipeline won on 5 of 8 audios, tending to win when the style audio has no explicit genre, while ACE-Step did better with explicit genres such as lo-fi. This is a small sample, so read it as "closer on a majority of tested audios," not a general claim.

**Files.**
- `*ver.wav` (for example `happybirthday(cutecatsver).wav`) are pipeline outputs.
- `Happy Birthday (… ) ACE.mp3` are ACE-Step outputs.
- `Evaluations/<name>_style_scorecard.csv`, `_mode_evidence.csv`, and `_end_comparison.csv` hold the full scores, mode evidence, and per-metric verdicts for each style audio.

## Running the code

- **Fine-tuning:** open a notebook in `PanATone_Evaluation_Documentation/training_code/` in Colab or Kaggle with a GPU, or run the matching `.py` script. Requires `torch`, `transformers`, `peft`, `pandas`, and `tqdm`. Trained adapter weights are not included.
- **Music comparison:** open `Music Generation/MusicGeneration_Style_Comparison.ipynb` in Colab. It reads audio from Google Drive (edit `ROOT` and `MIX_FILES` at the top), requires `ffmpeg`, `librosa`, `torch`, and `transformers`, and writes the scorecard CSVs next to the audio.

## Notes and limitations

- The text-level datasets are synthetic and small, and rubric scoring is done by an LLM judge, which may introduce bias. No independent human validation of the final models is claimed.
- Human evaluation of the final fine-tuned models and of the audio generated from their prompts has not been done. An earlier preliminary study (12 participants, 10 statements) used Happy Birthday audio generated with ACE-Step.
- Quantitative style metrics are rough proxies. Listening is a more reliable comparison, and the pipeline is limited by the instrument sounds available to it, so styles that depend on distinctive timbre or genre-specific sound are captured less well.
- Model weights are not bundled.

## Licenses and attributions

- Style audios are royalty-free tracks from Pixabay, used under the [Pixabay Content License](https://pixabay.com/service/license-summary/).
- The *Happy Birthday* content recording is by Alexander Kläser (CC BY 3.0).
- The synthetic datasets were created for this project and have no established distribution license.
- Base model: Qwen2.5-3B-Instruct. Baseline: ACE-Step. See `01_Methodology_and_References.md` for references.

## Citation

If you use this work, please cite the CS230 project report: Mruthyunjaya, S. and Wang, E., *PanATone: Semantic Style to Musical Translation and Algorithmic Approaches to Style Transfer*, Stanford CS230, 2026.
