#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "usage: scripts/audio-report.sh AUDIO.wav [noise=-35dB] [silence_duration=0.15]" >&2
  exit 2
fi

AUDIO="$1"
NOISE="${2:--35dB}"
DURATION="${3:-0.15}"

if [[ ! -f "$AUDIO" ]]; then
  echo "audio not found: $AUDIO" >&2
  exit 1
fi

echo "== ffprobe =="
ffprobe -hide_banner \
  -show_entries format=duration,size,bit_rate \
  -show_entries stream=codec_name,sample_rate,channels,bits_per_sample \
  -of default=nw=1 "$AUDIO"

echo
echo "== silence: noise=$NOISE duration=$DURATION =="
ffmpeg -hide_banner -nostats -i "$AUDIO" \
  -af "silencedetect=noise=$NOISE:d=$DURATION" \
  -f null - 2>&1 | grep -E 'silence_(start|end)' || true

echo
echo "== astats =="
ffmpeg -hide_banner -nostats -i "$AUDIO" \
  -af astats=metadata=1:reset=0 \
  -f null - 2>&1 | grep -E 'DC offset|Peak level|RMS level|Number of samples' || true
