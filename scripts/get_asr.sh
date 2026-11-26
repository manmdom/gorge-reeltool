#!/usr/bin/env bash
# Optional offline word-timing via faster-whisper. Not enabled on Render free tier.
set -euo pipefail
python3 -m pip install --no-cache-dir faster-whisper
python3 - <<'PY'
from faster_whisper import WhisperModel
WhisperModel("tiny", device="cpu", compute_type="int8")
print("faster-whisper ready")
PY
