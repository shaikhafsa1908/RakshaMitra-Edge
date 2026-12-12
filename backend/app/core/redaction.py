"""Sensitive-data redaction. Applied before anything is stored, logged, reported or sent to an AI model."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_OTP_WORDS = r"(?:otp|one[- ]time (?:password|pin|code)|verification code|security code|passcode|ओटीपी|ఓటీపీ|او ٹی پی|او ٹی پی)"
_OTP_RE = re.compile(rf"(?i)({_OTP_WORDS})(\s*(?:is|are|:|=|-|number)?\s*)(\d{{4,8}})(?!\d)")
_CODE_RE = re.compile(r"(?i)\b(code)(\s*(?:is|:|=|-)\s*)(\d{4,8})(?!\d)")
_PASSWORD_RE = re.compile(
    r"(?i)\b(password|passwd|pwd)(\s*(?:is|:|=)\s*)"
    r"(?!(?:expired|required|reset|incorrect|invalid|will|has|was|must|needs?|changed|updated|wrong)\b)(\S+)"
)
_CVV_RE = re.compile(r"(?i)\b(cvv2?|cvc)(\s*(?:is|:|=)?\s*)(\d{3,4})(?!\d)")
_PIN_RE = re.compile(r"(?i)\b(upi\s*pin|atm\s*pin|mpin|pin)(\s*(?:is|:|=)\s*)(\d{4,6})(?!\d)")
_CARD_RE = re.compile(r"(?<!\d)\d(?:[ -]?\d){12,18}(?!\d)")
_AADHAAR_RE = re.compile(r"(?<![\d])(?<!\d[ -])\d{4}[ -]\d{4}[ -]\d{4}(?![ -]?\d)")


@dataclass
class RedactionResult:
    text: str
    counts: dict[str, int] = field(default_factory=dict)

    @property
    def total(self) -> int:
        return sum(self.counts.values())


def luhn_valid(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    checksum = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0


def redact_with_counts(text: str) -> RedactionResult:
    counts: dict[str, int] = {}

    def bump(kind: str) -> None:
        counts[kind] = counts.get(kind, 0) + 1

    def sub_keep_label(kind: str, token: str):
        def _inner(m: re.Match) -> str:
            bump(kind)
            return f"{m.group(1)}{m.group(2)}{token}"
        return _inner

    out = text
    out = _OTP_RE.sub(sub_keep_label("otp", "[REDACTED_OTP]"), out)
    out = _CODE_RE.sub(sub_keep_label("otp", "[REDACTED_OTP]"), out)
    out = _PASSWORD_RE.sub(sub_keep_label("password", "[REDACTED_PASSWORD]"), out)
    out = _CVV_RE.sub(sub_keep_label("cvv", "[REDACTED_CVV]"), out)
    out = _PIN_RE.sub(sub_keep_label("pin", "[REDACTED_PIN]"), out)

    def card_sub(m: re.Match) -> str:
        if luhn_valid(m.group(0)):
            bump("card")
            return "[REDACTED_CARD]"
        return m.group(0)

    out = _CARD_RE.sub(card_sub, out)

    def id_sub(m: re.Match) -> str:
        bump("id_number")
        return "[REDACTED_ID_NUMBER]"

    out = _AADHAAR_RE.sub(id_sub, out)
    return RedactionResult(text=out, counts=counts)


def redact_text(text: str) -> str:
    return redact_with_counts(text).text


_SENSITIVE_PARAM_KEYS = {
    "password", "passwd", "pwd", "pin", "otp", "cvv", "card", "cardnumber", "token", "session",
    "sessionid", "sid", "ssn", "aadhaar", "secret", "key", "auth", "apikey", "api_key",
}


def is_sensitive_param(key: str) -> bool:
    return key.lower().replace("-", "").replace("_", "") in {k.replace("_", "") for k in _SENSITIVE_PARAM_KEYS}
