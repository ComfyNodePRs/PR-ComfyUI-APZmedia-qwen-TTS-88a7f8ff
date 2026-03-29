# APZmedia Qwen TTS (ComfyUI)

ComfyUI custom nodes for **Qwen3-TTS** with an English-first UI: voice design, reusable voice library (WAV + JSON), voice cloning (Base model), segmented scripts with `[voice: ...] [/voice]` markup, and a flexible disk saver.

## Requirements

- ComfyUI with **Python 3.10+** (3.12 recommended)
- **PyTorch 2.4+** (installed with ComfyUI; do not pip-install a second torch into the same venv)
- GPU recommended; CPU works with slower inference and fp32
- Models download automatically from Hugging Face on first use (or place weights locally and point the loader at the folder)

## Install

From the ComfyUI `custom_nodes` directory, clone this repo so the repository root (which contains `__init__.py` and the `comfyui_apzmedia_qwen_tts` package) sits directly under `custom_nodes`:

```bash
cd /path/to/ComfyUI/custom_nodes
git clone https://github.com/APZmedia/comfyui-apzmedia-qwen-tts
cd comfyui-apzmedia-qwen-tts
pip install -r requirements.txt
```

Or use ComfyUI Manager to install `comfyui-apzmedia-qwen-tts` once published.

## Nodes

| Node | Role |
|------|------|
| **APZmedia: Model Loader** | Load `Qwen3-TTS-12Hz-*` (VoiceDesign, CustomVoice, Base). |
| **APZmedia: Voice Design (Prompt)** | VoiceDesign + Base: synthesize a short reference, then `create_voice_clone_prompt` → reusable **voice_prompt** + reference **audio**. |
| **APZmedia: Voice Design Generate** | Single-line/single-segment speech with the **VoiceDesign** model (`instruct` = natural-language voice direction). |
| **APZmedia: Voice Clone Generate** | **Base** model: generation from **voice_prompt** and/or reference **audio** + **ref_text**. |
| **APZmedia: Voice Library Save** | Save **audio** + metadata (`ref_text`, etc.) under a configurable library folder. |
| **APZmedia: Voice Library Loader** | Load a saved voice: **reference_audio** + **voice_prompt** (needs **Base** model). |
| **APZmedia: Segmented Generate** | **VoiceDesign** model: parse `[voice: description] text [/voice]`, concatenate segments. |
| **APZmedia: Audio Saver** | Write ComfyUI **AUDIO** to WAV with `{date}`, `{datetime}`, `{speaker}`, `{text_preview}`, `{seed}` in the filename template. |

## Model IDs

The loader lists Hugging Face IDs such as:

- `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`
- `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`
- `Qwen/Qwen3-TTS-12Hz-1.7B-Base`
- `Qwen/Qwen3-TTS-12Hz-0.6B-*` variants

Use **VoiceDesign** for design / segmented nodes, **Base** for cloning and for building/saving clone prompts.

## Audio format

Nodes output ComfyUI **AUDIO**: `waveform` is a `torch.Tensor` shaped `[1, 1, samples]`, float32, clipped to `[-1, 1]`, with `sample_rate` (synthesis is typically **24 kHz** unless you resample in **Audio Saver**).

## Voice library layout

Each voice is a subfolder of your library path:

- `reference.wav`
- `metadata.json` (`name`, `description`, `created`, `sample_rate`, `ref_text`)

Empty **library_path** on save/load defaults to `ComfyUI/output/apzmedia_voice_library/`.

## Optional: FlashAttention 2

For lower VRAM use on CUDA with bf16/fp16, install FlashAttention per the [Qwen3-TTS README](https://github.com/QwenLM/Qwen3-TTS); the nodes will use it when available.

## License

MIT — see [LICENSE](LICENSE).
