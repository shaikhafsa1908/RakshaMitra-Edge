"""Shared detection result types. The rules engine is the ONLY source of risk scores."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

RiskLevel = Literal["low", "medium", "high"]

MEDIUM_THRESHOLD = 30
HIGH_THRESHOLD = 65


class Evidence(BaseModel):
    rule_id: str
    category: str
    label: str
    detail: str
    excerpt: str = ""
    weight: float = Field(ge=0, le=1)
    source: Literal["message", "url"] = "message"


class DomainInfo(BaseModel):
    host: str
    registered_domain: str
    suffix: str
    subdomains: list[str]
    is_ip: bool
    port: int | None
    scheme: str
    scheme_assumed: bool
    path: str
    query_keys: list[str]
    has_userinfo: bool
    unicode_host: str | None = None


class DetectionResult(BaseModel):
    input_type: Literal["message", "url"]
    risk_score: int = Field(ge=0, le=100)
    risk_level: RiskLevel
    category: str
    evidence: list[Evidence]
    explanation: str
    recommended_actions: list[str]
    things_to_avoid: list[str]
    limitations: list[str]
    confidence: Literal["low", "moderate"]
    redaction_counts: dict[str, int] = Field(default_factory=dict)
    # URL-specific
    original_url: str | None = None
    normalized_url: str | None = None
    domain: DomainInfo | None = None
    # message-specific: URLs found inside the message and their individual scores
    linked_urls: list[dict] = Field(default_factory=list)


def combine_weights(weights: list[float]) -> int:
    """Noisy-OR combination: independent signals reinforce each other with diminishing returns."""
    remaining = 1.0
    for w in weights:
        remaining *= 1.0 - max(0.0, min(w, 0.95))
    return round((1.0 - remaining) * 100)


def level_for(score: int) -> RiskLevel:
    if score >= HIGH_THRESHOLD:
        return "high"
    if score >= MEDIUM_THRESHOLD:
        return "medium"
    return "low"
