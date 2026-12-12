"""Speech-to-text via a LOCAL model (faster-whisper or Transformers Whisper). Optional dependencies.

No cloud speech API is used. If neither backend is installed the caller gets SttUnavailable and the UI
offers manual transcript entry. Real transcription has NOT been executed in the build environment
(no speech-recognition package or Whisper weights installed), only the fallback path is tested.
"""
from __future__ import annotations

import importlib.util
import os
import tempfile
import threading
import time
from dataclasses import dataclass

from ..core.config import get_settings
from .uploads import AUDIO_EXT


class SttUnavailable(Exception):
    pass


@dataclass
class Transcript:
    text: str
    language: str | None
    backend: str
    latency_ms: float


_lock = threading.Lock()
_model_cache: dict = {}


def _backend() -> str | None:
    pref = get_settings().stt_backend
    has_fw = importlib.util.find_spec("faster_whisper") is not None
    has_tf = importlib.util.find_spec("transformers") is not None and importlib.util.find_spec("torch") is not None
    if pref == "none":
        return None
    if pref == "faster-whisper":
        return "faster-whisper" if has_fw else None
    if pref == "transformers":
        return "transformers" if has_tf else None
    if has_fw:
        return "faster-whisper"
    if has_tf:
        return "transformers"
    return None


def stt_status() -> dict:
    s = get_settings()
    backend = _backend()
    if backend is None:
        return {"available": False, "backend": None, "model": s.whisper_model, "processing_location": "none",
                "reason": "No local speech-recognition package installed (faster-whisper or transformers+torch). "
                          "Enter the transcript manually.", "tested": False}
    return {"available": True, "backend": backend, "model": s.whisper_model, "processing_location": "on this device",
            "reason": "", "tested": False, "note": "Package present; transcription not tested in the build environment."}


def _size_name(model: str) -> str:
    return model.rsplit("/", 1)[-1].replace("whisper-", "") if "whisper-" in model else model


def transcribe(data: bytes, kind: str) -> Transcript:
    backend = _backend()
    if backend is None:
        raise SttUnavailable("Speech-to-text is not available on this device. Enter the transcript manually.")
    s = get_settings()
    fd, path = tempfile.mkstemp(suffix=AUDIO_EXT.get(kind, ".bin"), prefix="rm_audio_")
    start = time.perf_counter()
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        try:
            if backend == "faster-whisper":
                from faster_whisper import WhisperModel
                with _lock:
                    model = _model_cache.get("fw")
                    if model is None:
                        model = WhisperModel(_size_name(s.whisper_model), local_files_only=s.local_files_only)
                        _model_cache["fw"] = model
                segments, info = model.transcribe(path)
                text = " ".join(seg.text.strip() for seg in segments).strip()
                lang = getattr(info, "language", None)
            else:
                from transformers import pipeline
                with _lock:
                    pipe = _model_cache.get("tf")
                    if pipe is None:
                        pipe = pipeline("automatic-speech-recognition", model=s.whisper_model,
                                        model_kwargs={"local_files_only": s.local_files_only})
                        _model_cache["tf"] = pipe
                text = pipe(path, chunk_length_s=30, return_timestamps=False).get("text", "").strip()
                lang = None
        except SttUnavailable:
            raise
        except Exception as exc:
            raise SttUnavailable(f"Speech-to-text failed ({type(exc).__name__}). Enter the transcript manually.") from None
    finally:
        try:
            os.remove(path)
        except OSError:
            pass
    return Transcript(text=text, language=lang, backend=backend, latency_ms=round((time.perf_counter() - start) * 1000, 1))
