"""
Generate a reference audio clip from a natural-language voice description.
Uses only the VoiceDesign model — no Base model required here.
Save the output with Voice Library Save, then load it with Voice Library Loader
(which handles clone-prompt creation via the Base model).
"""

from __future__ import annotations

from ..lib import audio_utils
from ..qwen_helpers import is_voice_design_model
from ..types import AUDIO, QWEN_TTS_MODEL, QwenTTSModelHandle


class APZmedia_VoiceDesign:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": (QWEN_TTS_MODEL,),
                "voice_description": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "Warm female voice, calm and articulate.",
                        "tooltip": "Natural-language description of the voice character and delivery style.",
                    },
                ),
                "reference_text": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "Hello, this is a short reference line for voice cloning.",
                        "tooltip": "Text spoken in the reference clip. Keep it under 20 words for best cloning results.",
                    },
                ),
                "language": (
                    [
                        "English",
                        "Chinese",
                        "Japanese",
                        "Korean",
                        "German",
                        "French",
                        "Russian",
                        "Portuguese",
                        "Spanish",
                        "Italian",
                        "Auto",
                    ],
                    {"default": "English"},
                ),
                "seed": ("INT", {"default": 0, "min": 0, "max": 2**31 - 1}),
            }
        }

    RETURN_TYPES = (AUDIO, "STRING")
    RETURN_NAMES = ("reference_audio", "reference_text")
    FUNCTION = "design_voice"
    CATEGORY = "APZmedia/TTS"
    OUTPUT_NODE = False

    def design_voice(
        self,
        model: QwenTTSModelHandle,
        voice_description: str,
        reference_text: str,
        language: str,
        seed: int,
    ):
        if not is_voice_design_model(model.model_id):
            raise ValueError(
                "Model must be a VoiceDesign model (Qwen3-TTS-12Hz-*-VoiceDesign)."
            )

        import random

        import numpy as np
        import torch

        random.seed(seed)
        np.random.seed(seed % (2**32))
        torch.manual_seed(seed)

        lang = None if language == "Auto" else language
        ref_text = reference_text.strip() or "Reference."
        wavs, sr = model.model.generate_voice_design(
            text=ref_text,
            language=lang or "English",
            instruct=voice_description.strip() or "Natural, clear voice.",
        )
        ref_audio = audio_utils.qwen_output_to_comfy_audio(wavs, sr, 0)
        return (ref_audio, ref_text)
