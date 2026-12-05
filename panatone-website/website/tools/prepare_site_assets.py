#!/usr/bin/env python3
"""
Prepare the audio clips, listening-test set list, and generation-results table
for the PanATone website.

Run from anywhere (paths are resolved from this file's location):

    python website/tools/prepare_site_assets.py

Needs: ffmpeg on PATH, and `pandas`.

What it does
  1. Loudness-matches every clip (-16 LUFS, two-pass EBU R128), converts it to a
     uniform 44.1 kHz stereo 128 kbps MP3, and writes it to website/audio/.
     Loudness matching matters: otherwise the louder clip tends to "win" a
     listening test regardless of style.
  2. Reads "Music Generation/.../Evaluations/<set>_end_comparison.csv" and writes
     website/assets/sets.js (the sets shown in the listening test, plus the
     automatic-metric verdicts that are revealed after a visitor votes).
  3. Writes website/_generated/generation_table.md (the per-audio results table)
     and website/_generated/generation_counts.json.

To add a listening-test set, add one entry to SETS below, then re-run.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

SITE = Path(__file__).resolve().parents[1]
REPO = SITE.parent
MUSIC = REPO / "Music Generation" / "Music Generation Audios"
EVALS = MUSIC / "Evaluations"

CONTENT = "happybirthday.mp3"

# genre_in_title: True if the style track's title names a genre (see the report's
# discussion of explicit vs. unspecified genre). Edit if you group differently.
SETS = [
    dict(id="cutecats", label="Cute Cats", genre_in_title=False,
         style="cutecats.mp3", pipeline="happybirthday(cutecatsver).wav",
         ace="Happy Birthday (Cute Cats Style) ACE.mp3"),
    dict(id="disco", label="Disco", genre_in_title=True,
         style="disco.mp3", pipeline="happybirthday(discover).wav",
         ace="Happy Birthday (Disco Instrumental Cover) ACE.mp3"),
    dict(id="jinglebells", label="Jingle Bells", genre_in_title=False,
         style="jinglebells.mp3", pipeline="happybirthday(jinglebellsver).wav",
         ace="Happy Birthday (Jingle Bells Style Instrumental) ACE.mp3"),
    dict(id="lofi2", label="Lo-Fi", genre_in_title=True,
         style="lofi2.mp3", pipeline="happybirthday(lofi2ver).wav",
         ace="Happy Birthday (Lo-Fi Chill Instrumental Cover) ACE.mp3"),
    dict(id="mistletoe", label="Mistletoe", genre_in_title=False,
         style="mistletoe.mp3", pipeline="happybirthday(mistletoever).wav",
         ace="Happy Birthday (Mistletoe Acoustic Cover) ACE.mp3"),
    dict(id="poppin", label="Poppin", genre_in_title=False,
         style="poppin.mp3", pipeline="happybirthday(poppinver).wav",
         ace="Happy Birthday (Poppin Trap Flip) ACE.mp3"),
    dict(id="rock", label="Rock", genre_in_title=True,
         style="rock.mp3", pipeline="happybirthday(rockver).wav",
         ace="Happy Birthday (Rock Instrumental Cover) ACE.mp3"),
    dict(id="spooky", label="Spooky", genre_in_title=False,
         style="spooky.mp3", pipeline="happybirthday(spookyver).wav",
         ace="Happy Birthday (Spooky Music Box Cover) ACE.mp3"),
]

TARGET_LUFS = -16.0


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def encode(src: Path, dst: Path):
    """Two-pass loudness normalisation, then encode to a uniform MP3."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    af = f"loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=11"
    p1 = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src),
              "-af", af + ":print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
    if not m:
        sys.exit(f"Could not measure loudness for {src.name}:\n{p1.stderr[-600:]}")
    s = json.loads(m.group(0))
    af2 = (af + f":measured_I={s['input_i']}:measured_TP={s['input_tp']}"
           f":measured_LRA={s['input_lra']}:measured_thresh={s['input_thresh']}"
           f":offset={s['target_offset']}:linear=true")
    p2 = run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(src),
              "-af", af2, "-ar", "44100", "-ac", "2",
              "-codec:a", "libmp3lame", "-b:a", "128k", str(dst)])
    if p2.returncode:
        sys.exit(f"ffmpeg failed for {src.name}:\n{p2.stderr[-600:]}")


def verdict(x):
    x = str(x).strip().lower()
    return {"ours": "pipeline", "ace": "ace", "tie": "tie"}.get(x, "tie")


