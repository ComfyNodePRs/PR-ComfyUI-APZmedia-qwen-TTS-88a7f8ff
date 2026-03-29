"""Single-segment speech with VoiceDesign model (natural-language instruct per generation)."""

from __future__ import annotations

from ..lib import audio_utils
from ..qwen_helpers import is_voice_design_model
from ..types import AUDIO, QWEN_TTS_MODEL, QwenTTSModelHandle


class APZmedia_VoiceDesignGenerate:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": (QWEN_TTS_MODEL,),
                "text": (
                    "STRING",
                    {"multiline": True, "default": "Hello, this is a test line."},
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
                "instruct": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "Speak clearly with a warm, friendly tone.",
                    },
                ),
                "seed": ("INT", {"default": 0, "min": 0, "max": 2**31 - 1}),
            }
        }

    RETURN_TYPES = (AUDIO,)
    RETURN_NAMES = ("audio",)
    FUNCTION = "generate"
    CATEGORY = "APZmedia/TTS"
    OUTPUT_NODE = False

    def generate(
        self,
        model: QwenTTSModelHandle,
        text: str,
        language: str,
        instruct: str,
        seed: int,
    ):
        if not is_voice_design_model(model.model_id):
            raise ValueError(
                "Model must be VoiceDesign (Qwen3-TTS-12Hz-*-VoiceDesign)."
            )
        import random

        import numpy as np
        import torch

        random.seed(seed)
        np.random.seed(seed % (2**32))
        torch.manual_seed(seed)

        lang = None if language == "Auto" else language
        m = model.model
        wavs, sr = m.generate_voice_design(
            text=text,
            language=lang or "English",
            instruct=instruct.strip() or "Natural delivery.",
        )
        audio = audio_utils.qwen_output_to_comfy_audio(wavs, sr, 0)
        return (audio,)
