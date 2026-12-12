"""SQLAlchemy models. Only masked content is stored; uploaded files are never persisted."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _uuid() -> str:
    return uuid.uuid4().hex


class Base(DeclarativeBase):
    pass


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, index=True)
    input_type: Mapped[str] = mapped_column(String(16), index=True)  # message | url | screenshot | voice
    source: Mapped[str] = mapped_column(String(8), default="user", index=True)  # user | demo
    content_masked: Mapped[str] = mapped_column(Text)
    content_preview: Mapped[str] = mapped_column(String(160))
    risk_score: Mapped[int] = mapped_column(Integer, index=True)
    risk_level: Mapped[str] = mapped_column(String(8), index=True)
    category: Mapped[str] = mapped_column(String(32), index=True)
    confidence: Mapped[str] = mapped_column(String(10))
    explanation: Mapped[str] = mapped_column(Text)
    evidence: Mapped[list] = mapped_column(JSON, default=list)
    recommended_actions: Mapped[list] = mapped_column(JSON, default=list)
    things_to_avoid: Mapped[list] = mapped_column(JSON, default=list)
    limitations: Mapped[list] = mapped_column(JSON, default=list)
    extra: Mapped[dict] = mapped_column(JSON, default=dict)  # url info, linked urls, redaction counts, extraction info
    language: Mapped[str] = mapped_column(String(4), default="en")
    ai_summary: Mapped[str] = mapped_column(Text, default="")
    ai_explanation: Mapped[str] = mapped_column(Text, default="")
    ai_notes: Mapped[dict] = mapped_column(JSON, default=dict)
    provider_requested: Mapped[str] = mapped_column(String(24), default="mock")
    provider_used: Mapped[str] = mapped_column(String(24), default="mock")
    ai_generated: Mapped[bool] = mapped_column(Boolean, default=False)
    fallback_used: Mapped[bool] = mapped_column(Boolean, default=False)
    fallback_reason: Mapped[str] = mapped_column(String(200), default="")
    cloud_processing: Mapped[bool] = mapped_column(Boolean, default=False)
    latency_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
