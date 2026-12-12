"""AI provider contract.

Design rules (enforced in code, see parse_ai_output):
  * The deterministic rules engine owns the risk score. A provider only EXPLAINS the evidence.
  * Output is validated; unknown evidence ids, extra fields (e.g. a risk score) or contradicting
    score mentions cause the whole output to be rejected and the safe template fallback is used.
"""
from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class ProviderError(Exception):
    """Inference failed or produced invalid output."""


class ProviderUnavailable(ProviderError):
    """Provider is not configured / runtime or model not present."""


class EvidenceItem(BaseModel):
    rule_id: str
    label: str
    detail: str
    excerpt: str = ""


class ExplainInput(BaseModel):
    input_type: str
    risk_score: int
    risk_level: str
    category: str
    evidence: list[EvidenceItem]
    language: str = "en"
    masked_text: str = ""  # already redacted; treated as untrusted data


class EvidenceNote(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rule_id: str
    note: str = Field(max_length=400)


class AIExplanation(BaseModel):
    """Strictly validated model output. No score fields are permitted."""
    model_config = ConfigDict(extra="forbid")
    summary: str = Field(min_length=1, max_length=600)
    plain_explanation: str = Field(min_length=1, max_length=1500)
    evidence_notes: list[EvidenceNote] = Field(default_factory=list, max_length=20)


class ProviderStatus(BaseModel):
    name: str
    kind: str  # template | local-transformers | qualcomm
    configured: bool
    available: bool
    state: str  # human-readable honest state
    reason: str = ""
    ai_model_in_use: bool
    model_name: str | None = None
    model_loaded: bool = False
    runtime: str | None = None
    processing_location: str  # "on this device" | "none"
    cloud_processing: bool = False
    last_latency_ms: float | None = None
    latency_note: str = "Not measured"
    details: dict[str, Any] = Field(default_factory=dict)


class AIProvider(ABC):
    name: str = "base"

    @property
    def last_latency_ms(self) -> float | None:
        """Latency of the most recent real inference, or None if none has run."""
        return getattr(self, "_last_latency", None)

    @abstractmethod
    def status(self) -> ProviderStatus: ...

    @abstractmethod
    def explain(self, data: ExplainInput) -> AIExplanation:
        """Return a validated explanation or raise ProviderError / ProviderUnavailable."""

    def answer(self, question: str, language: str, context: str) -> str | None:
        """Optional free-form assistant answer grounded in `context`. None = not supported."""
        return None


_JSON_RE = re.compile(r"\{[\s\S]*\}")
_SCORE_MENTION = re.compile(r"(?i)(?:risk\s*score|score)\D{0,12}(\d{1,3})|(\d{1,3})\s*/\s*100")


def parse_ai_output(raw: str | dict, allowed_rule_ids: set[str], true_score: int) -> AIExplanation:
    """Validate raw model output. Raises ProviderError on any violation."""
    if isinstance(raw, str):
        match = _JSON_RE.search(raw)
        if not match:
            raise ProviderError("Model output contained no JSON object.")
        try:
            data = json.loads(match.group(0))
        except json.JSONDecodeError as exc:
            raise ProviderError(f"Model output was not valid JSON: {exc.msg}") from None
    else:
        data = raw
    try:
        result = AIExplanation.model_validate(data)
    except ValidationError as exc:
        raise ProviderError(f"Model output failed schema validation ({exc.error_count()} problem(s)).") from None
    unknown = {n.rule_id for n in result.evidence_notes} - allowed_rule_ids
    if unknown:
        raise ProviderError("Model referenced evidence that was not detected: " + ", ".join(sorted(unknown)))
    text = " ".join([result.summary, result.plain_explanation] + [n.note for n in result.evidence_notes])
    for m in _SCORE_MENTION.finditer(text):
        mentioned = int(m.group(1) or m.group(2))
        if mentioned != true_score:
            raise ProviderError("Model output stated a risk score that differs from the rules-engine score.")
    return result
