"""Load Qwen3-TTS once; output cached by ComfyUI."""

from __future__ import annotations

from ..qwen_helpers import load_qwen_model
from ..types import QWEN_TTS_MODEL, QwenTTSModelHandle


class APZmedia_ModelLoader:
    @classmethod
    def INPUT_TYPES(cls):
        from ..qwen_helpers import MODEL_IDS

        return {
            "required": {
                "model_name": (MODEL_IDS, {"default": MODEL_IDS[0]}),
                "precision": (
                    ["bf16", "fp16", "fp32"],
                    {"default": "bf16"},
                ),
                "device": (
                    ["auto", "cuda", "cpu"],
                    {"default": "auto"},
                ),
            }
        }

    RETURN_TYPES = (QWEN_TTS_MODEL,)
    RETURN_NAMES = ("model",)
    FUNCTION = "load_model"
    CATEGORY = "APZmedia/TTS"
    OUTPUT_NODE = False

    def load_model(self, model_name: str, precision: str, device: str):
        model, dev, dtype = load_qwen_model(model_name, precision, device)
        handle = QwenTTSModelHandle(model=model, model_id=model_name, device=dev, dtype=dtype)
        return (handle,)
