"""URL analysis. Pure text analysis: the URL is never fetched, resolved or opened."""
from __future__ import annotations

import ipaddress
import re
import unicodedata
from urllib.parse import parse_qsl, quote, urlsplit, urlunsplit

from ..core.redaction import is_sensitive_param
from .guidance import URL_LIMITATIONS, actions_for, avoid_for, build_explanation
from .types import DetectionResult, DomainInfo, Evidence, combine_weights, level_for

MAX_URL_LENGTH = 2048

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy", "ow.ly", "shorturl.at",
    "tiny.cc", "buff.ly", "rebrand.ly", "t.ly", "bl.ink", "s.id", "v.gd", "lnkd.in", "tr.ee",
}

TWO_LEVEL_SUFFIXES = {
    "co.in", "org.in", "net.in", "gov.in", "ac.in", "nic.in", "res.in", "edu.in", "firm.in", "gen.in",
    "co.uk", "org.uk", "gov.uk", "ac.uk", "com.au", "net.au", "org.au", "com.br", "co.jp", "co.za",
    "com.sg", "com.pk", "com.bd", "com.np", "com.lk", "co.nz", "com.mx", "com.tr", "com.cn", "co.id",
}

RISKY_TLDS = {
    "zip", "mov", "xyz", "top", "click", "tk", "gq", "ml", "cf", "ga", "work", "support", "country",
    "kim", "loan", "men", "download", "cyou", "icu", "buzz", "rest", "fit", "monster", "sbs", "cfd",
}

# brand -> (match tokens, official registered domains). Conservative, heuristic list.
BRANDS: dict[str, tuple[list[str], set[str]]] = {
    "paypal": (["paypal"], {"paypal.com", "paypal.me"}),
    "google": (["google", "gmail"], {"google.com", "google.co.in", "gmail.com", "googleapis.com", "gstatic.com", "youtube.com"}),
    "amazon": (["amazon"], {"amazon.in", "amazon.com", "amazon.co.uk", "amazonaws.com", "amazon.de", "amzn.in", "amzn.to"}),
    "flipkart": (["flipkart"], {"flipkart.com", "fkrt.it"}),
    "sbi": (["sbi", "onlinesbi"], {"sbi.co.in", "onlinesbi.sbi", "onlinesbi.com", "sbicard.com", "sbi.bank.in"}),
    "hdfc": (["hdfc", "hdfcbank"], {"hdfcbank.com", "hdfc.com", "hdfcbank.net"}),
    "icici": (["icici", "icicibank"], {"icicibank.com", "icicibank.co.in", "icicidirect.com"}),
    "axis": (["axisbank"], {"axisbank.com", "axis.bank.in"}),
    "kotak": (["kotak"], {"kotak.com", "kotak.bank.in"}),
    "paytm": (["paytm"], {"paytm.com", "paytmbank.com"}),
    "phonepe": (["phonepe"], {"phonepe.com"}),
    "npci": (["npci", "bhim"], {"npci.org.in", "bhimupi.org.in"}),
    "irctc": (["irctc"], {"irctc.co.in", "irctc.com"}),
    "microsoft": (["microsoft", "outlook", "office365"], {"microsoft.com", "live.com", "office.com", "outlook.com", "microsoftonline.com"}),
    "apple": (["apple", "icloud"], {"apple.com", "icloud.com"}),
    "facebook": (["facebook"], {"facebook.com", "fb.com", "fb.me"}),
    "instagram": (["instagram"], {"instagram.com"}),
    "whatsapp": (["whatsapp"], {"whatsapp.com", "whatsapp.net", "wa.me"}),
    "netflix": (["netflix"], {"netflix.com"}),
    "incometax": (["incometax", "incometaxindia"], {"incometax.gov.in", "incometaxindia.gov.in"}),
}

CRED_WORDS = ["login", "signin", "sign-in", "verify", "verification", "secure", "update", "confirm",
              "account", "password", "credential", "authenticate", "unlock", "reactivate", "kyc"]
