# Subtitles And ASR

Use `qwen-srt` for audio/video to precise SRT subtitles. It combines Qwen3-ASR for transcript text with Qwen3-ForcedAligner for word/character timing, then groups aligned units into subtitle cues.

## Current Local State

- CLI: `/Users/nikolastar/.local/bin/qwen-srt`
- ASR model: `/Users/nikolastar/Library/Application Support/VoiceType/LocalAI/models/mlx-community__Qwen3-ASR-1.7B-4bit`
- Forced aligner model: `/Users/nikolastar/Library/Application Support/VoiceType/LocalAI/models/mlx-community__Qwen3-ForcedAligner-0.6B-4bit`
- Forced aligner weight: `model.safetensors` is present and MLX-loadable.
- Extra tokenizers: `nagisa` and `soynlp` are installed in the `qwen-srt` tool environment.

## Commands

Basic usage:

```bash
qwen-srt input.mp4 -o input.srt --language auto
qwen-srt input.wav --language zh --verbose
qwen-srt input.mp3 --language ja -o subtitles.srt
```

Long audio with pause-aware splitting:

```bash
qwen-srt long.mp4 --chunk-seconds 280 --split-search-seconds 25
```

Debug output:

```bash
qwen-srt input.wav --language auto --json-output work/input-alignment.json --verbose
```

## Language Notes

- Use `--language auto` for ASR auto-detection when unsure.
- Pass explicit languages for best forced alignment reliability: `zh`, `en`, `ja`, `ko`, `fr`, `de`, `it`, `pt`, `ru`, `es`, `yue`.
- If auto-detected ASR language is not supported by Qwen3-ForcedAligner, rerun with an explicit supported language or explain the limitation.

## Quality Checks

After generation:

```bash
ffprobe -v error -show_entries format=duration -of default=nk=1:nw=1 input.mp4
sed -n '1,40p' input.srt
```

Inspect suspicious timing with `--json-output`. If chunks split badly, increase `--split-search-seconds` or lower `--chunk-seconds`.

## Model Download Recovery

If the forced aligner model is missing, try:

```bash
qwen-srt download-models --skip-asr
```

If Hugging Face/Xet stalls, download the main weight with `aria2c`:

```bash
aria2c --continue=true --max-connection-per-server=16 --split=16 \
  --min-split-size=1M --file-allocation=none \
  -d "$HOME/Library/Application Support/VoiceType/LocalAI/models/mlx-community__Qwen3-ForcedAligner-0.6B-4bit" \
  -o model.safetensors \
  "https://huggingface.co/mlx-community/Qwen3-ForcedAligner-0.6B-4bit/resolve/main/model.safetensors"
```

Run the same command again if signed HF range URLs expire near the end; aria2 resumes from `model.safetensors.aria2`.

Validate:

```bash
python - <<'PY'
from pathlib import Path
from safetensors import safe_open
p = Path.home() / "Library/Application Support/VoiceType/LocalAI/models/mlx-community__Qwen3-ForcedAligner-0.6B-4bit/model.safetensors"
print(p.exists(), p.stat().st_size)
with safe_open(str(p), framework="mlx") as f:
    print(len(f.keys()), f.keys()[0])
PY
```
