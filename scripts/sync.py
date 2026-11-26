#!/usr/bin/env python3
"""Word-level timing for Arabic narration (reference implementation).

Primary path in GorgeReels: edge-tts WordBoundary events (no model download).
This file keeps the supplied faster-whisper path for offline/advanced use:

  python sync.py audio.wav --text "مرحبا بالعالم" -o words.json
  python sync.py audio.wav --whisper-model small -o words.json
"""
import argparse
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

SR = 16000


def norm(text):
    """Normalise Arabic for word matching (repaired from the PDF extraction)."""
    text = re.sub(r"[\u064B-\u065F\u0670]", "", text)
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"[ىئ]", "ي", text)
    text = re.sub(r"ؤ", "و", text)
    text = re.sub(r"[^-\w\u0600-\u06FF\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def read_pcm(path):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-",
    ])
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def energy_words(x, text, win=0.04):
    """Fallback: align words to energy peaks when ASR is unavailable."""
    words = norm(text).split()
    if not words:
        return []
    n = max(1, int(len(x) / SR / win))
    env = np.array([np.sqrt(np.mean(x[i * int(win * SR):(i + 1) * int(win * SR)] ** 2) + 1e-12)
                    for i in range(n)])
    cuts = np.linspace(0, n, len(words) + 1).astype(int)
    out = []
    for i, w in enumerate(words):
        seg = env[cuts[i]:max(cuts[i] + 1, cuts[i + 1])]
        peak = int(np.argmax(seg)) + cuts[i]
        start = (peak - 1) * win
        end = min(len(x) / SR, start + max(0.16, len(w) / 12))
        out.append({"text": w, "start": round(max(0, start), 3), "end": round(end, 3)})
    return out


def whisper_words(x, text, model_size="small"):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise SystemExit("faster-whisper not installed; run scripts/get_asr.sh or use --text fallback")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(x, language="ar", word_timestamps=True, vad_filter=True)
    wanted = norm(text).split()
    found = []
    for seg in segments:
        for w in seg.words or []:
            found.append({"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
    if wanted and found:
        # crude re-label: keep ASR timings, restore original spelling by index
        for i, w in enumerate(found):
            if i < len(wanted):
                w["text"] = wanted[i]
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("audio")
    ap.add_argument("--text", default="", help="narration text for the energy fallback")
    ap.add_argument("--whisper-model", help="use faster-whisper with this model size")
    ap.add_argument("-o", "--out", default="words.json")
    a = ap.parse_args()
    x = read_pcm(a.audio)
    if a.whisper_model:
        words = whisper_words(x, a.text, a.whisper_model)
    else:
        words = energy_words(x, a.text or "نص غير محدد")
    json.dump(words, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(words)} words -> {a.out}")


if __name__ == "__main__":
    main()
