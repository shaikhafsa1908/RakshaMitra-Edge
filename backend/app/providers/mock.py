"""Mock provider: deterministic template explanations. Runs NO AI model and says so."""
from __future__ import annotations

from ..services.i18n import EVIDENCE_HEADING, FOOTER, SUMMARY, lang_or_default
from .base import AIExplanation, AIProvider, EvidenceNote, ExplainInput, ProviderStatus


class MockProvider(AIProvider):
    name = "mock"

    def status(self) -> ProviderStatus:
        return ProviderStatus(
            name=self.name, kind="template", configured=True, available=True,
            state="Active - template explanations (no AI model is running)",
            ai_model_in_use=False, model_name=None, model_loaded=False, runtime="Python (no model)",
            processing_location="on this device", cloud_processing=False,
            latency_note="Not applicable (no model inference)",
        )

    def explain(self, data: ExplainInput) -> AIExplanation:
        lang = lang_or_default(data.language)
        summary = SUMMARY[data.risk_level][lang].format(score=data.risk_score)
        if data.evidence:
            labels = "; ".join(dict.fromkeys(e.label for e in data.evidence[:5]))
            body = f"{EVIDENCE_HEADING[lang]}: {labels}. {FOOTER[lang]}"
        else:
            body = FOOTER[lang]
        notes = [EvidenceNote(rule_id=e.rule_id, note=e.detail[:400]) for e in data.evidence[:8]]
        return AIExplanation(summary=summary, plain_explanation=body[:1500], evidence_notes=notes)
