#!/usr/bin/env python3
"""Procedural audio studio for Arabic short videos (repaired from the supplied ReelTool bundle).

Generates licence-free mood BGM, transitions and UI-style sound effects with
numpy + scipy. No API key, no downloads, no audio assets needed.

  python audio_studio.py --mood cinematic --duration 30 -o bgm.wav
  python audio_studio.py --meta scenes.json -o sfx.wav
"""
import argparse
import json
import math
import os
import wave

import numpy as np
from scipy.signal import butter, filtfilt

SR = 44100
_RNG = np.random.default_rng(7)


def adsr(n, a=0.02, d=0.08, s=0.7, r=0.2, sr=SR):
    """Attack/decay/sustain/release envelope of length n."""
    a_n, d_n, r_n = max(1, int(a * sr)), max(1, int(d * sr)), max(1, int(r * sr))
    s_n = max(0, n - a_n - d_n - r_n)
    if s_n == 0:
        return np.linspace(1, 0, n)
    env = np.concatenate([
        np.linspace(0, 1, a_n),
        np.linspace(1, s, d_n),
        np.full(s_n, s),
        np.linspace(s, 0, r_n),
    ])
    return env[:n]


def tone(freq, dur, kind="sine", sr=SR, phase=0.0):
    t = np.arange(max(1, int(dur * sr))) / sr
    p = 2 * np.pi * freq * t + phase
    if kind == "triangle":
        y = 2 / np.pi * np.arcsin(np.sin(p))
    elif kind == "saw":
        y = 2 * (p / (2 * np.pi) - np.floor(p / (2 * np.pi) + 0.5))
    elif kind == "square":
        y = np.sign(np.sin(p))
    else:
        y = np.sin(p)
    return y * adsr(len(t), a=min(0.03, dur * 0.1), r=min(0.25, dur * 0.4), sr=sr)


def noise(dur, sr=SR):
    return _RNG.normal(0, 1, max(1, int(dur * sr)))


def lowpass(x, cutoff=4000, sr=SR):
    b, a = butter(3, min(cutoff, sr * 0.45) / (sr * 0.5), btype="low")
    return filtfilt(b, a, x, axis=0)


def highpass(x, cutoff=300, sr=SR):
    b, a = butter(2, max(cutoff, 20) / (sr * 0.5), btype="high")
    return filtfilt(b, a, x, axis=0)


def reverb(x, mix=0.18):
    out = np.array(x, dtype=float, copy=True)
    for delay, gain in ((0.031, 0.42), (0.073, 0.28), (0.131, 0.19), (0.217, 0.11)):
        d = int(delay * SR)
        if d >= len(out):
            continue
        tail = np.zeros_like(out)
        tail[d:] = out[:-d] * gain
        out = out + tail * mix
    return out


def stereo(x, width=0.35):
    y = np.asarray(x, dtype=float)
    if y.ndim == 1:
        y = np.repeat(y[:, None], 2, axis=1)
    left = y[:, 0] + width * y[:, 1]
    right = y[:, 1] + width * y[:, 0]
    return np.stack([left, right], axis=1) * 0.85


# ---------------------------------------------------------------- sound effects
def whoosh(dur=0.7):
    x = noise(dur) * adsr(int(dur * SR), a=dur * 0.3, r=dur * 0.6)
    return lowpass(x, 2600)


def click(dur=0.08):
    return (tone(1800, dur, "square") + noise(dur) * 0.6) * adsr(int(dur * SR), a=0.002, r=dur * 0.8)


def camera(dur=0.12):
    return click(dur * 0.5) * 0.6 + tone(900, dur, "triangle") * 0.4


def paper(dur=0.4):
    return highpass(noise(dur) * adsr(int(dur * SR), a=0.02, r=dur * 0.7), 900) * 0.7


def sparkle(dur=0.6):
    t = np.arange(int(dur * SR)) / SR
    y = np.zeros_like(t)
    for i, f in enumerate((1320, 1760, 2640, 3520)):
        y += np.sin(2 * np.pi * f * t + i) * np.exp(-(i + 1) * 2.5 * t / dur)
    return y * adsr(len(t), a=0.01, r=dur * 0.5) * 0.5


