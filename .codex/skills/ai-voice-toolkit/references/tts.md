# TTS And Voice-Cloned Speech

Use this reference for text-to-speech. For detailed setup and troubleshooting, read `/Users/nikolastar/.codex/skills/fish-tts/SKILL.md` and follow the `tts` skill.

## Scope

Use TTS when the user provides text and wants speech audio. This includes plain local speech synthesis, configured voice profiles, Fish Audio S2 Pro MLX, IndexTTS2 MLX, VoxCPM2, and cloned/reference-voice TTS.

Do not use TTS for source-recording voice conversion unless the user explicitly wants the recording re-synthesized from text.

## Commands

Health:

```bash
fish-tts health
```

Fish plain TTS:

```bash
fish-tts tts --text "你好，这是本地 Fish TTS。" -o outputs/fish.wav
```

Fish cloned-voice TTS with a configured voice:

```bash
fish-tts tts --voice kita --text "今天我们把音色克隆跑通了。" -o outputs/kita.wav
```

IndexTTS2 MLX reference-voice TTS with precomputed speaker:

```bash
cd /Users/nikolastar/Projects/AI-voice/mlx-indextts
uv run mlx-indextts generate \
  --model models/mlx-indexTTS-2.0-fp32 \
  --ref-audio outputs/indextts2/takagi_speaker.npz \
  --text "今天我们测试 IndexTTS2 的长程音色稳定性。" \
  --output outputs/indextts2/takagi.wav \
  --seed 3407
```

IndexTTS2 MLX can also separate speaker identity and emotion reference:

```bash
uv run mlx-indextts generate \
  --model models/mlx-indexTTS-2.0-8bit \
  --ref-audio outputs/indextts2/rie_speaker.npz \
  --emo-audio references/takagi_emotion.wav \
  --emo-alpha 0.9 \
  --text "今天我们测试音色和情绪参考音频的分离。" \
  --output outputs/indextts2/rie_takagi_emotion.wav \
  --seed 3407
```

Start the local API:

```bash
fish-tts start-api --host 127.0.0.1 --port 8765
```

## Reference Audio Rules

- Prefer 10-20 seconds of clean speech.
- Cut at phrase-boundary silence.
- Avoid mid-syllable, breath, laugh, or trailing-vowel cuts.
- Supply reference transcripts when Fish cloning quality needs improvement.

## IndexTTS2 MLX

Use IndexTTS2 MLX for higher-quality Apple Silicon reference-voice TTS and long-form narration tests. Prefer a converted `fp32` model and a precomputed speaker `.npz` before trying quantized models. Use `8-bit` only as a measured speed/quality comparison after the fp32 baseline is accepted.

Local defaults:

- Repo: `/Users/nikolastar/Projects/AI-voice/mlx-indextts`
- Source checkpoint: `/Users/nikolastar/Projects/AI-voice/index-tts/checkpoints`
- MLX fp32 model: `/Users/nikolastar/Projects/AI-voice/mlx-indextts/models/mlx-indexTTS-2.0-fp32`
- Verified cache files: `/Users/nikolastar/Projects/AI-voice/index-tts/checkpoints/hf_cache/`

When precomputing speakers from `.wav`, prefer local cache overrides so W2V-BERT and CAMPPlus are not re-downloaded:

```bash
INDEXTTS_W2V_BERT_DIR=/Users/nikolastar/Projects/AI-voice/index-tts/checkpoints/hf_cache/w2v-bert-2.0 \
INDEXTTS_CAMPPLUS_PATH=/Users/nikolastar/Projects/AI-voice/index-tts/checkpoints/hf_cache/campplus_cn_common.bin \
uv run mlx-indextts speaker \
  --model models/mlx-indexTTS-2.0-fp32 \
  --ref-audio references/takagi_ref.wav \
  --output outputs/indextts2/takagi_speaker.npz
```

For mathematical narration, avoid direct symbol input when the tokenizer reports unknown tokens. If the desired spoken form is "alpha" or "beta", write `alpha` or `beta` in the TTS text instead of `α`, `β`, or APL-like symbols such as `⍺`.

For emotion transfer tests, use `--emo-audio` with a short clean emotion reference and tune `--emo-alpha`; `0.9` is useful when the user wants the emotion reference to be obvious in a comparison sample.

## VoxCPM2

Use VoxCPM2 when the user specifically asks for VoxCPM, multilingual 48 kHz output, or arbitrary reference-voice synthesis. It is heavier on Apple Silicon; the existing `tts` skill has the current MPS-safe command flags.
