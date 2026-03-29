"""List voices available in a library folder (utility / debug node)."""

from __future__ import annotations

import hashlib
from pathlib import Path

from ..lib.library_io import list_voice_names, load_metadata


class APZmedia_VoiceLibraryList:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "library_path": (
                    "STRING",
                    {
                        "default": "",
                        "tooltip": "Folder containing voice subfolders. Empty uses ComfyUI output/apzmedia_voice_library.",
                    },
                ),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("voice_list",)
    FUNCTION = "list_voices"
    CATEGORY = "APZmedia/TTS"
    OUTPUT_NODE = False

    @classmethod
    def IS_CHANGED(cls, library_path):
        try:
            root = _resolve_root(library_path)
            names = list_voice_names(root)
            payload = str(root.resolve()) + "|" + ",".join(sorted(names))
            return hashlib.md5(payload.encode()).hexdigest()
        except Exception:
            return float("nan")

    def list_voices(self, library_path: str):
        root = _resolve_root(library_path)
        names = list_voice_names(root)
        if not names:
            return (f"No voices found in: {root}\n(Library is empty or path does not exist.)",)

        lines = [f"Library: {root}", f"{len(names)} voice(s):\n"]
        for name in names:
            vdir = root / name
            try:
                meta = load_metadata(vdir)
                desc = f"  {name}  —  {meta.description}" if meta.description else f"  {name}"
                if meta.ref_text:
                    desc += f'\n    ref: "{meta.ref_text[:60]}{"…" if len(meta.ref_text) > 60 else ""}"'
            except Exception:
                desc = f"  {name}  (metadata unreadable)"
            lines.append(desc)

        return ("\n".join(lines),)


def _resolve_root(library_path: str) -> Path:
    root_str = (library_path or "").strip()
    if root_str:
        return Path(root_str).expanduser()
    try:
        import folder_paths
        return Path(folder_paths.get_output_directory()) / "apzmedia_voice_library"
    except Exception:
        return Path("apzmedia_voice_library")
