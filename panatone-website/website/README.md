# PanATone website

A Quarto site with six pages: Overview, Prompt algorithm, Music pipeline,
Prompt results, Generation results (which includes an interactive listening test),
and References (acknowledgements, AI-use disclosure, audio credits, bibliography).

```
website/
├── _quarto.yml                 site + navigation config
├── index.qmd  prompt-algorithm.qmd  music-pipeline.qmd
├── results-prompt.qmd  results-generation.qmd  references.qmd
├── references.bib              copy of the paper's bibliography (feeds references.qmd)
├── assets/
│   ├── settings.js             YOU EDIT: backend URL, blind on/off
│   ├── sets.js                 generated: listening-test sets + metric verdicts
│   ├── voting.js               listening-test logic
│   └── styles.css
├── audio/                      generated: loudness-matched MP3 clips (~33 MB)
├── _generated/                 generated: results table + summary used by the page
├── backend/                    Google Apps Script that collects votes (see backend/README.md)
└── tools/prepare_site_assets.py   regenerates audio/, sets.js and _generated/
```

## Preview locally

Install [Quarto](https://quarto.org/docs/get-started/), then:

```bash
cd website
quarto preview
```

No Python or R is needed to render the site. Python 3, `pandas` and `ffmpeg` are only
needed to re-run the asset tool.

## Collecting votes (do this before sharing the link)

Out of the box the listening test runs in **demo mode**: votes live only in each visitor's
own browser. A static site can't pool votes by itself, so follow
[`backend/README.md`](backend/README.md) (about 10 minutes) and paste the web-app URL into
`assets/settings.js`. Then every vote is appended to a Google Sheet you own.

Where the data lives:

| What | Where |
|:--|:--|
| Everyone's votes | the Google Sheet (one row per visitor and set) |
| This browser's votes | `window.PanAToneVotes` in the browser console, or the "Data (for the project team)" panel at the bottom of the listening test (CSV/JSON download) |
| Community counts | `window.PanATone.aggregate` |

Each vote records: a random session id, set id, `choice` (`pipeline` or `ace`),
`a_is_pipeline` (the random A/B order), `chosen_position`, and timestamps. No names, emails
or IP addresses are stored.

## Publish on GitHub Pages

One-time setup, from the `website/` folder:

```bash
quarto publish gh-pages
```

This builds the site and creates the `gh-pages` branch. Then in the repository go to
**Settings → Pages**, choose **Deploy from a branch**, and select `gh-pages` / `(root)`.
The site appears at `https://elywang394.github.io/panatone-ai/`.

After that, `.github/workflows/publish-site.yml` republishes automatically whenever you push
changes under `website/` to `main`. (That workflow is the standard Quarto one but has not
been run from this repository, so check the Actions tab after your first push.)

## Updating the listening test

- **Change the sets or re-encode audio:** edit `SETS` in `tools/prepare_site_assets.py`, then
  ```bash
  python website/tools/prepare_site_assets.py
  ```
  This loudness-matches every clip to the same level (otherwise the louder clip tends to win
  a listening test), writes `audio/`, `assets/sets.js` and the results table. If you add a set,
  also add its id to `ALLOWED_SETS` in the Apps Script and redeploy it.
- **Show system names instead of blind A/B:** set `BLIND: false` in `assets/settings.js`.
  Blind is recommended.
- **The "genre in title" grouping** (Disco, Lo-Fi, Rock vs. the rest) is set in
  `tools/prepare_site_assets.py`. Change it there if you group differently; the page text
  updates when you re-run the tool.

## Credits and licenses

- *Happy Birthday* recording by Alexander Kläser, CC BY 3.0 (add a link to the source).
  The site's clips are loudness-matched and re-encoded, which counts as an adaptation.
- Style tracks are royalty-free music from Pixabay (Pixabay Content License). Check the
  license terms before hosting them publicly.

## References page

`references.qmd` builds its bibliography automatically from `references.bib`, which is a copy of
the report's bibliography. If you change the paper's `.bib`, copy the changes over so the site
matches. Two entries (`klaeserhappybirthday`, `pixabaymusic`) have public-facing notes in the
website copy instead of the paper's internal TODO notes, so keep those when you overwrite the
file. The acknowledgements section has a commented-out TODO for naming course staff or advisors.
