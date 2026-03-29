import json
from pathlib import Path

import numpy as np

from comfyui_apzmedia_qwen_tts.lib.library_io import (
    list_voice_names,
    load_metadata,
    save_voice_library_entry,
    sanitize_filename_component,
)


def test_sanitize_filename():
    assert "a_b" in sanitize_filename_component('a:b', 10) or sanitize_filename_component('a:b', 10) == "a_b"


def test_save_and_list_roundtrip(tmp_path: Path):
    wav = np.zeros(800, dtype=np.float32)
    save_voice_library_entry(
        tmp_path,
        name="Test Voice",
        description="d",
        sample_rate=24000,
        ref_text="hello",
        wav_float32_mono=wav,
    )
    names = list_voice_names(tmp_path)
    assert "Test Voice" in names
    meta = load_metadata(tmp_path / "Test Voice")
    assert meta.ref_text == "hello"
    assert meta.sample_rate == 24000
    j = json.loads((tmp_path / "Test Voice" / "metadata.json").read_text(encoding="utf-8"))
    assert j["name"]
