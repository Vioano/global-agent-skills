---
name: voice-conversion
description: "Use when the user wants high-quality local voice conversion / voice replacement: source recording plus target/reference voice audio to produce a new WAV that preserves the source speech content, timing, and delivery while changing timbre. Covers Seed-VC on Apple Silicon, reference/source clipping at phrase-boundary silence, audio quality checks, Applio/RVC caveats, and avoiding noisy/electric artifacts from bad cuts, low diffusion steps, or undertrained models."
---

# Voice Conversion

## Scope

Use this for recording-to-recording timbre replacement:

`source recording + target reference audio -> converted source in target timbre`

Do not use TTS tools such as Fish or VoxCPM for this task unless the user explicitly wants text re-synthesis. TTS does not preserve the original recording's exact rhythm and performance.

## Default Engine

Prefer Seed-VC for zero-shot conversion on this machine. Use Applio/RVC only when there is a trained target model with enough clean data and epochs; a 1-epoch smoke model is expected to sound like noise.

Default high-quality Seed-VC speech settings:

- `--diffusion-steps 25`
- `--length-adjust 1.0`
- `--inference-cfg-rate 0.7`
- `--f0-condition False`
- `--fp16 False` on Apple Silicon if there are metallic/electric artifacts

Use `4-10` steps only for smoke tests. For final listening, use `25-30` steps for speech and `30-50` for singing.

## Non-Negotiable Quality Rules

1. Never hard-cut source or reference audio in the middle of a syllable, breath, laugh, or trailing vowel.
2. Cut both source and reference so the start and end land inside phrase-boundary silence.
3. Prefer 10-20 seconds of clean target reference speech. Seed-VC uses only the first 25 seconds of target reference.
4. For source tests, use a complete phrase range with silence at both ends. Bad source cuts can create sudden cutoff noise.
5. Check `ffprobe`, `silencedetect`, and `astats` before judging model quality.
6. If output sounds electric, first suspect bad source/reference cuts or too few diffusion steps, then try `--fp16 False`, then try a cleaner reference.
7. If source and target have very different fundamental frequency ranges, such as male-to-female or female-to-male conversion, explicitly evaluate pitch/F0 handling. Try Seed-VC `--f0-condition True` with `--auto-f0-adjust True` for speech tests, and use `--semi-tone-shift` only when the result needs a controlled pitch move. Re-check intelligibility and naturalness after changing F0.

## Workflow

1. Inspect source and reference:

```bash
scripts/audio-report.sh path/to/audio.wav
```

2. Prepare clean phrase-boundary clips:

```bash
scripts/cut-on-silence.py voice-samples/Kita.wav references/kita_clean.wav \
  --min-duration 10 --max-duration 20 --target-duration 17
```

For a manually chosen range:

```bash
scripts/cut-on-silence.py voice-samples/Bocchi.wav work/source_bocchi_clean.wav \
  --start 15.60 --end 29.70
```

3. Run Seed-VC with quality defaults:

```bash
scripts/run-seed-vc.sh \
  --source work/source_bocchi_clean.wav \
  --target references/kita_clean.wav \
  --output-dir outputs/seed-vc \
  --steps 25 \
  --cfg 0.7 \
  --fp16 false
```

4. Check the result:

```bash
scripts/audio-report.sh outputs/seed-vc/OUTPUT.wav
```

## Local Paths

Default workspace:

`/Users/nikolastar/Projects/AI-voice`

Known local Seed-VC checkout:

`/Users/nikolastar/Projects/AI-voice/seed-vc`

Common directories:

- `voice-samples/`: original dry recordings
- `references/`: clean target voice references
- `work/`: prepared source clips
- `outputs/seed-vc/`: conversion outputs

Override with `AI_VOICE_HOME=/path/to/workspace`.

## New Mac Setup

If Seed-VC is missing, run:

```bash
scripts/bootstrap-seed-vc-mac.sh
```

This clones Seed-VC into `$AI_VOICE_HOME/seed-vc`, creates a project-local `.venv` with `uv`, installs `requirements-mac.txt`, and verifies PyTorch/MPS.

For Hugging Face downloads, prefer `HF_TOKEN` or `HUGGINGFACE_HUB_TOKEN`. If using the user's token file, source it and map the account-specific variable:

```bash
source ~/.config/account-tokens/github-hf.env
export HF_TOKEN="$HF_TOKEN_NIKOLA"
export HUGGINGFACE_HUB_TOKEN="$HF_TOKEN_NIKOLA"
```

Never print token values.

## References

Read `references/quality.md` when debugging noisy/electric output or deciding whether to recut audio.

Read `references/engines.md` when deciding between Seed-VC, Applio/RVC, and TTS.
