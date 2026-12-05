# PanATone evaluation materials

Start with `01_Methodology_and_References.md`. `02_Rubric_and_Judging_Guidelines.md` is a readable rendering of the original `rubric.json`; `03_Original_Generation_Prompts.md` contains exact system prompts.

- `datasets/`: all three final 760-row datasets and a new structural audit. Human review records are not present.
- `training_code/`: training notebooks and scripts for all three strategies.
- `evaluation_code/`: no-API Prompt 1 notebook and script, ACE repair, and prepared Prompt 2 notebook and script. These are original artifacts, not rerun here.
- `prompt1_raw_and_blinded/`: original repaired output archives, anonymized tables, model keys, raw failed ACE outputs and metrics. Private mapping keys should not be shown to new independent judges before scoring.
- `prompt1_complete_results/`: all final Prompt 1 scores, summaries, paired comparisons, manifests and historical partial target scores. The 400-row complete target ratings supersede the partial file. See evaluation_status.json for actual completion.

Scope: final text-level evaluation; earlier abandoned evaluator experiments and audio study are not bundled. Prompt 2 final ratings and Prompt 3 final evaluation notebook/results are not available yet. Trained weights are not bundled; use your original saved adapter archives. Review scope, personnel and verification of human editing need separate documentation by the project author. No paper PDFs included; references are linked. The readable judging guide is a consolidation of the actual rubric, not a verbatim transcript of the historical ChatGPT judging sessions.

## Version 3 status update

Prompt 2 all three text-level checks are complete. Start with `05_Prompt2_Complete_Rubric_Assessment.md` and `prompt2_rubric_results/evaluation_status.json`; they supersede pending statuses in the preserved historical documents and raw run outputs. Prompt 3 notebook is included; its results remain pending. Original scores, data and code are preserved.
