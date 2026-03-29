"""
Create a reusable voice identity from a natural-language description.

Flow:
  1. VoiceDesign model generates a short reference clip from the description.
  2. Base model's create_voice_clone_prompt() converts that clip into a
     VoiceClonePromptItem (speaker embedding) reusable across many generations.

Outputs wire directly into VoiceLibrarySave (save the identity) and
VoiceCloneGenerate (use it immediately without saving).

Note: requires both models loaded simultaneously. This is a one-time setup
step — once saved to the library, only the Base model is needed for generation.
"""

from __future__ import annotations

from ..lib import audio_utils
from ..qwen_helpers import is_base_clone_model, is_voice_design_model
from ..types import AUDIO, QWEN_TTS_MODEL, VOICE_PROMPT, QwenTTSModelHandle, VoicePromptHandle


class APZmedia_VoiceDesign:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model_design": (
                    QWEN_TTS_MODEL,
                    {"tooltip": "Load a VoiceDesign model (Qwen3-TTS-12Hz-*-VoiceDesign)."},
                ),
                "model_base": (
                    QWEN_TTS_MODEL,
                    {"tooltip": "Load a Base model (Qwen3-TTS-12Hz-*-Base) to build the speaker embedding."},
                ),
                "voice_description": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "Warm female voice, calm and articulate.",
                        "tooltip": (
                            "Natural-language voice character and delivery style. "
                            "Examples: 'Deep authoritative male, slightly amused', "
                            "'Young energetic voice, nervous and rushing'."
                        ),
                    },
                ),
                "reference_text": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "Hello, this is a short reference line for voice cloning.",
                        "tooltip": (
                            "Text spoken in the reference clip used to build the embedding. "
                            "Keep it under 20 words. Transcript must match the audio exactly."
                        ),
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
                "x_vector_only_mode": (
                    "BOOLEAN",
                    {
                        "default": False,
                        "tooltip": (
                            "True: use only the speaker x-vector (ignores ref_text, faster). "
                            "False: full in-context learning — better voice fidelity but ref_text must be accurate."
                        ),
                    },
                ),
                "seed": ("INT", {"default": 0, "min": 0, "max": 2**31 - 1}),
            }
        }

    RETURN_TYPES = (VOICE_PROMPT, AUDIO, "STRING", "STRING")
    RETURN_NAMES = ("voice_prompt", "reference_audio", "reference_text", "voice_description")
    FUNCTION = "design_voice"
    CATEGORY = "APZmedia/TTS"
    OUTPUT_NODE = False

    def design_voice(
        self,
        model_design: QwenTTSModelHandle,
        model_base: QwenTTSModelHandle,
        voice_description: str,
        reference_text: str,
        language: str,
        x_vector_only_mode: bool,
        seed: int,
    ):
        if not is_voice_design_model(model_design.model_id):
            raise ValueError(
                "model_design must be a VoiceDesign model (Qwen3-TTS-12Hz-*-VoiceDesign)."
            )
        if not is_base_clone_model(model_base.model_id):
            raise ValueError(
                "model_base must be a Base model (Qwen3-TTS-12Hz-*-Base)."
            )

        import random

        import numpy as np
        import torch

        random.seed(seed)
        np.random.seed(seed % (2**32))
        torch.manual_seed(seed)

        lang = None if language == "Auto" else language
        ref_text = reference_text.strip() or "Reference."
        voice_desc = voice_description.strip() or "Natural, clear voice."

        # Step 1: VoiceDesign model → reference audio clip
        wavs, sr = model_design.model.generate_voice_design(
            text=ref_text,
            language=lang or "English",
            instruct=voice_desc,
        )
        ref_audio = audio_utils.qwen_output_to_comfy_audio(wavs, sr, 0)
        mono, sr_i = audio_utils.comfy_audio_to_numpy_mono(ref_audio)

        # Step 2: Base model → speaker embedding (VoiceClonePromptItem)
        prompt = model_base.model.create_voice_clone_prompt(
            ref_audio=(mono, sr_i),
            ref_text=None if x_vector_only_mode else ref_text,
            x_vector_only_mode=x_vector_only_mode,
        )

        return (VoicePromptHandle(prompt=prompt), ref_audio, ref_text, voice_desc)
