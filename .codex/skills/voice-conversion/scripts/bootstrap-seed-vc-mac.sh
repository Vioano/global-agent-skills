#!/usr/bin/env bash
set -euo pipefail

AI_VOICE_HOME="${AI_VOICE_HOME:-/Users/nikolastar/Projects/AI-voice}"
SEED_VC_DIR="${SEED_VC_DIR:-$AI_VOICE_HOME/seed-vc}"
SEED_VC_REPO="${SEED_VC_REPO:-https://github.com/Plachtaa/seed-vc.git}"
PYTHON_VERSION="${SEED_VC_PYTHON_VERSION:-3.10}"

if ! command -v uv >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    brew install uv
  else
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
  fi
fi
if ! command -v ffmpeg >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    brew install ffmpeg
  else
    echo "ffmpeg not found. Install ffmpeg before conversion." >&2
    exit 1
  fi
fi

mkdir -p "$AI_VOICE_HOME/work" "$AI_VOICE_HOME/references" "$AI_VOICE_HOME/outputs/seed-vc"

if [[ ! -d "$SEED_VC_DIR/.git" ]]; then
  git clone "$SEED_VC_REPO" "$SEED_VC_DIR"
fi

uv venv "$SEED_VC_DIR/.venv" --python "$PYTHON_VERSION"
uv pip install --python "$SEED_VC_DIR/.venv/bin/python" --upgrade "pip==24.0" setuptools wheel
uv pip install --python "$SEED_VC_DIR/.venv/bin/python" -r "$SEED_VC_DIR/requirements-mac.txt"
uv pip install --python "$SEED_VC_DIR/.venv/bin/python" torchcodec

"$SEED_VC_DIR/.venv/bin/python" - <<'PY'
import torch
print("torch", torch.__version__)
print("mps_available", torch.backends.mps.is_available())
PY

echo "Seed-VC ready at $SEED_VC_DIR"
