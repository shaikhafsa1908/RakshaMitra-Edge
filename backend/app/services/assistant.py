"""Multilingual safety assistant. Uses a local model when available, otherwise a labeled knowledge base."""
from __future__ import annotations

from ..db.models import Analysis
from ..providers.base import ProviderError
from ..providers.registry import get_provider
from ..core.config import get_settings
from .i18n import EVIDENCE_HEADING, FOOTER, KB, SUMMARY, lang_or_default, route_topic

CATEGORY_TOPIC = {
    "otp_theft": "otp", "password_request": "after", "upi_fraud": "upi", "banking_impersonation": "kyc",
    "remote_access": "remote", "job_scam": "job", "delivery_scam": "delivery", "phishing_link": "phishing",
}


def answer_question(question: str, language: str = "en", analysis: Analysis | None = None) -> dict:
    lang = lang_or_default(language)
    if analysis is not None:
        topic = CATEGORY_TOPIC.get(analysis.category, "general")
        labels = "; ".join(dict.fromkeys(e["label"] for e in analysis.evidence[:5]))
        head = SUMMARY[analysis.risk_level][lang].format(score=analysis.risk_score)
        parts = [head]
        if labels:
            parts.append(f"{EVIDENCE_HEADING[lang]}: {labels}.")
        parts.append(KB[topic][lang])
        parts.append(FOOTER[lang])
        kb_text = "\n\n".join(parts)
        context = "\n".join([f"Risk score {analysis.risk_score}/100 ({analysis.risk_level}).", f"Signals: {labels}.", KB[topic]["en"]])
    else:
        topic = route_topic(question)
        kb_text = KB[topic][lang]
        context = KB[topic]["en"]

    requested = get_settings().ai_provider
    if requested != "mock":
        provider = get_provider(requested)
        try:
            text = provider.answer(question or "Explain this analysis.", lang, context)
            if text:
                return {"answer": text, "language": lang, "topic": topic, "source": "ai", "ai_generated": True,
                        "provider_used": requested, "fallback_reason": "",
                        "label": f"AI-generated answer via '{requested}' provider on this device, grounded in the safety knowledge base."}
        except ProviderError as exc:
            return {"answer": kb_text, "language": lang, "topic": topic, "source": "knowledge_base",
                    "ai_generated": False, "provider_used": "mock", "fallback_reason": str(exc)[:200],
                    "label": f"Knowledge-base answer - the '{requested}' provider was unavailable, so no AI model was used."}
    return {"answer": kb_text, "language": lang, "topic": topic, "source": "knowledge_base", "ai_generated": False,
            "provider_used": "mock", "fallback_reason": "",
            "label": "Knowledge-base answer - no AI model was used."}
