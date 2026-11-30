"""
Static / CDN pre-rendered audio manifest lookup for lightweight web deployments.
Allows the FastAPI web server to serve pre-generated Kokoro MP3 files from local
disk or Cloudflare R2 (TTS_CDN_BASE_URL) without installing ONNX/FFmpeg/Kokoro.
"""
import json
import os
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path
from typing import FrozenSet, Optional

from core.config import BASE_DIR, settings

MANIFEST_PATH = BASE_DIR / "static" / "audio" / "en_manifest.json"
_lock = threading.Lock()
_manifest_cache: Optional[FrozenSet[str]] = None
_manifest_mtime: Optional[int] = None


def load_static_manifest() -> FrozenSet[str]:
    global _manifest_cache, _manifest_mtime
    if not MANIFEST_PATH.exists():
        return frozenset()
    mtime = MANIFEST_PATH.stat().st_mtime_ns
    with _lock:
        if _manifest_cache is not None and _manifest_mtime == mtime:
            return _manifest_cache
        try:
            raw = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            hashes = raw.get("hashes", raw) if isinstance(raw, dict) else raw
            _manifest_cache = frozenset(str(h).strip() for h in hashes if h)
        except (OSError, ValueError):
            _manifest_cache = frozenset()
        _manifest_mtime = mtime
        return _manifest_cache


def resolve_prebuilt_audio_url(cache_hash: str, local_path: Path) -> Optional[str]:
    """Return URL if MP3 exists on local disk or in CDN manifest, else None."""
    cdn = (settings.TTS_CDN_BASE_URL or "").strip().rstrip("/")
    if local_path.exists() and local_path.stat().st_size > 1024:
        return f"{cdn}/{cache_hash}.mp3" if cdn else f"/static/audio/cache/{cache_hash}.mp3"
    if cdn and cache_hash in load_static_manifest():
        return f"{cdn}/{cache_hash}.mp3"
    return None


def encode_wav_to_mp3(wav, out_mp3_path: Path, sample_rate: int = 24_000) -> float:
    """Pad, normalize (loudnorm), and encode mono 96kbps MP3 atomically."""
    import numpy as np
    import soundfile as sf

    lead_pad = np.zeros(int(sample_rate * 0.18), dtype=np.float32)
    tail_pad = np.zeros(int(sample_rate * 0.38), dtype=np.float32)
    min_samples = int(sample_rate * 0.90)
    full_wav = np.concatenate([lead_pad, wav, tail_pad])
    if full_wav.size < min_samples:
        full_wav = np.concatenate([full_wav, np.zeros(min_samples - full_wav.size, dtype=np.float32)])

    duration_sec = round(float(full_wav.size) / sample_rate, 2)
    fd_wav, tmp_wav = tempfile.mkstemp(prefix="pbt_tts_", suffix=".wav")
    os.close(fd_wav)
    fd_mp3, tmp_mp3 = tempfile.mkstemp(prefix="pbt_tts_", suffix=".mp3", dir=str(out_mp3_path.parent))
    os.close(fd_mp3)
    try:
        sf.write(tmp_wav, full_wav, sample_rate, subtype="PCM_16")
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            import imageio_ffmpeg
            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        cmd = [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", tmp_wav,
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ac", "1", "-ar", str(sample_rate), "-b:a", "96k", tmp_mp3,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if proc.returncode != 0 or not Path(tmp_mp3).exists() or Path(tmp_mp3).stat().st_size < 1024:
            subprocess.run(
                [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", tmp_wav, "-ac", "1", "-ar", str(sample_rate), "-b:a", "96k", tmp_mp3],
                check=True, capture_output=True, text=True, timeout=30,
            )
        os.replace(tmp_mp3, str(out_mp3_path))
    finally:
        for p in (tmp_wav, tmp_mp3):
            try:
                if os.path.exists(p):
                    os.remove(p)
            except OSError:
                pass
    return duration_sec
