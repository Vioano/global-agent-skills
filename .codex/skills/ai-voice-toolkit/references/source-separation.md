# Source Separation

Use this reference when the user wants to split vocals from accompaniment, extract an instrumental/karaoke track, clean music from a recording, or compare Demucs/UVR5-style separation models.

## Scope

Use source separation for:

```text
audio or video containing voice + music -> vocals stem + no_vocals/accompaniment stem
```

This is not voice conversion and not TTS. If the user wants the same performance in a different voice, use `references/voice-conversion.md` after separation only if separation is needed as preprocessing.

## Model Choice

- Default reproducible CLI on this Mac: Demucs `htdemucs_ft` with `--two-stems vocals`.
- Faster fallback: Demucs `htdemucs`.
- UVR5 is suitable when the user explicitly wants UVR5 or has UVR/MDX models installed. For choir/piano, compare against MDX-Net vocal/instrumental models, but expect some bleed because choir harmonics and piano upper partials overlap.
- For choir plus piano, prefer `htdemucs_ft` first. It is slower because it is a bag of 4 models, but it is usually steadier for dense harmonies and piano.

## Default Workflow

Work from `/Users/nikolastar/Projects/AI-voice`, but accept input files from any project. Keep temporary extracted audio under `work/separation/` and final stems under `outputs/separation/`.

1. Inspect the input:

```bash
ffprobe -hide_banner path/to/input.mp4
```

2. Extract a stereo 44.1 kHz WAV. This works for audio-only MP4s too:

```bash
mkdir -p work/separation
ffmpeg -y -i path/to/input.mp4 \
  -vn -ac 2 -ar 44100 -c:a pcm_s16le \
  work/separation/source.wav
```

3. Run Demucs with the TorchCodec dependency included. Use CPU by default for reliability on Apple Silicon:

```bash
mkdir -p outputs/separation
uvx --python 3.12 --from demucs --with torchcodec demucs \
  -n htdemucs_ft --two-stems vocals -d cpu \
  -o outputs/separation \
  work/separation/source.wav
```

The first run downloads Demucs and model weights into local caches. Later runs reuse the cache. Do not judge failure from a first-run dependency download unless the command exits non-zero.

4. Rename or copy final stems to durable, user-readable names:

```bash
mkdir -p outputs/separation/final
cp outputs/separation/htdemucs_ft/source/vocals.wav \
  outputs/separation/final/example_vocals_htdemucs_ft.wav
cp outputs/separation/htdemucs_ft/source/no_vocals.wav \
  outputs/separation/final/example_accompaniment_htdemucs_ft.wav
```

5. Create MP3 listening copies only after preserving WAV masters:

```bash
ffmpeg -y -i outputs/separation/final/example_vocals_htdemucs_ft.wav \
  -codec:a libmp3lame -b:a 192k \
  outputs/separation/final/example_vocals_htdemucs_ft.mp3
ffmpeg -y -i outputs/separation/final/example_accompaniment_htdemucs_ft.wav \
  -codec:a libmp3lame -b:a 192k \
  outputs/separation/final/example_accompaniment_htdemucs_ft.mp3
```

## Quality Checks

Confirm both stems exist, have the same duration, and are not silent:

```bash
ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 \
  outputs/separation/final/example_vocals_htdemucs_ft.wav
ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 \
  outputs/separation/final/example_accompaniment_htdemucs_ft.wav

ffmpeg -hide_banner -i outputs/separation/final/example_vocals_htdemucs_ft.wav \
  -af volumedetect -f null -
ffmpeg -hide_banner -i outputs/separation/final/example_accompaniment_htdemucs_ft.wav \
  -af volumedetect -f null -
```

Listen for:

- Vocal bleed in the accompaniment.
- Piano transients or reverb tails in the vocal stem.
- Phasey/warbly artifacts on sustained choir notes.
- Clipping after conversion.

## Troubleshooting

- If Demucs finishes inference but fails while saving WAV with `TorchCodec is required`, rerun with `--with torchcodec`.
- If `uvx --python 3.12` is unavailable, use an existing Python 3.12 virtual environment in `/Users/nikolastar/Projects/AI-voice` or create one with `uv venv --python 3.12`.
- If separation quality is not enough, run a second pass with UVR5/MDX if available and compare by ear. Keep both outputs clearly labeled by model.
- If the original file is low-bitrate AAC or already compressed, explain that perfect removal is impossible and artifacts are expected.
- For long files, run a short smoke clip first before processing the full source.
