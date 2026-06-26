#!/usr/bin/env bash
set -euo pipefail

AI_VOICE_HOME="${AI_VOICE_HOME:-/Users/nikolastar/Projects/AI-voice}"
SEED_VC_DIR="${SEED_VC_DIR:-$AI_VOICE_HOME/seed-vc}"
SOURCE=""
TARGET=""
OUTPUT_DIR="$AI_VOICE_HOME/outputs/seed-vc"
STEPS=25
CFG=0.7
LENGTH=1.0
F0=false
AUTO_F0=false
SEMITONE=0
FP16=false

usage() {
  cat <<'USAGE'
Usage: scripts/run-seed-vc.sh --source SOURCE.wav --target REFERENCE.wav [options]

Options:
  --output-dir DIR       Output directory. Default: $AI_VOICE_HOME/outputs/seed-vc
  --steps N              Diffusion steps. Use 25-30 for speech quality. Default: 25
  --cfg FLOAT            Inference CFG rate. Default: 0.7
  --length FLOAT         Length adjust. Default: 1.0
  --f0 true|false        Use F0-conditioned model, normally for singing. Default: false
  --auto-f0 true|false   Auto F0 adjust. Default: false
  --semi-tone-shift N    Pitch shift for F0 mode. Default: 0
  --fp16 true|false      Use autocast fp16. Default: false for Apple Silicon quality.
USAGE
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --source) SOURCE="$2"; shift ;;
    --target) TARGET="$2"; shift ;;
    --output-dir) OUTPUT_DIR="$2"; shift ;;
    --steps) STEPS="$2"; shift ;;
    --cfg) CFG="$2"; shift ;;
    --length) LENGTH="$2"; shift ;;
    --f0) F0="$2"; shift ;;
    --auto-f0) AUTO_F0="$2"; shift ;;
    --semi-tone-shift) SEMITONE="$2"; shift ;;
    --fp16) FP16="$2"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

if [[ -z "$SOURCE" || -z "$TARGET" ]]; then
  usage >&2
  exit 2
fi
if [[ ! -f "$SOURCE" ]]; then
  echo "source not found: $SOURCE" >&2
  exit 1
fi
if [[ ! -f "$TARGET" ]]; then
  echo "target not found: $TARGET" >&2
  exit 1
fi
if [[ ! -d "$SEED_VC_DIR" ]]; then
  echo "Seed-VC not found: $SEED_VC_DIR. Run scripts/bootstrap-seed-vc-mac.sh first." >&2
  exit 1
fi
if [[ ! -x "$SEED_VC_DIR/.venv/bin/python" ]]; then
  echo "Seed-VC venv not found: $SEED_VC_DIR/.venv. Run scripts/bootstrap-seed-vc-mac.sh first." >&2
  exit 1
fi

if [[ -f "$HOME/.config/account-tokens/github-hf.env" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$HOME/.config/account-tokens/github-hf.env"
  set +a
fi
if [[ -z "${HF_TOKEN:-}" && -n "${HF_TOKEN_NIKOLA:-}" ]]; then
  export HF_TOKEN="$HF_TOKEN_NIKOLA"
fi
if [[ -z "${HUGGINGFACE_HUB_TOKEN:-}" && -n "${HF_TOKEN:-}" ]]; then
  export HUGGINGFACE_HUB_TOKEN="$HF_TOKEN"
fi

mkdir -p "$OUTPUT_DIR"

echo "Seed-VC source: $SOURCE"
echo "Seed-VC target: $TARGET"
echo "Seed-VC output: $OUTPUT_DIR"
echo "steps=$STEPS cfg=$CFG length=$LENGTH f0=$F0 fp16=$FP16"

(
  cd "$SEED_VC_DIR"
  PYTORCH_ENABLE_MPS_FALLBACK="${PYTORCH_ENABLE_MPS_FALLBACK:-1}" \
  "$SEED_VC_DIR/.venv/bin/python" inference.py \
    --source "$SOURCE" \
    --target "$TARGET" \
    --output "$OUTPUT_DIR" \
    --diffusion-steps "$STEPS" \
    --length-adjust "$LENGTH" \
    --inference-cfg-rate "$CFG" \
    --f0-condition "$F0" \
    --auto-f0-adjust "$AUTO_F0" \
    --semi-tone-shift "$SEMITONE" \
    --fp16 "$FP16"
)
