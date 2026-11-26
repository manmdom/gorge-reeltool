#!/usr/bin/env python3
"""Libyan-friendly edge-tts wrapper used as reference for ReelTool.

  python tts_gen.py "مرحبا" -o voice.wav
  python tts_gen.py storyboard.json --outdir build/tts

Delegates to the shared edge-tts-voiceover implementation so timing files stay
identical across both skills.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = os.path.normpath(os.path.join(HERE, "..", "..", "edge-tts-voiceover", "scripts"))
sys.path.insert(0, EDGE)
from tts_edge import synth_line, synth_storyboard  # noqa: E402

FEMALE = "ar-LY-ImanNeural"
MALE = "ar-LY-OmarNeural"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("text_or_storyboard")
    ap.add_argument("-o", "--out", default="out/voice.wav")
    ap.add_argument("--outdir", default="build/tts")
    ap.add_argument("--voice", default=MALE)
    ap.add_argument("--rate", default="-4%")
    ap.add_argument("--pitch", default="-2Hz")
    ap.add_argument("--gender", choices=["female", "male"])
    a = ap.parse_args()
    voice = FEMALE if a.gender == "female" else (MALE if a.gender == "male" else a.voice)
    if a.text_or_storyboard.endswith(".json"):
        sb = json.load(open(a.text_or_storyboard, encoding="utf-8"))
        durs = synth_storyboard(sb, a.outdir, voice, a.rate, "line")
        print(f"{len(durs)} lines -> {a.outdir}/words.json")
    else:
        d, words = synth_line(a.text_or_storyboard, a.out, voice, a.rate, a.pitch)
        print(f"{a.out} {d:.2f}s {len(words)} words")


if __name__ == "__main__":
    main()
