from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from ..core.config import get_settings
from ..db.models import Analysis
from ..db.session import get_db
from ..providers.device import device_info
from ..providers.registry import all_statuses, get_provider
from ..services import analysis_service as svc
from ..services.assistant import answer_question
from ..services.demo_data import DEMO_MESSAGES, DEMO_URLS
from ..services.i18n import LANGUAGES, lang_or_default
from ..services.ocr import OcrUnavailable, extract_text, ocr_status
from ..services.reports import analysis_markdown, history_csv
from ..services.stats import compute_stats
from ..services.stt import SttUnavailable, stt_status, transcribe
from ..services.uploads import UploadError, validate_audio, validate_image
from .schemas import AssistantIn, MessageIn, UrlIn

router = APIRouter(prefix="/api")


# ---------------------------------------------------------------- helpers
async def _read_limited(file: UploadFile, max_mb: int) -> bytes:
    data = await file.read(max_mb * 1024 * 1024 + 1)
    return data


def _err(code: str, message: str, status: int) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": message}})


# ---------------------------------------------------------------- health / status
@router.get("/health")
def health():
    s = get_settings()
    return {"status": "ok", "app": s.app_name, "version": s.version, "time": datetime.now(timezone.utc).isoformat()}


def _qualcomm_stages(statuses) -> list[dict]:
    q = next(p for p in statuses if p.name == "qualcomm")
    reachable = q.available
    return [
        {"stage": "Designed for Snapdragon", "state": "yes", "note": "Architecture targets Snapdragon-powered Windows PCs."},
        {"stage": "Integration implemented", "state": "partial",
         "note": "Client for the GenieX local server is implemented; it has not been tested against a real GenieX server."},
        {"stage": "Runtime installed", "state": "detected" if reachable else "not_detected",
         "note": "GenieX server reachable on loopback." if reachable else (q.reason or "GenieX server not reachable.")},
        {"stage": "Model loaded", "state": "detected" if q.model_loaded else "not_detected",
         "note": "Configured model is listed by the server." if q.model_loaded else "Model not reported by a running server."},
        {"stage": "NPU execution verified", "state": "pending",
         "note": "Not verified - pending Snapdragon verification (see docs/snapdragon-test-checklist.md)."},
        {"stage": "Benchmark measured", "state": "not_measured",
         "note": "No benchmark has been run. Per-request latency is shown only when a request actually ran."},
    ]


@router.get("/system/status")
def system_status():
    s = get_settings()
    statuses = all_statuses()
    active = next(p for p in statuses if p.name == (s.ai_provider if s.ai_provider in {p.name for p in statuses} else "mock"))
    return {
        "app": {"name": s.app_name, "version": s.version, "owner": s.owner},
        "active_provider": active.name,
        "providers": [p.model_dump() for p in statuses],
        "device": device_info(),
        "ocr": ocr_status(),
        "speech_to_text": stt_status(),
        "qualcomm_stages": _qualcomm_stages(statuses),
        "limits": {"max_text_chars": s.max_text_chars, "max_image_mb": s.max_image_mb, "max_audio_mb": s.max_audio_mb},
        "languages": LANGUAGES,
    }


