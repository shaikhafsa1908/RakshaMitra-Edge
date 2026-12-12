import json
import urllib.error

import pytest

from app.core.config import Settings
from app.providers import registry
from app.providers.base import (ExplainInput, EvidenceItem, ProviderError, ProviderUnavailable, parse_ai_output)
from app.providers.mock import MockProvider
from app.providers.qualcomm import QualcommProvider, is_loopback_url
from app.providers.transformers_provider import TransformersProvider


def sample_input(score=80, lang="en"):
    return ExplainInput(input_type="message", risk_score=score, risk_level="high", category="otp_theft", language=lang,
                        masked_text="Share your OTP [REDACTED_OTP]",
                        evidence=[EvidenceItem(rule_id="msg_otp_request", label="OTP request", detail="d", excerpt="e")])


GOOD = {"summary": "Looks risky.", "plain_explanation": "It asks for an OTP.",
        "evidence_notes": [{"rule_id": "msg_otp_request", "note": "Asks for an OTP."}]}


# ------------------------------------------------------------------ output validation
def test_valid_ai_output_is_accepted():
    r = parse_ai_output(json.dumps(GOOD), {"msg_otp_request"}, 80)
    assert r.summary == "Looks risky."


def test_json_wrapped_in_prose_is_extracted():
    assert parse_ai_output("Sure! " + json.dumps(GOOD) + " Hope this helps", {"msg_otp_request"}, 80)


def test_non_json_output_rejected():
    with pytest.raises(ProviderError):
        parse_ai_output("I think this is a scam.", {"msg_otp_request"}, 80)


def test_invented_evidence_is_rejected():
    bad = {**GOOD, "evidence_notes": [{"rule_id": "made_up_rule", "note": "x"}]}
    with pytest.raises(ProviderError, match="not detected"):
        parse_ai_output(bad, {"msg_otp_request"}, 80)


def test_model_cannot_add_or_override_risk_score_field():
    with pytest.raises(ProviderError):
        parse_ai_output({**GOOD, "risk_score": 5}, {"msg_otp_request"}, 80)


def test_model_stating_a_different_score_is_rejected():
    bad = {**GOOD, "summary": "Risk score is 12/100 so it is fine."}
    with pytest.raises(ProviderError, match="differs"):
        parse_ai_output(bad, {"msg_otp_request"}, 80)


def test_model_restating_the_true_score_is_allowed():
    ok = {**GOOD, "summary": "The rules scored this 80/100."}
    assert parse_ai_output(ok, {"msg_otp_request"}, 80)


# ------------------------------------------------------------------ mock
def test_mock_provider_is_honest_about_running_no_model():
    s = MockProvider().status()
    assert s.ai_model_in_use is False and s.model_loaded is False and s.last_latency_ms is None


@pytest.mark.parametrize("lang", ["en", "hi", "te", "ur"])
def test_mock_explanations_per_language(lang):
    r = MockProvider().explain(sample_input(lang=lang))
    assert "80" in r.summary and r.evidence_notes[0].rule_id == "msg_otp_request"


# ------------------------------------------------------------------ transformers provider
def make_settings(**kw):
    return Settings(_env_file=None, **kw)


def test_transformers_reports_not_available_without_packages():
    import importlib.util
    if importlib.util.find_spec("torch") and importlib.util.find_spec("transformers"):
        pytest.skip("torch/transformers installed; unavailable-state not applicable")
    s = TransformersProvider(make_settings()).status()
    assert s.available is False and s.state == "Not available" and "Missing Python packages" in s.reason
    assert s.model_loaded is False and s.latency_note == "Not tested"


def test_transformers_explain_with_injected_generator_parses_and_measures_latency():
    p = TransformersProvider(make_settings(), generator=lambda m, n: json.dumps(GOOD))
    r = p.explain(sample_input())
    assert r.plain_explanation and p.last_latency_ms is not None


def test_transformers_unavailable_raises_provider_unavailable():
    import importlib.util
    if importlib.util.find_spec("torch"):
        pytest.skip("torch installed")
    with pytest.raises(ProviderUnavailable):
        TransformersProvider(make_settings()).explain(sample_input())


# ------------------------------------------------------------------ qualcomm provider
class FakeResp:
    def __init__(self, payload):
        self._p = json.dumps(payload).encode()

    def read(self):
        return self._p

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_loopback_guard():
    assert is_loopback_url("http://127.0.0.1:18181/v1") and is_loopback_url("http://localhost:1/v1")
    assert not is_loopback_url("https://api.example.com/v1") and not is_loopback_url("http://192.168.1.5/v1")
    assert not is_loopback_url("http://127.0.0.1.evil.com/v1")


