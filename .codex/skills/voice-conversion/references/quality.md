# Quality Checklist

## Causes of Electric or Noisy Output

- Source hard-cut at an utterance boundary or mid-syllable.
- Reference hard-cut before phrase-end silence.
- Reference contains background noise, room reflections, music, or overlapping speakers.
- Diffusion steps too low. `4-10` is a smoke-test range, not a final-quality range.
- MPS half precision artifacts. Retry Seed-VC with `--fp16 false`.
- Applio/RVC model undertrained or trained from scratch with too little data.

## Source Clip Rules

- Preserve complete phrases, not arbitrary fixed seconds.
- Start in a phrase-boundary silence and end in a phrase-boundary silence.
- Keep enough leading/trailing silence to avoid sudden attack/cutoff, usually 0.15-0.4 seconds.
- For tests, 8-20 seconds is enough. For final conversion, process logical chunks if the recording is long.

## Reference Clip Rules

- Use 10-20 seconds of clean target speech. Avoid music, effects, laughs, breath-only segments, and clipping.
- Seed-VC truncates target reference to the first 25 seconds.
- If a 20-second fixed cut ends just before detected silence, recut slightly longer so it ends inside the silence.
- Mono WAV at 44.1kHz or 22.05kHz is fine; the scripts normalize to mono 44.1kHz for prepared clips.

## Diagnostics

Run:

```bash
scripts/audio-report.sh path/to/audio.wav
```

Look for:

- Duration and sample rate.
- Leading and trailing silence.
- Peak level. Peaks near 0 dB can clip; very low RMS can hurt conditioning.
- Silence intervals around chosen cut points.

## Parameter Guidance

Seed-VC speech:

- Fast smoke: `--steps 8 --fp16 false`
- Normal quality: `--steps 25 --fp16 false`
- Careful quality check: `--steps 30 --fp16 false`

Pitch and F0:

- When source and target voices are in very different pitch ranges, do not assume timbre conversion alone is enough.
- For male-to-female or female-to-male speech replacement, test `--f0-condition true --auto-f0 true` and compare against the non-F0 version.
- Use `--semi-tone-shift` for a controlled pitch move when automatic F0 adjustment is not enough. Keep changes modest and judge by naturalness, not just target similarity.
- Bad F0 settings can make speech sound cartoonish, unstable, or off-key; always keep the non-F0 output as a comparison.

Seed-VC singing:

- Use `--f0-condition true`.
- Use `--steps 30-50`.
- Do not enable automatic F0 adjustment if it changes musical key incorrectly.

CFG:

- Keep `--cfg 0.7` unless testing. Too much guidance can make timbre stronger but artifacts worse.
