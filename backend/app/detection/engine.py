"""Detection engine entry points. Scores come ONLY from deterministic rules."""
from __future__ import annotations

import re

from ..core.redaction import redact_text, redact_with_counts
from .guidance import MESSAGE_LIMITATIONS, actions_for, avoid_for, build_explanation
from .message_rules import RULES, excerpt, negated
from .types import DetectionResult, Evidence, combine_weights, level_for
from .url_rules import InvalidURL, analyze_url

URL_IN_TEXT = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>\"'）)]+|\b(?:[a-z0-9\-]+\.)+(?:com|in|net|org|xyz|top|click|info|co|me|link|site|online|support|zip|tk|ml|ga|cf|gq|ly|gl|is|cc|app)(?:/[^\s<>\"']*)?")
MAX_LINKED_URLS = 5
LINK_WEIGHT_SCALE = 0.7


def analyze_message(text: str) -> DetectionResult:
    original = text or ""
    redaction = redact_with_counts(original)
    evidence: list[Evidence] = []
    seen_rules: set[str] = set()

    for rule in RULES:
        if rule.rule_id in seen_rules:
            continue
        for m in rule.pattern.finditer(original):
            if rule.negatable and negated(original, m.start(), m.end()):
                continue
            evidence.append(Evidence(
                rule_id=rule.rule_id, category=rule.category, label=rule.label, detail=rule.detail,
                excerpt=redact_text(excerpt(original, m.start(), m.end())), weight=rule.weight, source="message",
            ))
            seen_rules.add(rule.rule_id)
            break

    linked: list[dict] = []
    urls = []
    for m in URL_IN_TEXT.finditer(original):
        u = m.group(0).rstrip(".,;:!?")
        if u not in urls:
            urls.append(u)
    for u in urls[:MAX_LINKED_URLS]:
        try:
            res = analyze_url(u)
        except InvalidURL:
            continue
        linked.append({"url": res.original_url, "risk_score": res.risk_score, "risk_level": res.risk_level,
                       "signals": [e.label for e in res.evidence]})
        for e in res.evidence:
            key = f"{e.rule_id}"
            if key in seen_rules:
                continue
            seen_rules.add(key)
            evidence.append(e.model_copy(update={"weight": round(e.weight * LINK_WEIGHT_SCALE, 3),
                                                 "detail": f"(link in message) {e.detail}"}))

    evidence.sort(key=lambda e: -e.weight)
    score = combine_weights([e.weight for e in evidence])
    level = level_for(score)
    cats = list(dict.fromkeys(e.category for e in evidence))
    category = cats[0] if cats else "none"
    stripped = original.strip()
    distinct_rules = len({e.rule_id for e in evidence})
    confidence = "moderate" if distinct_rules >= 2 and len(stripped) >= 30 else "low"
    limitations = list(MESSAGE_LIMITATIONS)
    if len(stripped) < 30:
        limitations.insert(0, "The text is very short, so there is little context to assess.")
    return DetectionResult(
        input_type="message", risk_score=score, risk_level=level, category=category, evidence=evidence,
        explanation=build_explanation("message", level, score, evidence),
        recommended_actions=actions_for(cats), things_to_avoid=avoid_for(cats), limitations=limitations,
        confidence=confidence, redaction_counts=redaction.counts, linked_urls=linked,
    )
