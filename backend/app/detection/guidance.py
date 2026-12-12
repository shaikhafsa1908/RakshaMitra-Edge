"""Deterministic guidance text: recommended actions, things to avoid, limitations, explanations."""
from __future__ import annotations

from .types import Evidence, RiskLevel

CATEGORY_LABELS = {
    "otp_theft": "OTP / verification code theft",
    "password_request": "Password or card-detail request",
    "upi_fraud": "UPI / payment fraud",
    "banking_impersonation": "Banking or authority impersonation",
    "remote_access": "Remote-access / fake support",
    "urgency_threats": "Urgency and threats",
    "prize_scam": "Prize or lottery scam",
    "job_scam": "Job scam",
    "delivery_scam": "Delivery scam",
    "social_engineering": "Social engineering",
    "phishing_link": "Suspicious link / phishing",
    "none": "No strong warning signs",
}

_ACTIONS = {
    "otp_theft": [
        "Do not share the code with anyone, even if they say they are from your bank or a company.",
        "If you already shared an OTP, contact your bank immediately using the number on your card or official app.",
    ],
    "password_request": [
        "Never type your password, PIN or card details into a message reply or a link you did not open yourself.",
        "If you shared credentials, change the password right away and enable two-step verification.",
    ],
    "upi_fraud": [
        "Remember: you never need to enter a UPI PIN to RECEIVE money.",
        "Decline unexpected payment or collect requests and check your bank app directly.",
    ],
    "banking_impersonation": [
        "Contact the organization using the phone number or website printed on your card, statement or official app.",
        "Banks and government agencies do not ask for sensitive details over SMS, chat or unexpected calls.",
    ],
    "remote_access": [
        "Do not install remote-access apps (such as screen-sharing tools) at the request of someone who contacted you.",
        "If you installed one, uninstall it, disconnect from the internet, and contact your bank.",
    ],
    "urgency_threats": [
        "Pause. Scammers create pressure so you act before thinking. Genuine organizations allow time to verify.",
        "Verify the claim through an official channel you look up yourself.",
    ],
    "prize_scam": [
        "You cannot win a lottery you did not enter. Do not pay fees to claim a prize.",
        "Do not click the claim link; delete the message.",
    ],
    "job_scam": [
        "Genuine employers do not ask for registration or training fees before hiring.",
        "Check the company on its official website and through independent reviews before sharing documents.",
    ],
    "delivery_scam": [
        "Check the delivery status in the official courier or shopping app, not through the link in the message.",
        "Do not pay small 'redelivery' or 'customs' fees through unfamiliar links.",
    ],
    "social_engineering": [
        "Talk to a trusted person before acting, especially if you are asked to keep it secret.",
        "Verify the person's identity by calling them on a number you already know.",
    ],
    "phishing_link": [
        "Do not open the link. If you need to check the service, type its address yourself or use its official app.",
        "Never enter passwords or payment details on a page you reached through an unexpected link.",
    ],
    "none": [
        "If something still feels wrong, verify with the sender through an official channel you look up yourself.",
    ],
}

_AVOID = {
    "otp_theft": ["Do not read out, forward or type an OTP for anyone who contacted you."],
    "password_request": ["Do not share passwords, PINs, CVV or full card numbers."],
    "upi_fraud": ["Do not approve unexpected collect requests or scan QR codes to 'receive' money."],
    "banking_impersonation": ["Do not trust caller ID or sender names alone; they can be faked."],
    "remote_access": ["Do not install screen-sharing or remote-control apps for a caller."],
    "urgency_threats": ["Do not act under time pressure or threats."],
    "prize_scam": ["Do not pay any 'processing' or 'claim' fee."],
    "job_scam": ["Do not pay fees or share Aadhaar/PAN/bank details before verifying the employer."],
    "delivery_scam": ["Do not pay fees via links received in messages."],
    "social_engineering": ["Do not keep the interaction secret from family or your bank."],
    "phishing_link": ["Do not tap, open or forward the link."],
    "none": ["Do not treat a low score as a guarantee of safety."],
}

GENERIC_AVOID = ["Do not reply to the sender with personal or financial information."]

MESSAGE_LIMITATIONS = [
    "This is a rule-based screening aid. It cannot confirm whether a message is genuine or fraudulent.",
    "A low score does not mean the message is safe; new scam wording may not be recognized.",
    "Detection is strongest for English; Hindi, Telugu and Urdu keyword coverage is limited.",
    "No sender verification, number lookup or threat-intelligence check was performed.",
]

URL_LIMITATIONS = [
    "The link was NOT opened or contacted. Analysis is based only on the text of the URL.",
    "No threat-intelligence or reputation lookup was performed, so a domain is never labeled malicious or safe.",
    "Brand-lookalike checks use a small built-in list of well-known brands and are heuristic.",
    "Domain parsing uses a simplified suffix list and may mis-split uncommon domain endings.",
]


def actions_for(categories: list[str]) -> list[str]:
    seen: list[str] = []
    for c in categories or ["none"]:
        for a in _ACTIONS.get(c, []):
            if a not in seen:
                seen.append(a)
    return seen[:6]


def avoid_for(categories: list[str]) -> list[str]:
    seen: list[str] = []
    for c in categories or ["none"]:
        for a in _AVOID.get(c, []):
            if a not in seen:
                seen.append(a)
    for a in GENERIC_AVOID:
        if a not in seen:
            seen.append(a)
    return seen[:6]


def build_explanation(kind: str, level: RiskLevel, score: int, evidence: list[Evidence]) -> str:
    noun = "message" if kind == "message" else "link"
    if not evidence:
        return (
            f"The rules found no strong warning signs in this {noun} (score {score}/100). "
            "That does not guarantee it is safe, so stay cautious if anything feels unusual."
        )
    labels = ", ".join(dict.fromkeys(e.label.lower() for e in evidence[:4]))
    more = f" and {len(evidence) - 4} more" if len(evidence) > 4 else ""
    level_text = {
        "high": "shows several patterns commonly associated with scams",
        "medium": "shows some patterns that are sometimes associated with scams",
        "low": "shows only weak signals",
    }[level]
    return (
        f"This {noun} {level_text} (score {score}/100, {level} risk). "
        f"Signals found: {labels}{more}. "
        "This is a heuristic assessment, not proof of fraud; verify through an official channel."
    )
