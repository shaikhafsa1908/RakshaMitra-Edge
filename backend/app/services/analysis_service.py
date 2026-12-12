"""Orchestration: deterministic detection -> AI/template explanation -> persistence.

The risk score is taken ONLY from the rules engine. Providers cannot change it.
"""
from __future__ import annotations

import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import get_settings
from ..core.redaction import redact_text
from ..db.models import Analysis
from ..detection import analyze_message, analyze_url
from ..detection.guidance import CATEGORY_LABELS
from ..detection.types import DetectionResult
from ..providers.base import EvidenceItem, ExplainInput
from ..providers.registry import ExplainMeta, explain_with_fallback, get_provider
from .i18n import lang_or_default

INPUT_TYPES = {"message", "url", "screenshot", "voice"}


class InputError(ValueError):
    pass


def _preview(text: str, n: int = 140) -> str:
    one = re.sub(r"\s+", " ", text).strip()
    return one if len(one) <= n else one[: n - 1] + "…"


def _explain(result: DetectionResult, masked_text: str, language: str):
    data = ExplainInput(
        input_type=result.input_type, risk_score=result.risk_score, risk_level=result.risk_level,
        category=result.category, language=language, masked_text=masked_text,
        evidence=[EvidenceItem(rule_id=e.rule_id, label=e.label, detail=e.detail, excerpt=e.excerpt) for e in result.evidence],
    )
    return explain_with_fallback(data)


def _persist(db: Session, *, input_type: str, source: str, masked: str, preview: str, result: DetectionResult,
             language: str, ai, meta: ExplainMeta, extra: dict) -> Analysis:
    row = Analysis(
        input_type=input_type, source=source, content_masked=masked, content_preview=preview,
        risk_score=result.risk_score, risk_level=result.risk_level, category=result.category,
        confidence=result.confidence, explanation=result.explanation,
        evidence=[e.model_dump() for e in result.evidence], recommended_actions=result.recommended_actions,
        things_to_avoid=result.things_to_avoid, limitations=result.limitations, extra=extra, language=language,
        ai_summary=ai.summary, ai_explanation=ai.plain_explanation,
        ai_notes={n.rule_id: n.note for n in ai.evidence_notes},
        provider_requested=meta.provider_requested, provider_used=meta.provider_used,
        ai_generated=meta.ai_generated, fallback_used=meta.fallback_used, fallback_reason=meta.fallback_reason,
        cloud_processing=meta.cloud_processing, latency_ms=meta.latency_ms,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def analyze_text(db: Session, text: str, *, source_type: str = "message", language: str = "en",
                 source: str = "user", extra: dict | None = None) -> Analysis:
    s = get_settings()
    if source_type not in {"message", "screenshot", "voice"}:
        raise InputError("Invalid source type.")
    text = (text or "").strip()
    if not text:
        raise InputError("Text is empty.")
    if len(text) > s.max_text_chars:
        raise InputError(f"Text is longer than {s.max_text_chars} characters.")
    language = lang_or_default(language)
    result = analyze_message(text)
    masked = redact_text(text)
    ai, meta = _explain(result, masked, language)
    ex = {"redaction_counts": result.redaction_counts, "linked_urls": result.linked_urls, **(extra or {})}
    return _persist(db, input_type=source_type, source=source, masked=masked, preview=_preview(masked), result=result,
                    language=language, ai=ai, meta=meta, extra=ex)


def analyze_link(db: Session, url: str, *, language: str = "en", source: str = "user") -> Analysis:
    language = lang_or_default(language)
    result = analyze_url(url)  # raises InvalidURL
    masked = result.original_url or ""
    ai, meta = _explain(result, masked, language)
    ex = {"original_url": result.original_url, "normalized_url": result.normalized_url,
          "domain": result.domain.model_dump() if result.domain else None, "link_opened": False,
          "reputation_lookup": "not performed"}
    return _persist(db, input_type="url", source=source, masked=masked, preview=_preview(masked), result=result,
                    language=language, ai=ai, meta=meta, extra=ex)


def ai_label(a: Analysis) -> str:
    if a.ai_generated:
        return f"AI-generated explanation via '{a.provider_used}' provider (on this device). The risk score comes from the rules engine."
    if a.fallback_used:
        return f"Template explanation - the '{a.provider_requested}' provider was unavailable, so no AI model was used."
    return "Template explanation - no AI model was used. The risk score comes from the rules engine."


def to_dict(a: Analysis, full: bool = True) -> dict:
    base = {
        "id": a.id, "created_at": a.created_at.isoformat(), "input_type": a.input_type, "source": a.source,
        "content_preview": a.content_preview, "risk_score": a.risk_score, "risk_level": a.risk_level,
        "category": a.category, "category_label": CATEGORY_LABELS.get(a.category, a.category),
        "provider_used": a.provider_used, "ai_generated": a.ai_generated,
    }
    if not full:
        return base
    base.update({
        "content_masked": a.content_masked, "confidence": a.confidence, "explanation": a.explanation,
        "evidence": a.evidence, "recommended_actions": a.recommended_actions, "things_to_avoid": a.things_to_avoid,
        "limitations": a.limitations, "extra": a.extra, "language": a.language,
        "ai": {"summary": a.ai_summary, "explanation": a.ai_explanation, "notes": a.ai_notes,
               "generated_by_model": a.ai_generated, "provider_requested": a.provider_requested,
               "provider_used": a.provider_used, "fallback_used": a.fallback_used,
               "fallback_reason": a.fallback_reason, "label": ai_label(a)},
        "processing": {"cloud": a.cloud_processing, "location": "on this device", "latency_ms": a.latency_ms,
                       "latency_note": "Measured on this device" if a.latency_ms is not None else "No model inference was run"},
    })
    return base


def get_analysis(db: Session, analysis_id: str) -> Analysis | None:
    return db.get(Analysis, analysis_id)


def list_analyses(db: Session, *, search: str | None = None, level: str | None = None, input_type: str | None = None,
                  category: str | None = None, source: str | None = None, limit: int = 50, offset: int = 0):
    q = select(Analysis)
    if level:
        q = q.where(Analysis.risk_level == level)
    if input_type:
        q = q.where(Analysis.input_type == input_type)
    if category:
        q = q.where(Analysis.category == category)
    if source:
        q = q.where(Analysis.source == source)
    if search:
        like = f"%{search.strip()[:100]}%"
        q = q.where(Analysis.content_masked.ilike(like))
    total_q = q.with_only_columns(Analysis.id)
    total = len(db.execute(total_q).all())
    rows = db.execute(q.order_by(Analysis.created_at.desc()).limit(limit).offset(offset)).scalars().all()
    return rows, total
