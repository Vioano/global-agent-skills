# Engine Choice

## Seed-VC

Use Seed-VC for zero-shot voice conversion:

`source audio + target reference audio -> converted source`

It is the default for high-quality local voice replacement in this workspace.

Pros:

- No target speaker training required.
- Preserves source timing better than TTS.
- Works with 1-30 seconds of target reference.

Cons:

- Sensitive to bad source/reference cuts.
- First run downloads several Hugging Face models.
- MPS can be slower and may prefer `--fp16 false`.

## Applio / RVC

Use only when a target speaker model has been trained well.

Avoid judging Applio from a 1-epoch smoke model. That test only proves the pipeline runs; it is expected to sound noisy. For useful quality, use cleaner target data, pretrained initialization, indexes, and many more epochs.

## TTS / Voice Cloning

Fish and VoxCPM are TTS or reference-voice synthesis tools:

`text + reference voice -> newly synthesized speech`

They are not direct voice conversion. They are useful when text re-synthesis is acceptable, but they do not preserve the exact original delivery.