def read_metrics(set_id):
    d = pd.read_csv(EVALS / f"{set_id}_end_comparison.csv")
    d.columns = ["Metric", "Ours", "ACE", "Control", "Closer"] + list(d.columns[5:])

    def row(prefix):
        r = d[d["Metric"].str.startswith(prefix)]
        if r.empty:
            sys.exit(f"{set_id}: no row starting with {prefix!r}")
        return r.iloc[0]

    clap, har, mg = row("CLAP sound"), row("Harmony"), row("Minorness gap")
    out = dict(
        clap=dict(pipeline=round(float(clap.Ours), 3), ace=round(float(clap.ACE), 3),
                  winner=verdict(clap.Closer)),
        harmony=dict(pipeline=round(float(har.Ours), 3), ace=round(float(har.ACE), 3),
                     winner=verdict(har.Closer)),
        minor=dict(pipeline=round(float(mg.Ours), 3), ace=round(float(mg.ACE), 3),
                   winner=verdict(mg.Closer)),
    )
    out["pipelineWins"] = sum(out[k]["winner"] == "pipeline" for k in ("clap", "harmony", "minor"))
    return out


def bold_if(v, best):
    s = f"{v:.3f}"
    return f"**{s}**" if best else s


def main():
    if not MUSIC.is_dir():
        sys.exit(f"Audio folder not found: {MUSIC}")
    audio_dir = SITE / "audio"

    print("Encoding content clip ...")
    encode(MUSIC / CONTENT, audio_dir / "content.mp3")

    sets_out = []
    for s in SETS:
        print(f"Encoding set: {s['id']} ...")
        for kind in ("style", "pipeline", "ace"):
            encode(MUSIC / s[kind], audio_dir / s["id"] / f"{kind}.mp3")
        sets_out.append(dict(
            id=s["id"], label=s["label"], genreInTitle=s["genre_in_title"],
            style=f"audio/{s['id']}/style.mp3",
            pipeline=f"audio/{s['id']}/pipeline.mp3",
            ace=f"audio/{s['id']}/ace.mp3",
            metrics=read_metrics(s["id"]),
        ))

    # ---- assets/sets.js
    (SITE / "assets").mkdir(exist_ok=True)
    js = ("// GENERATED by tools/prepare_site_assets.py - do not edit by hand.\n"
          "window.PANATONE_CONTENT = \"audio/content.mp3\";\n"
          "window.PANATONE_SETS = " + json.dumps(sets_out, indent=2) + ";\n")
    (SITE / "assets" / "sets.js").write_text(js, encoding="utf-8")

    # ---- _generated/generation_table.md
    lines = [
        "| Style audio | Genre in title? | CLAP similarity ↑ (Pipeline / ACE) | Harmony ↑ (Pipeline / ACE) | Minor-ness gap ↓ (Pipeline / ACE) | Closer on |",
        "|:--|:-:|:-:|:-:|:-:|:-:|",
    ]
    wins = 0
    for s in sets_out:
        m = s["metrics"]
        cells = []
        for key in ("clap", "harmony", "minor"):
            a, b = m[key]["pipeline"], m[key]["ace"]
            cells.append(f"{bold_if(a, m[key]['winner'] == 'pipeline')} / "
                         f"{bold_if(b, m[key]['winner'] == 'ace')}")
        w = m["pipelineWins"]
        wins += w >= 2
        who = f"Pipeline ({w} of 3)" if w >= 2 else f"ACE-Step ({3 - w} of 3)"
        lines.append(f"| {s['label']} | {'yes' if s['genreInTitle'] else 'no'} | "
                     + " | ".join(cells) + f" | {who} |")

    def split_wins(flag):
        group = [s for s in sets_out if s["genreInTitle"] == flag]
        return sum(s["metrics"]["pipelineWins"] >= 2 for s in group), len(group)

    gw, gn = split_wins(True)
    nw, nn = split_wins(False)
    (SITE / "_generated").mkdir(exist_ok=True)
    (SITE / "_generated" / "generation_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (SITE / "_generated" / "generation_counts.json").write_text(json.dumps(dict(
        total=len(sets_out), pipeline_closer=wins,
        explicit_genre=dict(pipeline_closer=gw, total=gn),
        no_explicit_genre=dict(pipeline_closer=nw, total=nn)), indent=2), encoding="utf-8")
    def names(flag):
        return ", ".join(s["label"] for s in sets_out if s["genreInTitle"] == flag)

    summary_md = (
        f"- **Overall:** the pipeline was closer than ACE-Step on at least 2 of 3 metrics "
        f"for **{wins} of {len(sets_out)}** style audios.\n"
        f"- **Titles that name a genre** ({names(True)}): pipeline closer on **{gw} of {gn}**.\n"
        f"- **Titles that name no genre** ({names(False)}): pipeline closer on **{nw} of {nn}**.\n"
    )
    (SITE / "_generated" / "generation_summary.md").write_text(summary_md, encoding="utf-8")
    print(f"Done. Pipeline closer on {wins}/{len(sets_out)} "
          f"(explicit genre {gw}/{gn}, no explicit genre {nw}/{nn}).")


if __name__ == "__main__":
    main()
