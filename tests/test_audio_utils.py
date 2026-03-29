import numpy as np
import torch

from comfyui_apzmedia_qwen_tts.lib import audio_utils


def test_numpy_to_comfy_shape_and_range():
    x = np.linspace(-2.0, 2.0, 1000, dtype=np.float32)
    d = audio_utils.numpy_waveform_to_comfy_audio(x, 24000)
    assert "waveform" in d and "sample_rate" in d
    w = d["waveform"]
    assert w.shape == (1, 1, 1000)
    assert w.dtype == torch.float32
    assert float(w.min()) >= -1.0 and float(w.max()) <= 1.0


def test_comfy_roundtrip():
    x = np.random.randn(500).astype(np.float32) * 0.1
    d = audio_utils.numpy_waveform_to_comfy_audio(x, 16000)
    y, sr = audio_utils.comfy_audio_to_numpy_mono(d)
    assert sr == 16000
    assert y.shape == (500,)
