"""Save reference WAV + metadata JSON to a named voice library folder."""

from __future__ import annotations

from pathlib import Path

from ..lib import audio_utils
from ..lib.library_io import save_voice_library_entry
from ..types import AUDIO


class APZmedia_VoiceLibrarySave:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "audio": (AUDIO,),
                "name": ("STRING", {"default": "my_voice"}),
                "description": (
                    "STRING",
                    {"multiline": True, "default": "Voice notes for this entry."},
                ),
                "ref_text": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "Transcript of the reference audio (used when loading for clone).",
                    },
                ),
                "library_path": (
                    "STRING",
                    {
                        "default": "",
                        "tooltip": "Absolute folder for the voice library. Empty uses ComfyUI output.",
                    },
                ),
            }
        }

    RETURN_TYPES = ()
    FUNCTION = "save"
    CATEGORY = "APZmedia/TTS"
    OUTPUT_NODE = True

    def save(
        self,
        audio: dict,
        name: str,
        description: str,
        ref_text: str,
        library_path: str,
    ):
        import folder_paths

        mono, sr = audio_utils.comfy_audio_to_numpy_mono(audio)
        root = (library_path or "").strip()
        if not root:
            root = str(Path(folder_paths.get_output_directory()) / "apzmedia_voice_library")
        path = Path(root).expanduser()
        save_voice_library_entry(
            path,
            name=name,
            description=description,
            sample_rate=sr,
            ref_text=ref_text,
            wav_float32_mono=mono,
        )
        return ()
