"""Speech with Base clone model using saved voice prompt and/or reference audio."""

from __future__ import annotations

from typing import Optional

from ..lib import audio_utils
from ..qwen_helpers import is_base_clone_model
from ..types import AUDIO, QWEN_TTS_MODEL, VOICE_PROMPT, QwenTTSModelHandle, VoicePromptHandle


class APZmedia_VoiceCloneGenerate:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": (QWEN_TTS_MODEL,),
                "text": (
                    "STRING",
                    {"multiline": True, "default": "This is the line to synthesize."},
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
            },
            "optional": {
                "voice_prompt": (VOICE_PROMPT,),
                "ref_audio": (AUDIO,),
                "ref_text": ("STRING", {"multiline": True, "default": ""}),
                "instruct": ("STRING", {"multiline": True, "default": ""}),
                "x_vector_only_mode": ("BOOLEAN", {"default": False}),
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
        language: str,
        seed: int,
        voice_prompt: Optional[VoicePromptHandle] = None,
        ref_audio: Optional[dict] = None,
        ref_text: str = "",
        instruct: str = "",
        x_vector_only_mode: bool = False,
    ):
        if not is_base_clone_model(model.model_id):
            raise ValueError("Model must be Base (Qwen3-TTS-12Hz-*-Base) for voice clone.")

        import random

        import numpy as np
        import torch

        random.seed(seed)
        np.random.seed(seed % (2**32))
        torch.manual_seed(seed)

        lang = None if language == "Auto" else language
        m = model.model
        kwargs = {
            "text": text,
            "language": lang or "English",
        }
        if instruct and instruct.strip():
            kwargs["instruct"] = instruct.strip()

        vp = voice_prompt.prompt if voice_prompt is not None else None

        if vp is not None:
            kwargs["voice_clone_prompt"] = vp
            wavs, sr = m.generate_voice_clone(**kwargs)
        elif ref_audio is not None:
            mono, sr_a = audio_utils.comfy_audio_to_numpy_mono(ref_audio)
            rt = (ref_text or "").strip()
            if x_vector_only_mode:
                kwargs["ref_audio"] = (mono, sr_a)
                kwargs["x_vector_only_mode"] = True
                wavs, sr = m.generate_voice_clone(**kwargs)
            else:
                if not rt:
                    raise ValueError(
                        "ref_text is required when using ref_audio without x_vector_only_mode."
                    )
                kwargs["ref_audio"] = (mono, sr_a)
                kwargs["ref_text"] = rt
                wavs, sr = m.generate_voice_clone(**kwargs)
        else:
            raise ValueError("Provide either voice_prompt or ref_audio (with ref_text if needed).")

        audio = audio_utils.qwen_output_to_comfy_audio(wavs, sr, 0)
        return (audio,)
