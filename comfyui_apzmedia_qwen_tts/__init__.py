"""
APZmedia Qwen TTS — ComfyUI custom nodes for Qwen3-TTS (voice design, clone, library, segments).
"""

from __future__ import annotations

__version__ = "1.0.0"

try:
    from .nodes import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS
except ImportError as e:
    print(f"[APZmedia Qwen TTS] Failed to load nodes: {e}")
    NODE_CLASS_MAPPINGS = {}
    NODE_DISPLAY_NAME_MAPPINGS = {}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "__version__"]
