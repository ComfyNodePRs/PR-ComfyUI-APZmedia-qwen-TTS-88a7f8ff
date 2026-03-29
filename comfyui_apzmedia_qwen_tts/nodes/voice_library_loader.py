"""Load a saved voice: reference AUDIO + VoiceClone prompt (Base model)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from ..lib import audio_utils
from ..lib.library_io import load_metadata, load_reference_wav, list_voice_names
from ..qwen_helpers import is_base_clone_model
from ..types import AUDIO, QWEN_TTS_MODEL, VOICE_PROMPT, QwenTTSModelHandle, VoicePromptHandle


class APZmedia_VoiceLibraryLoader:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model_base": (QWEN_TTS_MODEL,),
                "library_path": (
                    "STRING",
                    {
                        "default": "",
                        "tooltip": "Folder containing voice subfolders (each with reference.wav + metadata.json).",
                    },
                ),
                "voice_name": (
                    "STRING",
                    {
                        "default": "",
                        "tooltip": "Subfolder name of the voice (see library_path).",
                    },
                ),
                "x_vector_only_mode": (
                    "BOOLEAN",
                    {"default": False},
                ),
            }
        }

    RETURN_TYPES = (AUDIO, VOICE_PROMPT)
    RETURN_NAMES = ("reference_audio", "voice_prompt")
    FUNCTION = "load_voice"
    CATEGORY = "APZmedia/TTS"
    OUTPUT_NODE = False

    @classmethod
    def IS_CHANGED(cls, model_base, library_path, voice_name, x_vector_only_mode):
        try:
            root = Path((library_path or "").strip()).expanduser()
            if not root.is_dir():
                return hashlib.md5(b"invalid").hexdigest()
            names = list_voice_names(root)
            payload = json.dumps(
                [str(root.resolve()), sorted(names), voice_name, x_vector_only_mode],
                sort_keys=True,
            )
            return hashlib.md5(payload.encode()).hexdigest()
        except Exception:
            return float("nan")

    def load_voice(
        self,
        model_base: QwenTTSModelHandle,
        library_path: str,
        voice_name: str,
        x_vector_only_mode: bool,
    ):
        if not is_base_clone_model(model_base.model_id):
            raise ValueError("model_base must be Qwen3-TTS-12Hz-*-Base.")

        import folder_paths

        root_str = (library_path or "").strip()
        if not root_str:
            root = Path(folder_paths.get_output_directory()) / "apzmedia_voice_library"
        else:
            root = Path(root_str).expanduser()
        if not voice_name.strip():
            raise ValueError("voice_name is required.")
        vdir = root / voice_name.strip()
        if not vdir.is_dir():
            available = list_voice_names(root)
            raise FileNotFoundError(
                f"Voice folder not found: {vdir}. Available: {available}"
            )

        meta = load_metadata(vdir)
        wav_np, sr = load_reference_wav(vdir)
        ref_audio = audio_utils.numpy_waveform_to_comfy_audio(wav_np, sr)

        mb = model_base.model
        rt = (meta.ref_text or "").strip()
        if x_vector_only_mode:
            prompt = mb.create_voice_clone_prompt(
                ref_audio=(wav_np, sr),
                ref_text=None,
                x_vector_only_mode=True,
            )
        else:
            if not rt:
                raise ValueError(
                    "metadata.json ref_text is empty; set ref_text when saving or use x_vector_only_mode."
                )
            prompt = mb.create_voice_clone_prompt(
                ref_audio=(wav_np, sr),
                ref_text=rt,
                x_vector_only_mode=False,
            )
        return (ref_audio, VoicePromptHandle(prompt=prompt))