@router.get("/privacy/status")
def privacy_status(db: Session = Depends(get_db)):
    s = get_settings()
    statuses = {p.name: p for p in all_statuses()}
    name = s.ai_provider if s.ai_provider in statuses else "mock"
    p = statuses[name]
    user_count = db.scalar(select(func.count()).select_from(Analysis).where(Analysis.source == "user")) or 0
    demo_count = db.scalar(select(func.count()).select_from(Analysis).where(Analysis.source == "demo")) or 0
    return {
        "active_provider": name,
        "provider_state": p.state,
        "ai_model_in_use": p.ai_model_in_use and p.available,
        "local_processing": True,
        "cloud_processing": False,
        "content_leaves_device": False,
        "explanation": (
            "No code path sends submitted content to a remote service. OCR and speech recognition run locally. "
            "The Qualcomm provider only accepts loopback addresses. Statement is by design and covered by tests; "
            "it is not an independent network audit."
        ),
        "model_downloads_allowed": not s.local_files_only,
        "stored_analysis_count": user_count,
        "demo_record_count": demo_count,
        "retention": ("Records are kept until you delete them." if s.history_retention_days <= 0
                      else f"Records older than {s.history_retention_days} days are deleted at startup."),
        "stored": ["Masked text of what you submit (OTPs, passwords, PINs, CVV and card numbers replaced)",
                   "Risk score, level, category and evidence", "Explanation text and which provider produced it",
                   "Timestamps"],
        "not_stored": ["Uploaded screenshot and audio files (processed in memory / temp file deleted immediately)",
                       "Unmasked OTPs, passwords, card numbers", "Request bodies in server logs"],
        "redaction": {"enabled": True, "covers": ["OTP", "password", "card number (Luhn-valid)", "CVV", "PIN", "12-digit ID numbers"]},
        "ocr_processing": "on this device (Tesseract)" if ocr_status().get("available") else "unavailable",
        "stt_processing": "on this device" if stt_status().get("available") else "unavailable",
        "cors_origins": s.cors_origin_list,
    }


# ---------------------------------------------------------------- analysis
@router.post("/analyze/message")
def analyze_message_endpoint(body: MessageIn, db: Session = Depends(get_db)):
    row = svc.analyze_text(db, body.text, source_type=body.source_type, language=body.language)
    return svc.to_dict(row)


@router.post("/analyze/url")
def analyze_url_endpoint(body: UrlIn, db: Session = Depends(get_db)):
    row = svc.analyze_link(db, body.url, language=body.language)
    return svc.to_dict(row)


@router.post("/extract/screenshot")
async def extract_screenshot(file: UploadFile = File(...)):
    s = get_settings()
    data = await _read_limited(file, s.max_image_mb)
    img = validate_image(data, s.max_image_mb, s.max_image_pixels)
    try:
        res = extract_text(img)
    except OcrUnavailable as exc:
        return _err("ocr_unavailable", str(exc), 503)
    return {"text": res.text, "languages": res.languages, "warning": res.warning, "characters": len(res.text)}


@router.post("/analyze/screenshot")
async def analyze_screenshot(file: UploadFile = File(...), language: str = Form("en"), db: Session = Depends(get_db)):
    s = get_settings()
    data = await _read_limited(file, s.max_image_mb)
    img = validate_image(data, s.max_image_mb, s.max_image_pixels)
    try:
        res = extract_text(img)
    except OcrUnavailable as exc:
        return _err("ocr_unavailable", str(exc), 503)
    if not res.text.strip():
        return _err("no_text_found", "No readable text was found in the image. Type or paste the text manually.", 422)
    row = svc.analyze_text(db, res.text, source_type="screenshot", language=lang_or_default(language),
                           extra={"extraction": {"engine": "Tesseract (local)", "languages": res.languages,
                                                 "characters": len(res.text), "warning": res.warning}})
    return svc.to_dict(row)


@router.post("/extract/audio")
async def extract_audio(file: UploadFile = File(...)):
    s = get_settings()
    data = await _read_limited(file, s.max_audio_mb)
    kind = validate_audio(data, s.max_audio_mb)
    try:
        t = transcribe(data, kind)
    except SttUnavailable as exc:
        return _err("stt_unavailable", str(exc), 503)
    return {"text": t.text, "language": t.language, "backend": t.backend, "latency_ms": t.latency_ms,
            "note": "Automatic transcripts can contain errors. Review and edit before analysis."}


@router.post("/analyze/audio")
async def analyze_audio(file: UploadFile = File(...), language: str = Form("en"),
                        transcript: str | None = Form(None), db: Session = Depends(get_db)):
    s = get_settings()
    data = await _read_limited(file, s.max_audio_mb)
    kind = validate_audio(data, s.max_audio_mb)
    extra: dict = {}
    if transcript and transcript.strip():
        text = transcript
        extra["extraction"] = {"engine": "manual transcript entered by user"}
    else:
        try:
            t = transcribe(data, kind)
        except SttUnavailable as exc:
            return _err("stt_unavailable", str(exc), 503)
        text = t.text
        extra["extraction"] = {"engine": f"{t.backend} (local)", "language": t.language, "latency_ms": t.latency_ms}
    if not text.strip():
        return _err("no_speech_found", "No speech was recognized. Enter the transcript manually.", 422)
    row = svc.analyze_text(db, text, source_type="voice", language=lang_or_default(language), extra=extra)
    return svc.to_dict(row)