def test_qualcomm_refuses_remote_url_without_any_request():
    calls = []
    p = QualcommProvider(make_settings(qualcomm_geniex_url="https://api.example.com/v1"),
                         opener=lambda *a, **k: calls.append(a))
    s = p.status()
    assert s.available is False and "loopback" in s.reason and calls == []
    with pytest.raises(ProviderUnavailable):
        p.explain(sample_input())
    assert calls == []


def test_qualcomm_server_down_is_reported_not_available():
    def opener(*a, **k):
        raise urllib.error.URLError("refused")
    s = QualcommProvider(make_settings(), opener=opener).status()
    assert s.available is False and "not reachable" in s.reason
    assert s.details["npu_execution"].startswith("Not verified")


def test_qualcomm_status_never_claims_npu_even_when_server_is_up():
    p = QualcommProvider(make_settings(), opener=lambda *a, **k: FakeResp({"data": [{"id": "ai-hub-models/Qwen3-4B-Instruct-2507"}]}))
    s = p.status()
    assert s.available and s.model_loaded
    assert "NPU execution not verified" in s.state and s.details["benchmark"] == "Not measured"


def test_qualcomm_explain_parses_chat_completion_and_strips_think_blocks():
    content = "<think>hmm</think>" + json.dumps(GOOD)
    p = QualcommProvider(make_settings(), opener=lambda *a, **k: FakeResp({"choices": [{"message": {"content": content}}]}))
    r = p.explain(sample_input())
    assert r.summary == "Looks risky." and p.last_latency_ms is not None


def test_qualcomm_malformed_response_raises_provider_error():
    p = QualcommProvider(make_settings(), opener=lambda *a, **k: FakeResp({"unexpected": True}))
    with pytest.raises(ProviderError):
        p.explain(sample_input())


# ------------------------------------------------------------------ registry fallback
def test_fallback_to_template_when_provider_unavailable():
    s = make_settings(ai_provider="qualcomm")
    registry.set_provider("qualcomm", QualcommProvider(s, opener=lambda *a, **k: (_ for _ in ()).throw(urllib.error.URLError("x"))))
    ai, meta = registry.explain_with_fallback(sample_input(), s)
    assert meta.fallback_used and meta.provider_used == "mock" and meta.provider_requested == "qualcomm"
    assert meta.ai_generated is False and meta.latency_ms is None and ai.summary


def test_fallback_when_model_output_violates_rules():
    s = make_settings(ai_provider="transformers")
    bad = json.dumps({**GOOD, "summary": "Score 3/100, totally fine"})
    registry.set_provider("transformers", TransformersProvider(s, generator=lambda m, n: bad))
    ai, meta = registry.explain_with_fallback(sample_input(), s)
    assert meta.fallback_used and meta.ai_generated is False and "differs" in meta.fallback_reason


def test_successful_provider_marks_result_ai_generated():
    s = make_settings(ai_provider="transformers")
    registry.set_provider("transformers", TransformersProvider(s, generator=lambda m, n: json.dumps(GOOD)))
    ai, meta = registry.explain_with_fallback(sample_input(), s)
    assert meta.ai_generated and not meta.fallback_used and meta.provider_used == "transformers"


def test_unknown_provider_name_degrades_to_mock():
    ai, meta = registry.explain_with_fallback(sample_input(), make_settings(ai_provider="nonsense"))
    assert meta.provider_used == "mock" and not meta.fallback_used


def test_ai_cannot_change_stored_risk_score_end_to_end(client, monkeypatch):
    from app.core import config
    s = config.get_settings()
    monkeypatch.setattr(s, "ai_provider", "transformers")
    liar = json.dumps({**GOOD, "summary": "Risk score is 1/100."})
    registry.set_provider("transformers", TransformersProvider(s, generator=lambda m, n: liar))
    j = client.post("/api/analyze/message", json={"text": "Share your OTP immediately"}).json()
    assert j["risk_score"] >= 65 and j["ai"]["fallback_used"] is True and j["ai"]["generated_by_model"] is False


def test_valid_ai_explanation_is_stored_and_labeled_end_to_end(client, monkeypatch):
    from app.core import config
    s = config.get_settings()
    monkeypatch.setattr(s, "ai_provider", "transformers")
    registry.set_provider("transformers", TransformersProvider(s, generator=lambda m, n: json.dumps(GOOD)))
    j = client.post("/api/analyze/message", json={"text": "Share your OTP immediately"}).json()
    assert j["ai"]["generated_by_model"] is True and j["ai"]["summary"] == "Looks risky."
    assert j["processing"]["latency_ms"] is not None


def test_prompt_contains_only_masked_text_and_untrusted_marker():
    from app.providers.prompt import build_explain_messages
    msgs = build_explain_messages(sample_input())
    joined = json.dumps(msgs)
    assert "untrusted" in joined and "482913" not in joined and "[REDACTED_OTP]" in joined
