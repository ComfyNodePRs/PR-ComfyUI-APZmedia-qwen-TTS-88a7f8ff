"""Normalize Qwen3-TTS output to ComfyUI AUDIO dict (torch float32 [-1,1], shape [1,1,samples])."""

from __future__ import annotations

from typing import Any, Tuple

import numpy as np


def _to_numpy_1d(wav: Any) -> np.ndarray:
    if hasattr(wav, "detach"):
        wav = wav.detach().cpu().float().numpy()
    arr = np.asarray(wav, dtype=np.float32)
    if arr.ndim > 1:
        arr = np.squeeze(arr)
    if arr.ndim != 1:
        raise ValueError(f"Expected 1D waveform, got shape {arr.shape}")
    return arr.astype(np.float32, copy=False)


def numpy_waveform_to_comfy_audio(
    wav_1d: np.ndarray,
    sample_rate: int,
) -> dict:
    """Build ComfyUI AUDIO dict: waveform torch [1,1,samples] float32 in [-1, 1]."""
    import torch

    w = np.asarray(wav_1d, dtype=np.float32).reshape(-1)
    w = np.clip(w, -1.0, 1.0)
    t = torch.from_numpy(w).unsqueeze(0).unsqueeze(0)
    return {"waveform": t, "sample_rate": int(sample_rate)}


def qwen_output_to_comfy_audio(
    wavs: Any,
    sample_rate: int,
    index: int = 0,
) -> dict:
    """
    qwen-tts generate_* returns (wavs, sr) where wavs is a list of numpy arrays or tensors.
    """
    if wavs is None:
        raise ValueError("Empty waveform list from model.")
    if isinstance(wavs, (list, tuple)):
        w = wavs[index]
    else:
        w = wavs
    one_d = _to_numpy_1d(w)
    return numpy_waveform_to_comfy_audio(one_d, int(sample_rate))


def comfy_audio_to_numpy_mono(audio: dict) -> Tuple[np.ndarray, int]:
    """ComfyUI AUDIO dict -> 1D float32 numpy + sample rate."""
    wf = audio["waveform"]
    sr = int(audio["sample_rate"])
    if hasattr(wf, "detach"):
        x = wf.detach().cpu().float().numpy()
    else:
        x = np.asarray(wf, dtype=np.float32)
    x = np.squeeze(x)
    if x.ndim != 1:
        x = x.reshape(-1)
    return x.astype(np.float32, copy=False), sr


def resample_waveform_tensor(
    waveform_bcs: Any,
    orig_sr: int,
    target_sr: int,
) -> Any:
    """Resample [1,1,T] torch tensor. Uses torchaudio if available, else linear interp."""
    import torch

    if orig_sr == target_sr:
        return waveform_bcs
    x = waveform_bcs
    if x.dim() != 3:
        raise ValueError("Expected waveform shape [batch, channels, samples].")
    n = x.shape[-1]
    new_n = max(1, int(round(n * float(target_sr) / float(orig_sr))))
    try:
        import torchaudio

        y = torchaudio.functional.resample(
            x.squeeze(0), orig_sr, target_sr, rolloff=0.99
        )
        return y.unsqueeze(0)
    except Exception:
        flat = x.reshape(1, 1, -1)
        out = torch.nn.functional.interpolate(
            flat, size=new_n, mode="linear", align_corners=False
        )
        return out