PAY_WORDS = ["pay", "payment", "upi", "netbanking", "bank", "wallet", "refund", "checkout", "billing",
             "invoice", "transfer", "card"]
REDIRECT_KEYS = {"redirect", "redirecturi", "redirecturl", "url", "next", "return", "returnurl",
                 "goto", "continue", "dest", "destination", "link", "target", "r", "u"}

_LEET = str.maketrans({"0": "o", "1": "l", "3": "e", "5": "s", "4": "a", "7": "t", "@": "a", "$": "s"})


class InvalidURL(ValueError):
    pass


def _levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _split_host(host: str) -> tuple[str, str, list[str]]:
    labels = host.split(".")
    if len(labels) >= 3 and ".".join(labels[-2:]) in TWO_LEVEL_SUFFIXES:
        registered = ".".join(labels[-3:])
        suffix = ".".join(labels[-2:])
        subs = labels[:-3]
    elif len(labels) >= 2:
        registered = ".".join(labels[-2:])
        suffix = labels[-1]
        subs = labels[:-2]
    else:
        registered, suffix, subs = host, "", []
    return registered, suffix, subs


def _is_ip_like(host: str) -> bool:
    try:
        ipaddress.ip_address(host.strip("[]"))
        return True
    except ValueError:
        pass
    if re.fullmatch(r"\d{8,10}", host):  # decimal-encoded IPv4
        return True
    if re.fullmatch(r"0x[0-9a-f]{1,8}", host):  # hex-encoded IPv4
        return True
    parts = host.split(".")
    if len(parts) == 4 and all(re.fullmatch(r"(0x[0-9a-f]+|0[0-7]*|\d+)", p) for p in parts):
        return any(p.startswith("0") and len(p) > 1 for p in parts)  # octal/hex dotted forms
    return False


def _mixed_script(label: str) -> bool:
    scripts = set()
    for ch in label:
        if ch.isalpha():
            try:
                name = unicodedata.name(ch)
            except ValueError:
                continue
            if name.startswith("LATIN"):
                scripts.add("LATIN")
            elif name.startswith("CYRILLIC"):
                scripts.add("CYRILLIC")
            elif name.startswith("GREEK"):
                scripts.add("GREEK")
    return len(scripts) > 1


def validate_and_parse(raw: str):
    url = (raw or "").strip()
    if not url:
        raise InvalidURL("URL is empty.")
    if len(url) > MAX_URL_LENGTH:
        raise InvalidURL(f"URL is longer than {MAX_URL_LENGTH} characters.")
    if re.search(r"[\s\x00-\x1f]", url):
        raise InvalidURL("URL contains spaces or control characters.")
    scheme_match = re.match(r"^([a-zA-Z][a-zA-Z0-9+.\-]*):", url)
    assumed = False
    if scheme_match and not re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://", url):
        # "javascript:...", "data:...", "mailto:" etc. (host:port like "example.com:8080/x" has no '//' either)
        s = scheme_match.group(1).lower()
        if s in {"javascript", "data", "vbscript", "file", "mailto", "tel", "blob", "about"}:
            raise InvalidURL(f"Unsupported or unsafe URL scheme '{s}:'. Only http and https links can be analyzed.")
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://", url):
        scheme = url.split("://", 1)[0].lower()
        if scheme not in {"http", "https"}:
            raise InvalidURL(f"Unsupported URL scheme '{scheme}'. Only http and https links can be analyzed.")
        candidate = url
    else:
        candidate = "http://" + url.lstrip("/")
        assumed = True
    try:
        parts = urlsplit(candidate)
        host = parts.hostname
        port = parts.port
    except ValueError as exc:
        raise InvalidURL(f"URL could not be parsed: {exc}") from None
    if not host:
        raise InvalidURL("URL has no host name.")
    if "." not in host and not _is_ip_like(host) and ":" not in host:
        raise InvalidURL("URL host does not look like a domain name or IP address.")
    return url, candidate, parts, host.lower(), port, assumed