@router.post("/assistant")
def assistant(body: AssistantIn, db: Session = Depends(get_db)):
    analysis = None
    if body.analysis_id:
        analysis = svc.get_analysis(db, body.analysis_id)
        if analysis is None:
            raise HTTPException(status_code=404, detail="Analysis not found.")
    if not body.question.strip() and analysis is None:
        return answer_question("", body.language, None)
    return answer_question(body.question, body.language, analysis)


# ---------------------------------------------------------------- history
@router.get("/history")
def history(search: str | None = Query(None, max_length=100), level: Literal["low", "medium", "high"] | None = None,
            input_type: Literal["message", "url", "screenshot", "voice"] | None = None,
            category: str | None = Query(None, max_length=32), source: Literal["user", "demo"] | None = None,
            limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    rows, total = svc.list_analyses(db, search=search, level=level, input_type=input_type, category=category,
                                    source=source, limit=limit, offset=offset)
    return {"items": [svc.to_dict(r, full=False) for r in rows], "total": total, "limit": limit, "offset": offset}


@router.get("/history/{analysis_id}")
def history_item(analysis_id: str, db: Session = Depends(get_db)):
    row = svc.get_analysis(db, analysis_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return svc.to_dict(row)


@router.delete("/history/{analysis_id}")
def delete_item(analysis_id: str, db: Session = Depends(get_db)):
    row = svc.get_analysis(db, analysis_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    db.delete(row)
    db.commit()
    return {"deleted": 1}


@router.delete("/history")
def clear_history(scope: Literal["all", "user", "demo"] = "all", db: Session = Depends(get_db)):
    q = delete(Analysis)
    if scope != "all":
        q = q.where(Analysis.source == scope)
    result = db.execute(q)
    db.commit()
    return {"deleted": result.rowcount or 0, "scope": scope}


# ---------------------------------------------------------------- stats / reports / demo
@router.get("/stats")
def stats(include_demo: bool = False, db: Session = Depends(get_db)):
    return compute_stats(db, include_demo=include_demo)


@router.get("/analyses/{analysis_id}/report")
def report(analysis_id: str, format: Literal["md", "json"] = "md", db: Session = Depends(get_db)):
    row = svc.get_analysis(db, analysis_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    if format == "json":
        return Response(content=__import__("json").dumps(svc.to_dict(row), ensure_ascii=False, indent=2),
                        media_type="application/json",
                        headers={"Content-Disposition": f'attachment; filename="rakshamitra-report-{row.id[:8]}.json"'})
    return PlainTextResponse(analysis_markdown(row), media_type="text/markdown; charset=utf-8",
                             headers={"Content-Disposition": f'attachment; filename="rakshamitra-report-{row.id[:8]}.md"'})


@router.get("/export/history.csv")
def export_history(include_demo: bool = False, db: Session = Depends(get_db)):
    q = select(Analysis).order_by(Analysis.created_at.desc())
    if not include_demo:
        q = q.where(Analysis.source == "user")
    rows = db.execute(q).scalars().all()
    return PlainTextResponse(history_csv(rows), media_type="text/csv; charset=utf-8",
                             headers={"Content-Disposition": 'attachment; filename="rakshamitra-history.csv"'})


@router.post("/demo/load")
def load_demo(db: Session = Depends(get_db)):
    existing = db.scalar(select(func.count()).select_from(Analysis).where(Analysis.source == "demo")) or 0
    if existing:
        return {"loaded": 0, "already_present": existing}
    n = 0
    for text in DEMO_MESSAGES:
        svc.analyze_text(db, text, source_type="message", source="demo")
        n += 1
    for url in DEMO_URLS:
        svc.analyze_link(db, url, source="demo")
        n += 1
    return {"loaded": n, "already_present": 0}
