"""Shared Qwen3TTSModel loading helpers (import inside node execute when possible)."""

from __future__ import annotations

from typing import Any, Tuple

MODEL_IDS = [
    "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
    "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice",
    "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
    "Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice",
    "Qwen/Qwen3-TTS-12Hz-0.6B-Base",
]


def get_torch():
    import torch

    return torch


def resolve_device(device_pref: str) -> Any:
    import torch

    if device_pref == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(device_pref)


def resolve_dtype(precision: str) -> Any:
    import torch

    return {
        "bf16": torch.bfloat16,
        "fp16": torch.float16,
        "fp32": torch.float32,
    }[precision]


def pick_attn_implementation(device: Any) -> str:
    if device.type == "cpu":
        return "eager"
    try:
        import flash_attn  # noqa: F401

        return "flash_attention_2"
    except Exception:
        return "sdpa"


def load_qwen_model(
    model_id: str,
    precision: str,
    device_pref: str,
) -> Tuple[Any, Any, Any]:
    from qwen_tts import Qwen3TTSModel

    torch = get_torch()
    device = resolve_device(device_pref)
    dtype = resolve_dtype(precision)
    if device.type == "cpu" and dtype in (
        torch.float16,
        torch.bfloat16,
    ):
        dtype = torch.float32
    attn = pick_attn_implementation(device)

    # Map device string for from_pretrained (cuda:0 vs cpu)
    if device.type == "cuda":
        device_map = f"cuda:{device.index or 0}"
    else:
        device_map = "cpu"

    kwargs = {
        "dtype": dtype,
        "attn_implementation": attn,
    }
    try:
        model = Qwen3TTSModel.from_pretrained(model_id, device_map=device_map, **kwargs)
    except Exception:
        model = Qwen3TTSModel.from_pretrained(
            model_id,
            device_map=device_map,
            dtype=dtype,
            attn_implementation="eager",
        )
    return model, device, dtype


def is_voice_design_model(model_id: str) -> bool:
    return "VoiceDesign" in model_id


def is_base_clone_model(model_id: str) -> bool:
    return "-Base" in model_id and "Qwen3-TTS" in model_id


def is_custom_voice_model(model_id: str) -> bool:
    return "CustomVoice" in model_id