def swoosh(dur=0.5):
    t = np.arange(int(dur * SR)) / SR
    f = 300 + 2400 * t / dur
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * adsr(len(t), a=dur * 0.2, r=dur * 0.6)
    return lowpass(y + noise(dur) * 0.25, 4000)


def tick(dur=0.05):
    return tone(2400, dur, "square") * adsr(int(dur * SR), a=0.001, r=dur * 0.9) * 0.6


def pop(dur=0.12):
    t = np.arange(int(dur * SR)) / SR
    f = 700 * np.exp(-8 * t / dur) + 120
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-7 * t / dur)


def impact(dur=0.9):
    t = np.arange(int(dur * SR)) / SR
    y = np.sin(2 * np.pi * (70 + 40 * np.exp(-9 * t / dur)) * t) + noise(dur) * 0.5
    return y * np.exp(-5 * t / dur)


def reverse_cymbal(dur=1.0):
    x = highpass(noise(dur), 2500)
    return x * np.linspace(0.02, 1, len(x)) * adsr(len(x), a=0, r=dur * 0.25)


def riser(dur=1.2):
    t = np.arange(int(dur * SR)) / SR
    f = 180 * (2 ** (t / dur * 2.5))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.linspace(0.05, 1, len(t)) * 0.5


def glitch(dur=0.25):
    x = noise(dur) * adsr(int(dur * SR), a=0.005, r=dur * 0.8)
    x[:: max(1, int(0.01 * SR))] *= -1
    return highpass(x, 700) * 0.7


def chime(dur=1.2):
    t = np.arange(int(dur * SR)) / SR
    y = sum(np.sin(2 * np.pi * f * t) * np.exp(-3 * i * t / dur)
            for i, f in enumerate((660, 880, 1100, 1320)))
    return y * 0.35


_SFX = {
    "whoosh": whoosh, "click": click, "camera": camera, "paper": paper,
    "sparkle": sparkle, "swoosh": swoosh, "tick": tick, "pop": pop,
    "impact": impact, "riser": riser, "glitch": glitch, "chime": chime,
    "reverse_cymbal": reverse_cymbal,
}


def sfx(name, dur=0.6):
    fn = _SFX.get(name, click)
    return fn(dur)


# ---------------------------------------------------------------- mood BGM
MOODS = {
    "cinematic": {"root": 110.0, "scale": [0, 3, 7, 10, 12], "cutoff": 2600, "pace": 0.55, "kind": "sine"},
    "warm": {"root": 130.81, "scale": [0, 4, 7, 9, 12], "cutoff": 2200, "pace": 0.65, "kind": "triangle"},
    "curious": {"root": 146.83, "scale": [0, 2, 7, 9, 12], "cutoff": 3200, "pace": 0.75, "kind": "triangle"},
    "calm": {"root": 98.0, "scale": [0, 5, 7, 12, 14], "cutoff": 1800, "pace": 0.45, "kind": "sine"},
    "energetic": {"root": 164.81, "scale": [0, 3, 5, 7, 10], "cutoff": 4200, "pace": 0.95, "kind": "saw"},
}


