"""Multi-segment script with [voice: ...] [/voice] markup (VoiceDesign model)."""

from __future__ import annotations

import numpy as np

from ..lib import audio_utils
from ..lib.markup_parser import MarkupParseError, parse_script
from ..qwen_helpers import is_voice_design_model
from ..types import AUDIO, QWEN_TTS_MODEL, QwenTTSModelHandle


class APZmedia_SegmentedGenerate:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": (QWEN_TTS_MODEL,),
                "script": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "[voice: cheerful and bright] Hello there! [/voice] [voice: quiet and tense] Something is wrong.",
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
                "default_instruct": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "Neutral, clear narration.",
                    },
                ),
                "seed": ("INT", {"default": 0, "min": 0, "max": 2**31 - 1}),
            }
        }

    RETURN_TYPES = (AUDIO, "INT")
    RETURN_NAMES = ("audio", "segment_count")
    FUNCTION = "generate"
    CATEGORY = "APZmedia/TTS"
    OUTPUT_NODE = False

    def generate(
        self,
        model: QwenTTSModelHandle,
        script: str,
        language: str,
        default_instruct: str,
        seed: int,
    ):
        if not is_voice_design_model(model.model_id):
            raise ValueError("Model must be VoiceDesign (Qwen3-TTS-12Hz-*-VoiceDesign).")

        import random

        import torch

        random.seed(seed)
        np.random.seed(seed % (2**32))
        torch.manual_seed(seed)

        try:
            segments = parse_script(script, default_voice=default_instruct.strip())
        except MarkupParseError as e:
            raise RuntimeError(f"[APZmedia TTS] {e}") from e

        lang = None if language == "Auto" else language
        m = model.model
        chunks: list[np.ndarray] = []
        sr_out = 24000

        for seg in segments:
            if not seg.text.strip():
                continue
            voice_desc = (seg.voice_description or default_instruct or "").strip() or "Natural delivery."
            wavs, sr = m.generate_voice_design(
                text=seg.text,
                language=lang or "English",
                instruct=voice_desc,
            )
            w = wavs[0]
            if hasattr(w, "detach"):
                w = w.detach().cpu().float().numpy()
            w = np.asarray(w, dtype=np.float32).reshape(-1)
            chunks.append(w)
            sr_out = int(sr)

        if not chunks:
            silent = np.zeros(1000, dtype=np.float32)
            return (audio_utils.numpy_waveform_to_comfy_audio(silent, sr_out), 0)

        merged = np.concatenate(chunks)
        audio = audio_utils.numpy_waveform_to_comfy_audio(merged, sr_out)
        return (audio, len(chunks))
