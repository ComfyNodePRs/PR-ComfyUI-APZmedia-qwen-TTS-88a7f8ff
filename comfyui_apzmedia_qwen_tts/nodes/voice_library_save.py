"""Save reference WAV + metadata JSON to a named voice library folder."""

from __future__ import annotations

from pathlib import Path

from ..lib import audio_utils
from ..lib.library_io import save_voice_library_entry
from ..types import AUDIO, VOICE_PROMPT


class APZmedia_VoiceLibrarySave:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "audio": (AUDIO,),
                "name": (
                    "STRING",
                    {"default": "my_voice", "tooltip": "Subfolder name for this voice in the library."},
                ),
                "library_path": (
                    "STRING",
                    {
                        "default": "",
                        "tooltip": "Absolute folder for the voice library. Empty uses ComfyUI output/apzmedia_voice_library.",
                    },
                ),
            },
            "optional": {
                "voice_prompt": (
                    VOICE_PROMPT,
                    {"tooltip": "Speaker embedding from Voice Design. Stored so it can be cached — not serialized to disk (WAV is the durable format)."},
                ),
                "ref_text": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "",
                        "tooltip": "Transcript of the reference audio. Wire from Voice Design's reference_text output.",
                    },
                ),
                "description": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "",
                        "tooltip": "Human-readable notes. Wire from Voice Design's voice_description output to auto-populate.",
                    },
                ),
            },
        }

    RETURN_TYPES = ()
    FUNCTION = "save"
    CATEGORY = "APZmedia/TTS"
    OUTPUT_NODE = True

    def save(
        self,
        audio: dict,
        name: str,
        library_path: str,
        voice_prompt=None,
        ref_text: str = "",
        description: str = "",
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
            description=description or "",
            sample_rate=sr,
            ref_text=ref_text or "",
            wav_float32_mono=mono,
        )
        return ()