def generate_bgm(dur, mood="cinematic", with_sfx=True, meta=None):
    """Return stereo BGM array at SR. Optionally place SFX at scene starts."""
    dur = max(1.0, float(dur))
    n = int(dur * SR)
    t = np.arange(n) / SR
    spec = MOODS.get(mood, MOODS["cinematic"])
    root, scale = spec["root"], spec["scale"]
    pad = np.zeros(n)
    for i, semi in enumerate(scale[:3]):
        f = root * (2 ** (semi / 12))
        pad += np.sin(2 * np.pi * f * t + i * 0.7) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t + i))
    pad *= adsr(n, a=0.8, r=1.5) * 0.32

    beat = 60.0 / (spec["pace"] * 100.0)
    step = max(0.18, beat / 2)
    arp = np.zeros(n)
    idx = 0
    pos = 0.0
    while pos < dur:
        semi = scale[idx % len(scale)] + (12 if idx % 8 >= 4 else 0)
        f = root * 2 * (2 ** (semi / 12))
        length = min(step * 0.9, dur - pos)
        if length > 0.02:
            s = tone(f, length, spec["kind"]) * 0.26
            at = int(pos * SR)
            arp[at:at + len(s)] += s
        pos += step
        idx += 1

    bass = np.zeros(n)
    for bar in range(int(dur / (beat * 4)) + 1):
        pos = bar * beat * 4
        semi = scale[bar % 3]
        s = tone(root * (2 ** (semi / 12)) / 2, min(beat * 3.6, max(0.2, dur - pos)), "sine") * 0.38
        at = int(pos * SR)
        bass[at:at + len(s)] += s

    perc = np.zeros(n)
    for pos in np.arange(0, dur, beat):
        at = int(pos * SR)
        s = tick(0.05) if int(pos / beat) % 2 else pop(0.12) * 0.35
        perc[at:at + len(s)] += s * 0.25

    x = pad + arp + bass + perc
    x = lowpass(x, spec["cutoff"])

    if with_sfx:
        points = []
        if meta:
            for scene in meta.get("scenes", []):
                try:
                    points.append(float(scene.get("start", 0)))
                except (TypeError, ValueError):
                    pass
        if not points:
            points = [dur * 0.5]
        for point in points[:12]:
            at = int(max(0.0, min(dur - 0.8, point)) * SR)
            s = np.zeros(int(0.6 * SR))
            w = whoosh(0.55) * 0.22
            c = click(0.06) * 0.12
            s[:len(w)] += w
            s[:len(c)] += c
            x[at:at + len(s)] += s[:max(0, n - at)]

    x = reverb(x, 0.16)
    x = stereo(x, 0.32)
    fade = np.minimum(1, t / 0.8) * np.minimum(1, np.maximum(0, (dur - t) / 1.2))
    x *= fade[:, None]
    x /= np.max(np.abs(x)) + 1e-9
    return x * 0.85


def render_scene_audio(meta_path, out_wav):
    """Compose a single SFX bed from a scenes.json metadata file."""
    meta = json.load(open(meta_path, encoding="utf-8"))
    dur = float(meta.get("duration", 10))
    out = np.zeros((int(dur * SR) + 1, 2))
    for scene in meta.get("scenes", []):
        start = float(scene.get("start", 0))
        for event in scene.get("sfx", []):
            name = event.get("type", "click")
            length = float(event.get("duration", 0.4))
            at = start + float(event.get("at", 0))
            s = stereo(sfx(name, length), 0.25)
            k = int(max(0, at) * SR)
            rows = min(len(s), len(out) - k)
            if rows > 0:
                out[k:k + rows] += s[:rows]
    out /= np.max(np.abs(out)) + 1e-9
    write_wav(out_wav, out)


def write_wav(path, x, sr=SR):
    y = np.asarray(x, dtype=float)
    if y.ndim == 1:
        y = np.repeat(y[:, None], 2, axis=1)
    pcm = np.clip(y, -1, 1)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((pcm * 32767).astype(np.int16).tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mood", default="cinematic", choices=sorted(MOODS))
    ap.add_argument("--duration", type=float, default=20)
    ap.add_argument("--meta", help="scenes.json for scene-triggered SFX")
    ap.add_argument("-o", "--out", default="bgm.wav")
    a = ap.parse_args()
    if a.meta:
        render_scene_audio(a.meta, a.out)
    else:
        meta = {"scenes": [{"start": a.duration * i / 5} for i in range(1, 5)]}
        write_wav(a.out, generate_bgm(a.duration, a.mood, meta=meta))
    print(f"wrote {a.out} ({a.duration:.1f}s, {SR} Hz stereo)")


if __name__ == "__main__":
    main()
