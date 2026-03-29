"""
ComfyUI custom node entry: re-exports mappings from the inner package.
Place this repository folder under ComfyUI/custom_nodes/ (e.g. clone as comfyui-apzmedia-qwen-tts).
"""

from comfyui_apzmedia_qwen_tts import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS, __version__

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "__version__"]
