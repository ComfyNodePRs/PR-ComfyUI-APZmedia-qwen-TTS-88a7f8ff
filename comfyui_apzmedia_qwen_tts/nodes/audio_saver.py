"""Write ComfyUI AUDIO to WAV with optional path template tokens."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from ..lib import audio_utils
from ..lib.library_io import sanitize_filename_component
from ..types import AUDIO


def _expand_template(
    template: str,
    speaker: str,
    text_preview: str,
    seed: int,
) -> str:
    now = datetime.now()
    text_san = sanitize_filename_component(text_preview.replace("\n", " "), 40)
    mapping = {
        "date": now.strftime("%Y%m%d"),
        "datetime": now.strftime("%Y%m%d_%H%M%S"),
        "speaker": sanitize_filename_component(speaker or "speaker", 40),
        "text_preview": text_san,
        "seed": str(seed),
    }
    out = template
    for k, v in mapping.items():
        out = out.replace("{" + k + "}", v)
    out = sanitize_filename_component(out, 200)
    if not out.lower().endswith(".wav"):
        out += ".wav"
    return out


class APZmedia_AudioSaver:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "audio": (AUDIO,),
                "output_path": (
                    "STRING",
                    {
                        "default": "",
                        "tooltip": "Absolute directory to write WAV files. Empty uses ComfyUI output.",
                    },
                ),
                "filename_template": (
                    "STRING",
                    {
                        "default": "{datetime}_{speaker}_{text_preview}.wav",
                        "tooltip": "Tokens: {date}, {datetime}, {speaker}, {text_preview}, {seed}",
                    },
                ),
                "sample_rate": (
                    "INT",
                    {"default": 24000, "min": 8000, "max": 48000, "step": 1000},
                ),
            },
            "optional": {
                "speaker": ("STRING", {"default": "speaker"}),
                "text_preview": ("STRING", {"default": "preview"}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 2**31 - 1}),
            },
        }

    RETURN_TYPES = ()
    FUNCTION = "save"
    CATEGORY = "APZmedia/TTS"
    OUTPUT_NODE = True

    def save(
        self,
        audio: dict,
        output_path: str,
        filename_template: str,
        sample_rate: int,
        speaker: str = "speaker",
        text_preview: str = "preview",
        seed: int = 0,
    ):
        import folder_paths
        import numpy as np
        import soundfile as sf

        wf = audio["waveform"]
        orig_sr = int(audio["sample_rate"])
        if sample_rate != orig_sr:
            wf = audio_utils.resample_waveform_tensor(wf, orig_sr, sample_rate)
        else:
            pass

        mono, _ = audio_utils.comfy_audio_to_numpy_mono({"waveform": wf, "sample_rate": sample_rate})
        arr = np.asarray(mono, dtype=np.float32).reshape(-1)

        root_str = (output_path or "").strip()
        if root_str:
            out_dir = Path(root_str).expanduser()
        else:
            out_dir = Path(folder_paths.get_output_directory())
        out_dir.mkdir(parents=True, exist_ok=True)

        fname = _expand_template(filename_template, speaker, text_preview, seed)
        # prevent path injection in template result
        fname = re.sub(r'[<>:"/\\|?*]', "_", fname)
        dest = out_dir / fname
        dest.parent.mkdir(parents=True, exist_ok=True)

        sf.write(str(dest), arr, sample_rate, subtype="PCM_16")
        print(f"[APZmedia TTS] Saved audio to {dest.resolve()}")
        return ()
