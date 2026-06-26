---
name: ai-voice-toolkit
description: Use when the user wants local audio or video speech workflows on this Mac, including ASR/transcription, precise SRT/VTT subtitle generation, forced alignment, Qwen3-ASR/Qwen3-ForcedAligner, local TTS, voice cloning TTS, reference-voice synthesis, voice conversion, vocal/accompaniment separation, recording cleanup, silence-aware clipping, or audio quality checks. Route requests to the right local command or specialized skill without re-discovering the AI-voice workspace.
---

# AI Voice Toolkit

## Purpose

Use this as the top-level router for local speech work in `/Users/nikolastar/Projects/AI-voice`. Pick the narrow workflow first, then read only the relevant reference.

## Decision Tree

- Audio/video to subtitles, SRT/VTT, transcript with timestamps, ASR, alignment, Qwen3-ASR, or ForcedAligner: read `references/subtitles.md`.
- Text to speech, local TTS, Fish Audio, Fish S2, IndexTTS2, VoxCPM, cloned-voice TTS, reference-voice synthesis from text, or the Fish API: read `references/tts.md`, then use the existing `tts` skill when detailed setup or debugging is needed.
- Existing recording to a different voice/timbre while preserving timing and delivery: read `references/voice-conversion.md`, then use the existing `voice-conversion` skill for detailed Seed-VC/Applio workflow.
- Vocal/accompaniment separation, source separation, choir/piano split, karaoke/instrumental extraction, UVR5, Demucs, stems, or cleaning music from a voice recording: read `references/source-separation.md`.
- Cutting clips, avoiding bad syllable cuts, checking loudness/format/silence, or preparing reference audio: read `references/audio-quality.md`.

## Local Defaults

- Workspace: `/Users/nikolastar/Projects/AI-voice`
- Installed subtitle CLI: `qwen-srt`
- Installed Fish TTS CLI: `fish-tts`
- Local IndexTTS2 MLX repo: `/Users/nikolastar/Projects/AI-voice/mlx-indextts`
- System audio tool: `ffmpeg`
- Default source-separation CLI: `uvx --python 3.12 --from demucs --with torchcodec demucs`
- Preferred Python installer for local CLIs: `uv tool install --python 3.13 --editable ...`

## General Rules

1. Prefer existing local commands over writing new inference glue.
2. Verify outputs with `ffprobe` or a smoke run before declaring a workflow ready.
3. Use `aria2c` for large Hugging Face model files when ordinary `hf download` or `snapshot_download` is slow or stalls.
4. Keep private voice samples and model weights out of repositories.
5. Never print token values when sourcing Hugging Face credentials.
6. Do not route recording-to-recording voice conversion through TTS unless the user explicitly asks for text re-synthesis.

## Common Outputs

- Subtitles: write `.srt` next to the input unless the user gives `-o`.
- Generated TTS: use `outputs/`, `outputs/indextts2/`, or `outputs/voxcpm/`.
- Voice conversion: use `outputs/seed-vc/`.
- Source separation: use `outputs/separation/` for durable stems and `work/separation/` for temporary extracted WAVs.
- Prepared clips: use `work/` for temporary source clips and `references/` for clean target references.
