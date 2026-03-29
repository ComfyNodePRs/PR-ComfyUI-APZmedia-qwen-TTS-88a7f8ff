"""Voice library: WAV + JSON per voice, pathlib + atomic writes."""

from __future__ import annotations

import json
import os
import re
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

_LOCKS: dict[str, threading.Lock] = {}
_LOCK_GUARD = threading.Lock()


def _lock_for(root: Path) -> threading.Lock:
    key = str(root.resolve())
    with _LOCK_GUARD:
        if key not in _LOCKS:
            _LOCKS[key] = threading.Lock()
        return _LOCKS[key]


def sanitize_filename_component(s: str, max_len: int = 80) -> str:
    s = s.strip()
    s = re.sub(r'[<>:"/\\|?*]', "_", s)
    s = s[:max_len] if max_len else s
    return s or "voice"


@dataclass
class VoiceMetadata:
    name: str
    description: str
    created: str
    sample_rate: int
    ref_text: str


def voice_dir(library_path: Path, name: str) -> Path:
    safe = sanitize_filename_component(name, 120)
    return library_path / safe


def list_voice_names(library_path: Path) -> List[str]:
    if not library_path.is_dir():
        return []
    names: List[str] = []
    for p in sorted(library_path.iterdir()):
        if p.is_dir() and (p / "metadata.json").is_file():
            names.append(p.name)
    return names


def atomic_write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with _lock_for(path.parent):
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, path)


def save_voice_library_entry(
    library_path: Path,
    name: str,
    description: str,
    sample_rate: int,
    ref_text: str,
    wav_float32_mono: Any,
) -> Path:
    """Write WAV (float32 mono via soundfile) + metadata.json. Returns voice directory."""
    import numpy as np
    import soundfile as sf

    root = library_path.expanduser()
    root.mkdir(parents=True, exist_ok=True)
    vdir = voice_dir(root, name)
    vdir.mkdir(parents=True, exist_ok=True)

    wav_path = vdir / "reference.wav"
    meta_path = vdir / "metadata.json"

    arr = np.asarray(wav_float32_mono, dtype=np.float32).reshape(-1)
    sf.write(str(wav_path), arr, sample_rate, subtype="PCM_16")

    meta = VoiceMetadata(
        name=sanitize_filename_component(name, 120),
        description=description or "",
        created=datetime.now(timezone.utc).isoformat(),
        sample_rate=int(sample_rate),
        ref_text=ref_text or "",
    )
    atomic_write_json(
        meta_path,
        {
            "name": meta.name,
            "description": meta.description,
            "created": meta.created,
            "sample_rate": meta.sample_rate,
            "ref_text": meta.ref_text,
        },
    )
    return vdir


def load_metadata(voice_dir_path: Path) -> VoiceMetadata:
    with open(voice_dir_path / "metadata.json", "r", encoding="utf-8") as f:
        d = json.load(f)
    return VoiceMetadata(
        name=d.get("name", voice_dir_path.name),
        description=d.get("description", ""),
        created=d.get("created", ""),
        sample_rate=int(d.get("sample_rate", 24000)),
        ref_text=d.get("ref_text", ""),
    )


def load_reference_wav(voice_dir_path: Path) -> tuple[Any, int]:
    import soundfile as sf

    wav_path = voice_dir_path / "reference.wav"
    data, sr = sf.read(str(wav_path), dtype="float32")
    if data.ndim > 1:
        data = data[:, 0]
    return data, int(sr)
