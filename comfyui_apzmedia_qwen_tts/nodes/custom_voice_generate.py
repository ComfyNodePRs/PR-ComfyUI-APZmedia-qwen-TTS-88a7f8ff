"""Speech using Qwen3-TTS preset speakers (CustomVoice model)."""

from __future__ import annotations

from ..lib import audio_utils
from ..qwen_helpers import is_custom_voice_model
from ..types import AUDIO, QWEN_TTS_MODEL, QwenTTSModelHandle

# Known preset speakers as of Qwen3-TTS 0.1.x.
# If a speaker name is not listed here, type it directly in the widget.
KNOWN_SPEAKERS = [
    "Ryan",
    "Vivian",
    "Ethan",
    "Luna",
    "Alex",
    "Aria",
    "Dylan",
    "Nova",
    "Other (type below)",
]


class APZmedia_CustomVoiceGenerate:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": (QWEN_TTS_MODEL,),
                "text": (
                    "STRING",
                    {"multiline": True, "default": "Hello, this is a test line."},
                ),
                "speaker_preset": (
                    KNOWN_SPEAKERS,
                    {
                        "default": "Ryan",
                        "tooltip": "Select a preset speaker. Choose 'Other' and fill speaker_name below for unlisted names.",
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
                "instruct": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "",
                        "tooltip": "Optional emotion/style direction, e.g. 'Very happy' or 'Speak in a calm and serious tone'.",
                    },
                ),
                "seed": ("INT", {"default": 0, "min": 0, "max": 2**31 - 1}),
            },
            "optional": {
                "speaker_name": (
                    "STRING",
                    {
                        "default": "",
                        "tooltip": "Override speaker_preset with a custom name (used when preset is 'Other (type below)').",
                    },
                ),
            },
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
        speaker_preset: str,
        language: str,
        instruct: str,
        seed: int,
        speaker_name: str = "",
    ):
        if not is_custom_voice_model(model.model_id):
            raise ValueError(
                "Model must be a CustomVoice model (Qwen3-TTS-12Hz-*-CustomVoice)."
            )

        import random

        import numpy as np
        import torch

        random.seed(seed)
        np.random.seed(seed % (2**32))
        torch.manual_seed(seed)

        # Resolve speaker: explicit override wins, then preset (unless placeholder)
        speaker = (speaker_name or "").strip()
        if not speaker or speaker_preset != "Other (type below)":
            if speaker_preset != "Other (type below)":
                speaker = speaker_preset

        if not speaker:
            raise ValueError(
                "Provide a speaker name: select a preset or choose 'Other' and fill speaker_name."
            )

        lang = None if language == "Auto" else language
        kwargs = {
            "text": text,
            "speaker": speaker,
            "language": lang or "English",
        }
        instruct_val = (instruct or "").strip()
        if instruct_val:
            kwargs["instruct"] = instruct_val

        wavs, sr = model.model.generate_custom_voice(**kwargs)
        audio = audio_utils.qwen_output_to_comfy_audio(wavs, sr, 0)
        return (audio,)
