"""Deterministic message rules (English primary; limited Hindi / Telugu / Urdu keywords)."""
from __future__ import annotations

import re
from dataclasses import dataclass

FLAGS = re.I | re.U | re.S

_VERBS = r"(?:share|send|tell|give|provide|forward|read(?:\s*out)?|enter|confirm|verify|submit|reply with|type|dictate|disclose|bata(?:o|iye|en)?|batao)"
_NEG = re.compile(
    r"(do\s*n[o']?t|don't|dont|never|not\s+to|should\s+not|shouldn't|must\s+not|avoid|no\s+one|nobody|"
    r"कभी\s*नहीं|मत|ఎప్పుడూ|వద్దు|کبھی\s*نہیں|نہ)", re.I | re.U)


@dataclass(frozen=True)
class Rule:
    rule_id: str
    category: str
    label: str
    detail: str
    weight: float
    pattern: re.Pattern
    negatable: bool = False


def _r(rule_id, category, label, detail, weight, pattern, negatable=False) -> Rule:
    return Rule(rule_id, category, label, detail, weight, re.compile(pattern, FLAGS), negatable)


_OTP_NOUN = r"(?:otp|o\.t\.p|one[- ]time[- ](?:password|pin|code)|verification code|security code|6[- ]digit code|ओटीपी|ఓటీపీ|او ٹی پی)"
_SECRET_NOUN = (r"(?:password|passcode|passwd|login (?:id|details|credentials)|credentials|upi pin|atm pin|mpin|\bpin\b|cvv|cvc|"
                r"card (?:number|details)|net ?banking|internet banking|expiry date|aadhaar (?:number|otp)|pan (?:number|card details)|पासवर्ड|పాస్‌వర్డ్|پاس ورڈ)")