def analyze_url(raw: str) -> DetectionResult:
    original, candidate, parts, host, port, assumed = validate_and_parse(raw)
    evidence: list[Evidence] = []

    def add(rule_id: str, category: str, label: str, detail: str, weight: float, excerpt: str = "") -> None:
        evidence.append(Evidence(rule_id=rule_id, category=category, label=label, detail=detail,
                                 excerpt=excerpt[:120], weight=weight, source="url"))

    is_ip = _is_ip_like(host)
    registered, suffix, subs = _split_host(host) if not is_ip else (host, "", [])
    has_userinfo = "@" in parts.netloc
    netloc_raw = parts.netloc

    # --- IP host ---
    if is_ip:
        add("url_ip_host", "phishing_link", "IP address instead of a domain name",
            "The link points to a numeric address. Legitimate services almost always use a domain name.", 0.5, host)

    # --- Shortener ---
    if registered in SHORTENERS:
        add("url_shortener", "phishing_link", "URL shortener hides the real destination",
            f"{registered} is a link-shortening service; the final destination cannot be seen from the text.", 0.35, registered)

    # --- Punycode / IDN ---
    unicode_host = None
    labels = host.split(".")
    if any(lbl.startswith("xn--") for lbl in labels):
        try:
            unicode_host = host.encode("ascii").decode("idna")
        except (UnicodeError, ValueError):
            unicode_host = None
        add("url_punycode", "phishing_link", "Punycode (internationalized) domain",
            "The domain uses punycode, which can disguise look-alike characters as normal letters.", 0.4,
            f"{host}" + (f" -> {unicode_host}" if unicode_host else ""))
        if unicode_host and any(_mixed_script(l) for l in unicode_host.split(".")):
            add("url_mixed_script", "phishing_link", "Mixed alphabets in one domain label",
                "A domain part mixes letters from different alphabets, a common homograph-attack technique.", 0.6, unicode_host)
    elif any(ord(c) > 127 for c in host):
        unicode_host = host
        add("url_unicode_host", "phishing_link", "Non-ASCII characters in the domain",
            "The domain contains non-ASCII characters that may imitate normal letters.", 0.4, host)
        if any(_mixed_script(l) for l in host.split(".")):
            add("url_mixed_script", "phishing_link", "Mixed alphabets in one domain label",
                "A domain part mixes letters from different alphabets, a common homograph-attack technique.", 0.6, host)

    # --- Misleading authority ('@') ---
    if has_userinfo:
        add("url_userinfo", "phishing_link", "Text before '@' hides the real destination",
            "Everything before '@' in the address is ignored by browsers; the real site is the part after it.", 0.5,
            netloc_raw)

    # --- Brand checks (not applicable to raw IPs) ---
    if not is_ip:
        host_tokens = set(re.split(r"[.\-]", host))
        sub_tokens = set(re.split(r"[.\-]", ".".join(subs))) if subs else set()
        reg_label = registered.split(".")[0] if registered else ""
        norm_label = reg_label.translate(_LEET).replace("rn", "m").replace("vv", "w").replace("-", "")
        flagged_brand = False
        for brand, (tokens, official) in BRANDS.items():
            if registered in official:
                continue
            if any(t in sub_tokens for t in tokens) and not flagged_brand:
                add("url_brand_subdomain", "banking_impersonation", f"'{brand}' appears as a sub-domain of another site",
                    f"The real site is {registered}, not {brand}. Attackers put a trusted name in front of their own domain.",
                    0.6, host)
                flagged_brand = True
            elif any(t in host_tokens for t in tokens) and not flagged_brand:
                add("url_brand_in_domain", "banking_impersonation", f"'{brand}' name used on an unrelated domain",
                    f"The domain {registered} is not among the official domains this tool knows for {brand}.", 0.5, registered)
                flagged_brand = True
        if not flagged_brand:
            all_names = {t for _, (tokens, _) in BRANDS.items() for t in tokens if len(t) >= 6}
            for name in all_names:
                for brand, (tokens, official) in BRANDS.items():
                    if name in tokens and registered not in official:
                        if reg_label.replace("-", "") != name and (
                            norm_label == name or (len(name) >= 6 and _levenshtein(norm_label, name) == 1)
                        ):
                            add("url_lookalike_domain", "banking_impersonation",
                                f"Domain looks like '{name}' with altered characters",
                                f"'{reg_label}' closely resembles '{name}' but is not an official {brand} domain this tool knows.",
                                0.55, registered)
                            flagged_brand = True
                            break
                if flagged_brand:
                    break

    # --- Port ---
    if port is not None and port not in (80, 443):
        add("url_unusual_port", "phishing_link", f"Unusual port {port}",
            "Normal websites rarely require a custom port number in the link.", 0.25, f":{port}")

    # --- Encoding ---
    full = candidate
    pct_count = len(re.findall(r"%[0-9a-fA-F]{2}", full))
    if "%" in host or re.search(r"%(2e|2f|40|5c)", full, re.I):
        add("url_encoded_structure", "phishing_link", "Encoded dots, slashes or '@' in the link",
            "Encoding structural characters can hide the real address from a quick glance.", 0.4,
            (re.search(r".{0,15}%(?:2e|2f|40|5c).{0,15}", full, re.I) or re.search(r".{0,15}%.{0,15}", full)).group(0))
    elif re.search(r"%25[0-9a-fA-F]{2}", full):
        add("url_double_encoding", "phishing_link", "Double-encoded characters",
            "Characters are encoded twice, a technique used to bypass filters.", 0.35, "%25..")
    elif pct_count >= 4:
        add("url_heavy_encoding", "phishing_link", "Many percent-encoded characters",
            f"The link contains {pct_count} encoded characters, which makes it hard to read.", 0.2, f"{pct_count} x %XX")

    # --- TLD / structure ---
    if suffix and suffix.split(".")[-1] in RISKY_TLDS:
        add("url_risky_tld", "phishing_link", f"Domain ending '.{suffix.split('.')[-1]}' is often abused",
            "This ending is cheap or free and appears often in scam domains (many legitimate sites use some of them too).",
            0.2, suffix)
    if not is_ip and len(labels) >= 5:
        add("url_many_subdomains", "phishing_link", "Unusually many sub-domain levels",
            "Long chains of sub-domains can push the real domain out of sight.", 0.15, host)
    if registered and registered.split(".")[0].count("-") >= 2:
        add("url_many_hyphens", "phishing_link", "Several hyphens in the domain name",
            "Domains stitched together with hyphens are common in scam sites.", 0.15, registered)

    # --- Path / params ---
    path_l = (parts.path or "").lower()
    query_pairs = parse_qsl(parts.query, keep_blank_values=True)
    query_text = " ".join(k + " " + v for k, v in query_pairs).lower()
    haystack = path_l + " " + query_text
    cred_hits = sorted({w for w in CRED_WORDS if w in haystack})
    pay_hits = sorted({w for w in PAY_WORDS if re.search(rf"(?<![a-z]){w}", haystack)})
    if cred_hits:
        add("url_credential_path", "phishing_link", "Login / verification wording in the link",
            "Words like " + ", ".join(cred_hits[:4]) + " in a link are typical of credential-harvesting pages.",
            0.3 if len(cred_hits) >= 2 else 0.15, ", ".join(cred_hits[:4]))
    if pay_hits:
        add("url_payment_path", "upi_fraud", "Payment / banking wording in the link",
            "Words like " + ", ".join(pay_hits[:4]) + " in a link may indicate a payment-collection page.",
            0.3 if len(pay_hits) >= 2 else 0.15, ", ".join(pay_hits[:4]))

    sensitive_keys = [k for k, _ in query_pairs if is_sensitive_param(k)]
    if sensitive_keys:
        add("url_sensitive_params", "password_request", "Sensitive data names in URL parameters",
            "Parameters such as " + ", ".join(sorted(set(sensitive_keys))[:4]) + " suggest credentials or tokens are being passed in the link.",
            0.45, ", ".join(sorted(set(sensitive_keys))[:4]))
    redirect_keys = [k for k, v in query_pairs
                     if k.lower().replace("_", "").replace("-", "") in REDIRECT_KEYS and re.match(r"(?i)(https?:)?//|https?%3a", v)]
    if redirect_keys:
        add("url_redirect_param", "phishing_link", "Link redirects to another address",
            "A parameter carries another web address, which can bounce you to a different site.", 0.35,
            ", ".join(sorted(set(redirect_keys))))

    if parts.scheme == "http" and not assumed:
        add("url_no_tls", "phishing_link", "Not using HTTPS",
            "The link uses plain HTTP, so data you enter is not encrypted in transit.", 0.12, "http://")
    if len(original) > 300:
        add("url_very_long", "phishing_link", "Very long link", "Extremely long links often hide their real purpose.", 0.2,
            f"{len(original)} characters")
    elif len(original) > 150:
        add("url_long", "phishing_link", "Long link", "Long links can conceal details.", 0.1, f"{len(original)} characters")

    # --- Output ---
    weights = [e.weight for e in evidence]
    score = combine_weights(weights)
    level = level_for(score)
    cats = list(dict.fromkeys(e.category for e in sorted(evidence, key=lambda e: -e.weight)))
    category = cats[0] if cats else "none"
    # normalized URL with sensitive values masked
    masked_pairs = [(k, "[REDACTED]" if is_sensitive_param(k) else v) for k, v in query_pairs]
    masked_query = "&".join(f"{quote(k, safe='')}={v if v == '[REDACTED]' else quote(v, safe='/:%')}" for k, v in masked_pairs)
    netloc_norm = host + (f":{port}" if port not in (None, 80, 443) else "")
    normalized = urlunsplit((parts.scheme.lower(), netloc_norm, parts.path or "/", masked_query, ""))
    domain = DomainInfo(
        host=host, registered_domain=registered, suffix=suffix, subdomains=subs, is_ip=is_ip, port=port,
        scheme=parts.scheme.lower(), scheme_assumed=assumed, path=parts.path or "/",
        query_keys=[k for k, _ in query_pairs], has_userinfo=has_userinfo, unicode_host=unicode_host,
    )
    limitations = list(URL_LIMITATIONS)
    if assumed:
        limitations.insert(0, "No scheme was provided, so http:// was assumed only to parse the text.")
    return DetectionResult(
        input_type="url", risk_score=score, risk_level=level, category=category, evidence=evidence,
        explanation=build_explanation("url", level, score, evidence),
        recommended_actions=actions_for(cats), things_to_avoid=avoid_for(cats), limitations=limitations,
        confidence="moderate" if len(evidence) >= 2 else "low",
        original_url=_mask_original(original), normalized_url=normalized, domain=domain,
    )


def _mask_original(url: str) -> str:
    """Mask values of sensitive query parameters in the URL text that will be stored/displayed."""
    try:
        parts = urlsplit(url if "://" in url else "http://" + url)
    except ValueError:
        return url
    if not parts.query:
        return url
    pairs = parse_qsl(parts.query, keep_blank_values=True)
    if not any(is_sensitive_param(k) for k, _ in pairs):
        return url
    masked = "&".join(f"{k}={'[REDACTED]' if is_sensitive_param(k) else v}" for k, v in pairs)
    base = url.split("?", 1)[0]
    frag = ("#" + url.split("#", 1)[1]) if "#" in url else ""
    return f"{base}?{masked}{frag}"
