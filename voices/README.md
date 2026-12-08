# Voices (not stored in git: too large)

English (Piper, female) — put next to the `.json` already here:
- https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/high/en_US-lessac-high.onnx

Tamil (Kuyil 20M, female) — code + model:
- `git clone https://github.com/zhagaramlabs/kuyil vendor/kuyil`
- from https://huggingface.co/zhagaramlabs/kuyil-20m download `config.json`, `model.safetensors`, `NOTICE`,
  `pivo/onnx/conditioning.onnx`, `pivo/onnx/vocoder_step.onnx`, `pivo/LICENSE`, `pivo/NOTICE`, `pivo/REVISION`
  into `vendor/kuyil/kuyil-20m/` keeping the same sub-folders.
- Licence CC BY 4.0: credit Zhagaram Labs and IndicTTS (IIT Madras).

Older Tamil option (not recommended, unclear pronunciation): Piper `ta_IN-rasa_female-medium` from
https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium (its settings file is here).
