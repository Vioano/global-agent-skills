# Audio Quality And Clipping

Use these checks before blaming a model. Bad source cuts, clipped files, wrong sample rates, or noisy references often cause poor TTS cloning and voice conversion.

## Inspect

```bash
ffprobe -hide_banner path/to/audio.wav
ffmpeg -hide_banner -nostats -i path/to/audio.wav -af volumedetect -f null -
ffmpeg -hide_banner -nostats -i path/to/audio.wav -af astats=metadata=1:reset=1 -f null -
```

## Find Silence

```bash
ffmpeg -hide_banner -nostats -i path/to/audio.wav \
  -af silencedetect=noise=-35dB:d=0.2 \
  -f null - 2>&1 | grep silence
```

Adjust `noise` upward for noisy recordings and downward for clean studio recordings.

## Cut Safely

Prefer cuts that include a small silence pad at both ends:

```bash
ffmpeg -y -ss 3.00 -to 20.30 -i input.wav \
  -map_metadata -1 -ac 1 -ar 44100 -c:a pcm_s16le \
  references/clean_ref.wav
```

For subtitle work, `qwen-srt` extracts 16 kHz mono internally; do not pre-convert unless debugging.

## Rules

1. Never hard-cut in the middle of a syllable, breath, laugh, or trailing vowel.
2. Prefer complete phrases with silence at both ends.
3. For reference voices, use clean speech with minimal music/reverb/noise.
4. For source voice conversion, include enough context before and after the target phrase.
5. Confirm generated files are non-empty and playable before sharing them.
