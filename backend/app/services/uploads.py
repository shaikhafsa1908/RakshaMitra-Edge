"""Upload validation based on file CONTENT (magic bytes / decoder), never on file name or declared type."""
from __future__ import annotations

import io

from PIL import Image, UnidentifiedImageError


class UploadError(Exception):
    def __init__(self, code: str, message: str, status: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


ALLOWED_IMAGE_FORMATS = {"PNG", "JPEG", "WEBP"}
AUDIO_EXT = {"wav": ".wav", "mp3": ".mp3", "ogg": ".ogg", "flac": ".flac", "m4a": ".m4a", "webm": ".webm"}


def check_size(data: bytes, max_mb: int, kind: str) -> None:
    if not data:
        raise UploadError("empty_file", f"The {kind} file is empty.")
    if len(data) > max_mb * 1024 * 1024:
        raise UploadError("file_too_large", f"The {kind} file is larger than the {max_mb} MB limit.", 413)


def validate_image(data: bytes, max_mb: int, max_pixels: int) -> Image.Image:
    check_size(data, max_mb, "image")
    Image.MAX_IMAGE_PIXELS = max_pixels
    try:
        probe = Image.open(io.BytesIO(data))
        fmt = probe.format
        probe.verify()
        img = Image.open(io.BytesIO(data))
        img.load()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError, ValueError):
        raise UploadError("invalid_image", "The file is not a valid PNG, JPEG or WebP image.", 415) from None
    if fmt not in ALLOWED_IMAGE_FORMATS:
        raise UploadError("unsupported_image_type", "Only PNG, JPEG and WebP screenshots are supported.", 415)
    if img.width * img.height > max_pixels:
        raise UploadError("image_too_large", "The image dimensions are too large.", 413)
    return img


def sniff_audio(data: bytes) -> str | None:
    if data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        return "wav"
    if data[:3] == b"ID3" or (len(data) > 1 and data[0] == 0xFF and (data[1] & 0xE0) == 0xE0):
        return "mp3"
    if data[:4] == b"OggS":
        return "ogg"
    if data[:4] == b"fLaC":
        return "flac"
    if data[4:8] == b"ftyp":
        return "m4a"
    if data[:4] == b"\x1aE\xdf\xa3":
        return "webm"
    return None


def validate_audio(data: bytes, max_mb: int) -> str:
    check_size(data, max_mb, "audio")
    kind = sniff_audio(data)
    if kind is None:
        raise UploadError("unsupported_audio_type", "Unsupported audio file. Use WAV, MP3, OGG, FLAC, M4A or WebM.", 415)
    return kind
