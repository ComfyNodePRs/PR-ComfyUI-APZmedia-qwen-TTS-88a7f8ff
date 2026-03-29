"""
APZmedia Qwen TTS — ComfyUI custom node entry point.
Place this repository folder under ComfyUI/custom_nodes/.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

# ComfyUI adds custom_nodes/ to sys.path, not this folder.
# Insert our own directory so 'comfyui_apzmedia_qwen_tts' is importable.
_here = str(Path(__file__).parent)
if _here not in sys.path:
    sys.path.insert(0, _here)

_REQ_FILE = Path(__file__).parent / "requirements.txt"
_SENTINEL_PACKAGES = ["qwen_tts", "soundfile", "transformers"]


def _auto_install() -> None:
    """Install requirements.txt if any sentinel package is missing."""
    missing = []
    for pkg in _SENTINEL_PACKAGES:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)

    if not missing:
        return

    print(f"[APZmedia Qwen TTS] Missing packages: {missing}. Installing requirements...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", str(_REQ_FILE)],
            stdout=subprocess.DEVNULL,
        )
        print("[APZmedia Qwen TTS] Dependencies installed successfully.")
    except subprocess.CalledProcessError as e:
        print(f"[APZmedia Qwen TTS] Auto-install failed: {e}")
        print(f"[APZmedia Qwen TTS] Run manually: pip install -r {_REQ_FILE}")


_auto_install()

try:
    from comfyui_apzmedia_qwen_tts import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS, __version__
    print(f"[APZmedia Qwen TTS] Loaded v{__version__} — {len(NODE_CLASS_MAPPINGS)} nodes registered.")
except Exception as e:
    print(f"[APZmedia Qwen TTS] Failed to load nodes: {e}")
    NODE_CLASS_MAPPINGS = {}
    NODE_DISPLAY_NAME_MAPPINGS = {}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