RULES: list[Rule] = [
    _r("msg_otp_request", "otp_theft", "Request to share an OTP / verification code",
       "Legitimate organizations never ask you to share one-time codes. Anyone who asks may be trying to take over your account or approve a payment.",
       0.70, rf"(?:{_VERBS}\b[\s\S]{{0,45}}{_OTP_NOUN})|(?:{_OTP_NOUN}[\s\S]{{0,45}}\b{_VERBS})", negatable=True),
    _r("msg_secret_request", "password_request", "Request for a password, PIN or card details",
       "Passwords, PINs, CVV and full card numbers should never be given to someone who contacts you.",
       0.65, rf"(?:{_VERBS}\b[\s\S]{{0,45}}{_SECRET_NOUN})|(?:{_SECRET_NOUN}[\s\S]{{0,30}}\b{_VERBS})", negatable=True),
    _r("msg_upi_collect", "upi_fraud", "UPI collect / 'enter PIN to receive' trick",
       "You never need to enter a UPI PIN or approve a request to RECEIVE money.",
       0.70, r"(?:(?:collect|payment|money) request[\s\S]{0,60}(?:approve|accept|enter\s+(?:your\s+)?(?:upi\s+)?pin))|"
             r"(?:enter\s+(?:your\s+)?(?:upi\s+)?pin\s+(?:to|for)\s+(?:receive|get|claim|refund))|"
             r"(?:to\s+receive\s+(?:the\s+|your\s+|a\s+)?(?:money|payment|refund|cashback)[\s\S]{0,50}\bpin\b)|"
             r"(?:scan\s+(?:this\s+)?qr(?:\s*code)?\s+to\s+(?:receive|get|claim))"),
    _r("msg_remote_access", "remote_access", "Remote-access or app-install request",
       "Scammers ask victims to install screen-sharing apps to see OTPs and control banking apps.",
       0.65, r"(?:anydesk|any\s*desk|teamviewer|team\s*viewer|quick\s*support|ultraviewer|rustdesk|airdroid|"
             r"remote\s+(?:access|support|desktop|control)|screen\s*shar(?:e|ing)|"
             r"install\s+(?:this\s+|the\s+)?(?:app|apk|software|application))", negatable=True),
    _r("msg_prize", "prize_scam", "Prize, lottery or reward claim",
       "Unexpected winnings are a classic hook for collecting fees or personal details.",
       0.45, r"(?:you(?:'ve|\s+have)?\s+(?:just\s+)?(?:won|been\s+selected)|congratulations|lucky\s+(?:draw|winner|customer|user)|"
             r"lottery|jackpot|claim\s+(?:your\s+)?(?:gift|prize|reward|cashback)|(?:prize|reward)\s+(?:money|amount)\s+of|"
             r"इनाम|लॉटरी|లాటరీ|బహుమతి|انعام|لاٹری)"),
    _r("msg_threat", "urgency_threats", "Threat of blocking, legal action or arrest",
       "Threats are used to scare people into acting without checking.",
       0.35, r"(?:(?:account|a/c|card|sim|number|service|upi|wallet)\s*(?:will\s+be|has\s+been|is|may\s+be|gets?)\s*"
             r"(?:blocked|suspended|closed|deactivated|terminated|frozen|disconnected|locked)|"
             r"legal\s+action|arrest(?:ed)?|\bfir\b|court\s+(?:case|notice)|warrant|cyber\s*crime|narcotics|"
             r"(?:case|complaint)\s+(?:has\s+been\s+)?(?:filed|registered)|penalty\s+of|"
             r"बंद|ब्लॉक|गिरफ्तार|బ్లాక్|అరెస్ట్|بلاک|گرفتار)"),
    _r("msg_urgency", "urgency_threats", "Artificial urgency",
       "Pressure to act immediately is a common social-engineering tactic.",
       0.25, r"(?:\burgent(?:ly)?\b|\bimmediately\b|right\s+away|\basap\b|act\s+now|last\s+(?:warning|chance|notice)|"
             r"within\s+(?:\d+|one|two|a\s+few)\s*(?:hours?|hrs?|minutes?|mins?)|expires?\s+(?:today|tonight|soon)|"
             r"final\s+(?:notice|reminder)|today\s+only|तुरंत|अभी|వెంటనే|ఇప్పుడే|فوری|فوراً|ابھی)"),
    _r("msg_account_warning", "banking_impersonation", "Account / KYC verification warning",
       "Fake 'verify your account' or 'KYC expired' notices are used to harvest credentials.",
       0.30, r"(?:kyc[\s\S]{0,30}(?:update|expire[sd]?|pending|incomplete|verify|suspend)|"
             r"verify\s+your\s+(?:account|identity|details|bank|card)|(?:update|confirm)\s+your\s+(?:account|details|pan|aadhaar|kyc)|"
             r"unusual\s+(?:activity|login|sign[- ]?in)|suspicious\s+(?:activity|login|transaction)|"
             r"account\s+(?:verification|suspension)|pan\s+card[\s\S]{0,20}(?:blocked|update)|"
             r"(?:needs?|requires?)\s+(?:immediate\s+)?(?:verification|re-?verification))"),
    _r("msg_payment_request", "upi_fraud", "Request for a payment, fee or deposit",
       "Unexpected requests for fees, deposits or transfers are a common way scammers extract money.",
       0.30, r"(?:(?:pay|send|transfer|deposit|remit)\b[\s\S]{0,30}(?:rs\.?|₹|inr|usd|\$|rupees|amount|fee|charges|money)|"
             r"(?:processing|registration|clearance|customs|delivery|redelivery|refundable|security|insurance|release|activation)\s+(?:fee|charge|deposit|amount)|"
             r"gift\s*cards?|bitcoin|crypto(?:currency)?|western\s+union)"),
    _r("msg_job_scam", "job_scam", "Job-offer scam pattern",
       "Easy-money job offers with fees, chat-app recruiters or daily payouts are widely reported scam patterns.",
       0.40, r"(?:work\s+from\s+home|part[- ]time\s+(?:job|work)|earn\s+(?:rs\.?|₹)?\s*\d[\d,]*\s*(?:per|/|a)\s*(?:day|hour|week)|"
             r"daily\s+(?:income|payout|salary)|data\s+entry\s+job|(?:product|video)\s+(?:review|rating)\s+task|"
             r"telegram\s+(?:group|channel)|whatsapp\s+(?:hr|recruiter)|no\s+experience\s+(?:needed|required)|"
             r"registration\s+fee\s+for\s+(?:job|interview|training)|like\s+and\s+(?:subscribe|share)\s+(?:videos?|tasks?))"),
    _r("msg_delivery_scam", "delivery_scam", "Delivery / customs fee scam pattern",
       "Fake courier notices ask for small fees or address 'confirmation' through a link.",
       0.35, r"(?:(?:parcel|package|shipment|courier|consignment|delivery)[\s\S]{0,60}(?:held|on\s+hold|could\s+not\s+be\s+delivered|"
             r"failed|undelivered|returned|incomplete\s+address|address\s+(?:is\s+)?incorrect|custom(?:s)?\s+(?:fee|duty|charge)|redeliver)|"
             r"(?:india\s+post|dhl|fedex|blue\s*dart|dtdc|delhivery|ups)[\s\S]{0,60}(?:fee|reschedule|confirm\s+(?:your\s+)?address|update\s+(?:your\s+)?address))"),
    _r("msg_secrecy", "social_engineering", "Request to keep it secret",
       "Telling you not to inform family, the bank or to stay on the call prevents you from checking.",
       0.40, r"(?:(?:do\s*n[o']?t|don't|dont|never)\s+(?:tell|inform|disclose|share\s+this\s+with)\s+(?:anyone|anybody|your\s+(?:family|bank|friends))|"
             r"keep\s+(?:this|it)\s+(?:confidential|secret|private)|do\s*n[o']?t\s+(?:disconnect|cut)\s+(?:the\s+)?call)"),
    _r("msg_family_emergency", "social_engineering", "Family-emergency money request",
       "Claims that a relative is in trouble and needs money urgently are a known social-engineering script.",
       0.35, r"(?:(?:your|a)\s+(?:son|daughter|brother|sister|mother|father|relative|friend)[\s\S]{0,50}"
             r"(?:accident|arrested|hospital|kidnap(?:ped)?|custody|in\s+trouble)|"
             r"(?:hi|hello)\s+(?:mom|mum|dad|mama|papa)[\s\S]{0,60}new\s+number)"),
    _r("msg_impersonation", "banking_impersonation", "Claims to be a bank, agency or support team",
       "Scammers impersonate banks, couriers, police and tech support. Sender names and caller IDs can be faked.",
       0.20, r"(?:(?:this\s+is|calling\s+from|message\s+from|from|on\s+behalf\s+of|official)\s+(?:the\s+)?(?:\w+\s+){0,2}"
             r"(?:sbi|hdfc|icici|axis|kotak|pnb|rbi|npci|paytm|phonepe|google\s*pay|amazon|flipkart|income\s+tax|customs|trai|cbi|"
             r"police|cyber\s+cell|customer\s+care|support\s+team|bank|microsoft|apple)|"
             r"(?:bank|customer\s+care|support)\s+(?:executive|officer|manager|team|department))"),
    _r("msg_generic_greeting", "social_engineering", "Generic greeting",
       "Mass-sent scam messages often address 'Dear customer/user' instead of your name.",
       0.12, r"(?:dear\s+(?:valued\s+)?(?:customer|user|member|account\s+holder|sir|madam))"),
    _r("msg_action_link", "phishing_link", "Prompt to click a link to verify or claim",
       "Messages that push you to tap a link to 'verify', 'unlock' or 'claim' are a common phishing format.",
       0.20, r"(?:(?:click|tap|visit|open|follow)\b[\s\S]{0,40}\b(?:to\s+(?:verify|confirm|update|unlock|secure|reactivate|claim|avoid)|link)|"
             r"(?:link|url)\s*(?:below|here|:))"),
]


def negated(text: str, start: int, end: int) -> bool:
    window = text[max(0, start - 25): end]
    return bool(_NEG.search(window))


def excerpt(text: str, start: int, end: int, pad: int = 12, max_len: int = 110) -> str:
    s = max(0, start - pad)
    e = min(len(text), end + pad)
    # snap to word boundaries so excerpts never begin or end mid-word
    while s > 0 and not text[s - 1].isspace() and not text[s].isspace() and s > start - pad - 12:
        s -= 1
    while e < len(text) and not text[e].isspace() and not text[e - 1].isspace() and e < end + pad + 12:
        e += 1
    out = re.sub(r"\s+", " ", text[s:e]).strip()
    if len(out) > max_len:
        out = out[:max_len].rstrip() + "…"
    return out
