"""Custom ComfyUI wire types and wrappers for Qwen3-TTS."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

# Socket type strings (must match RETURN_TYPES / INPUT_TYPES)
QWEN_TTS_MODEL = "QWEN_TTS_MODEL"
VOICE_PROMPT = "VOICE_PROMPT"
AUDIO = "AUDIO"


@dataclass
class QwenTTSModelHandle:
    """Loaded Qwen3TTSModel plus metadata for validation."""

    model: Any  # Qwen3TTSModel
    model_id: str
    device: Any  # torch.device
    dtype: Any  # torch.dtype


@dataclass
class VoicePromptHandle:
    """Reusable voice clone prompt list from create_voice_clone_prompt."""

    prompt: Any  # List[VoiceClonePromptItem] per qwen-tts


def validate_audio_dict(audio: Any) -> dict:
    if not isinstance(audio, dict):
        raise TypeError("AUDIO must be a dict with 'waveform' and 'sample_rate'.")
    if "waveform" not in audio or "sample_rate" not in audio:
        raise KeyError("AUDIO dict must contain 'waveform' and 'sample_rate'.")
    return audio
