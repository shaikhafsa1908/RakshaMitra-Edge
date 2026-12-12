import socket

import pytest

from app.detection import InvalidURL, analyze_url


def ids(r):
    return {e.rule_id for e in r.evidence}


def test_official_domain_has_no_signals():
    r = analyze_url("https://www.google.com/")
    assert r.risk_score == 0 and r.evidence == [] and r.domain.registered_domain == "google.com"


def test_ip_address_host():
    r = analyze_url("http://192.0.2.15/login")
    assert "url_ip_host" in ids(r) and r.domain.is_ip


def test_decimal_encoded_ip_host():
    assert "url_ip_host" in ids(analyze_url("http://3232235777/pay"))


def test_unusual_port():
    assert "url_unusual_port" in ids(analyze_url("https://example.com:8443/"))


def test_url_shortener():
    assert "url_shortener" in ids(analyze_url("https://bit.ly/3abc"))


def test_punycode_and_mixed_script_homograph():
    r = analyze_url("http://xn--pypal-4ve.com/login")
    assert "url_punycode" in ids(r) and "url_mixed_script" in ids(r)


def test_lookalike_domain_leet_substitution():
    r = analyze_url("http://paypa1.com/login")
    assert "url_lookalike_domain" in ids(r) and r.risk_level == "high"


def test_brand_used_as_subdomain_of_other_site():
    r = analyze_url("https://paypal.com.account-verify.xyz/secure")
    assert "url_brand_subdomain" in ids(r) and r.domain.registered_domain == "account-verify.xyz"


def test_brand_name_on_unrelated_domain():
    assert "url_brand_in_domain" in ids(analyze_url("https://sbi-kyc-update.xyz/"))


def test_userinfo_trick():
    r = analyze_url("http://secure.bank.com@evil.example.net/")
    assert "url_userinfo" in ids(r) and r.domain.host == "evil.example.net"


def test_encoded_structural_characters():
    assert "url_encoded_structure" in ids(analyze_url("http://example.com/%2e%2e/%40admin"))


def test_credential_and_payment_wording():
    r = analyze_url("https://example.com/secure/login/verify/netbanking/pay")
    assert {"url_credential_path", "url_payment_path"} <= ids(r)


def test_sensitive_params_are_flagged_and_masked_in_output():
    r = analyze_url("https://example.com/a?password=abc123&page=2")
    assert "url_sensitive_params" in ids(r)
    assert "abc123" not in r.normalized_url and "abc123" not in r.original_url


def test_redirect_parameter():
    assert "url_redirect_param" in ids(analyze_url("https://example.com/go?redirect=http://evil.example.net"))


def test_scheme_less_url_is_assumed_http_and_noted():
    r = analyze_url("example.com/login")
    assert r.domain.scheme_assumed and "No scheme was provided" in r.limitations[0]


def test_registered_domain_for_two_level_suffix():
    r = analyze_url("https://a.b.example.co.in/")
    assert r.domain.registered_domain == "example.co.in" and r.domain.subdomains == ["a", "b"]


def test_fragment_removed_in_normalized_url():
    assert "#" not in analyze_url("https://example.com/p#frag").normalized_url


@pytest.mark.parametrize("bad", ["", "   ", "javascript:alert(1)", "data:text/html,hi", "file:///etc/passwd",
                                 "ftp://example.com/x", "http://", "not a url", "http://exa mple.com",
                                 "http://" + "a" * 2100 + ".com"])
def test_invalid_or_unsafe_urls_are_rejected(bad):
    with pytest.raises(InvalidURL):
        analyze_url(bad)


def test_analysis_never_touches_the_network(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("network access attempted")
    monkeypatch.setattr(socket, "getaddrinfo", boom)
    monkeypatch.setattr(socket.socket, "connect", boom)
    r = analyze_url("http://paypa1.com/login")
    assert r.risk_score > 0


def test_limitations_state_link_not_opened_and_no_reputation_lookup():
    text = " ".join(analyze_url("http://example.com").limitations).lower()
    assert "not opened" in text and "no threat-intelligence" in text
