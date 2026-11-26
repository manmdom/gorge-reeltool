#!/usr/bin/env bash
# Install an open Arabic display font (Cairo) locally. Cloud render uses Noto Naskh Arabic
# from fonts-noto-core because it is already in the Docker image and keeps memory low.
set -euo pipefail
mkdir -p /usr/share/fonts/truetype/cairo
curl -fsSL -o /usr/share/fonts/truetype/cairo/Cairo-Regular.ttf \
  https://raw.githubusercontent.com/google/fonts/main/ofl/cairo/Cairo%5Bslnt%2Cwght%5D.ttf
fc-cache -f >/dev/null
fc-match Cairo
