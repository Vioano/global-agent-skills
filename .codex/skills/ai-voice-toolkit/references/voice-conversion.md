# Voice Conversion

Use this reference when the user wants to transform an existing recording into another voice while preserving the source timing, delivery, and content. For detailed setup and troubleshooting, read `/Users/nikolastar/.codex/skills/voice-conversion/SKILL.md` and follow the `voice-conversion` skill.

## Scope

Use voice conversion for:

```text
source recording + target/reference voice audio -> converted source in target timbre
```

Prefer Seed-VC for zero-shot conversion on this Mac. Use Applio/RVC only when a real trained target model exists.

## Default Seed-VC Quality Settings

- `--diffusion-steps 25` for speech finals
- `--length-adjust 1.0`
- `--inference-cfg-rate 0.7`
- `--fp16 false` on Apple Silicon when artifacts appear

Smoke tests may use fewer steps; do not judge quality from 4-10 step outputs.

## Workflow

1. Inspect source and reference audio.
2. Cut both to phrase-boundary silence.
3. Run Seed-VC through the existing wrapper scripts in `/Users/nikolastar/Projects/AI-voice`.
4. Check output format, duration, clipping, silence, and artifacts.

Typical commands are in the `voice-conversion` skill:

```bash
scripts/audio-report.sh path/to/audio.wav
scripts/cut-on-silence.py voice-samples/Kita.wav references/kita_clean.wav --min-duration 10 --max-duration 20 --target-duration 17
scripts/run-seed-vc.sh --source work/source.wav --target references/kita_clean.wav --output-dir outputs/seed-vc --steps 25 --cfg 0.7 --fp16 false
```
