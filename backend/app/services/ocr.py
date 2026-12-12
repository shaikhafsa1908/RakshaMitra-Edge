"""OCR via Tesseract (local). Gracefully reports unavailability."""
from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageOps

from ..core.config import get_settings


class OcrUnavailable(Exception):
    pass


@dataclass
class OcrResult:
    text: str
    languages: list[str]
    warning: str = ""


def _pytesseract():
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
        return pytesseract
    except Exception:
        raise OcrUnavailable("Tesseract OCR is not installed or not on PATH. Paste the text manually instead.") from None


def ocr_status() -> dict:
    settings = get_settings()
    try:
        pt = _pytesseract()
    except OcrUnavailable as exc:
        return {"available": False, "engine": "Tesseract", "reason": str(exc), "languages_requested": settings.ocr_langs}
    installed = set(pt.get_languages(config=""))
    wanted = [l for l in settings.ocr_langs.split("+") if l]
    return {"available": True, "engine": "Tesseract " + str(pt.get_tesseract_version()),
            "languages_requested": wanted, "languages_installed_matching": [l for l in wanted if l in installed],
            "languages_installed": sorted(installed), "processing_location": "on this device"}


def extract_text(img: Image.Image) -> OcrResult:
    pt = _pytesseract()
    settings = get_settings()
    installed = set(pt.get_languages(config=""))
    wanted = [l for l in settings.ocr_langs.split("+") if l]
    langs = [l for l in wanted if l in installed] or (["eng"] if "eng" in installed else [])
    if not langs:
        raise OcrUnavailable("No OCR language data is installed.")
    warning = ""
    missing = [l for l in wanted if l not in installed]
    if missing:
        warning = "OCR language data not installed: " + ", ".join(missing)
    prepared = ImageOps.exif_transpose(img).convert("L")
    if prepared.width < 1000:
        scale = 2 if prepared.width >= 400 else 3
        prepared = prepared.resize((prepared.width * scale, prepared.height * scale))
    try:
        text = pt.image_to_string(prepared, lang="+".join(langs), timeout=45)
    except Exception:
        raise OcrUnavailable("OCR failed or timed out. Paste the text manually instead.") from None
    return OcrResult(text=text.strip(), languages=langs, warning=warning)
