import io

import pytest
from PIL import Image, ImageDraw

from conftest import HAS_TESSERACT


def png_bytes(text="Your account will be blocked. Share your OTP immediately", size=(900, 200)):
    img = Image.new("RGB", size, "white")
    ImageDraw.Draw(img).text((20, 60), text, fill="black")
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


# ------------------------------------------------------------------ health / status
def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_system_status_is_honest_about_qualcomm(client):
    j = client.get("/api/system/status").json()
    stages = {s["stage"]: s for s in j["qualcomm_stages"]}
    assert stages["NPU execution verified"]["state"] == "pending"
    assert stages["Benchmark measured"]["state"] == "not_measured"
    assert j["active_provider"] == "mock"
    mock = next(p for p in j["providers"] if p["name"] == "mock")
    assert mock["ai_model_in_use"] is False and mock["last_latency_ms"] is None


def test_privacy_status_reports_no_cloud_and_counts(client):
    client.post("/api/analyze/message", json={"text": "Share your OTP now"})
    j = client.get("/api/privacy/status").json()
    assert j["cloud_processing"] is False and j["content_leaves_device"] is False
    assert j["stored_analysis_count"] == 1 and j["ai_model_in_use"] is False


# ------------------------------------------------------------------ message analysis
def test_message_analysis_response_shape(client):
    r = client.post("/api/analyze/message", json={"text": "Share your OTP immediately or account blocked"})
    j = r.json()
    assert r.status_code == 200
    for key in ("id", "risk_score", "risk_level", "evidence", "explanation", "recommended_actions",
                "things_to_avoid", "limitations", "ai", "processing"):
        assert key in j
    assert j["ai"]["generated_by_model"] is False and "no AI model" in j["ai"]["label"]
    assert j["processing"]["cloud"] is False and j["processing"]["latency_ms"] is None


def test_stored_content_is_masked(client):
    j = client.post("/api/analyze/message", json={"text": "Share your OTP 482913 and cvv 123 now"}).json()
    assert "482913" not in j["content_masked"] and "cvv 123" not in j["content_masked"].lower().replace("[redacted_cvv]", "")
    stored = client.get(f"/api/history/{j['id']}").json()
    assert "482913" not in str(stored)


@pytest.mark.parametrize("lang", ["hi", "te", "ur"])
def test_template_summary_follows_requested_language(client, lang):
    j = client.post("/api/analyze/message", json={"text": "Share your OTP now", "language": lang}).json()
    assert j["language"] == lang and j["ai"]["summary"].isascii() is False


def test_invalid_message_requests(client):
    assert client.post("/api/analyze/message", json={}).status_code == 422
    assert client.post("/api/analyze/message", json={"text": ""}).status_code == 422
    assert client.post("/api/analyze/message", json={"text": "hi", "language": "xx"}).status_code == 422
    r = client.post("/api/analyze/message", json={"text": "   "})
    assert r.status_code == 422 and r.json()["error"]["code"] == "invalid_input"


def test_overlong_message_rejected(client, settings):
    r = client.post("/api/analyze/message", json={"text": "a" * (settings.max_text_chars + 1)})
    assert r.status_code == 422


def test_validation_error_does_not_echo_submitted_value(client):
    secret = "SuperSecretValue987"
    r = client.post("/api/analyze/message", json={"text": secret, "language": secret})
    assert r.status_code == 422 and secret not in r.text


# ------------------------------------------------------------------ url analysis
def test_url_analysis(client):
    r = client.post("/api/analyze/url", json={"url": "http://paypa1.com/login?password=abc123"})
    j = r.json()
    assert r.status_code == 200 and j["risk_level"] == "high"
    assert j["extra"]["link_opened"] is False and j["extra"]["reputation_lookup"] == "not performed"
    assert "abc123" not in str(j)


def test_unsafe_url_scheme_rejected(client):
    r = client.post("/api/analyze/url", json={"url": "javascript:alert(1)"})
    assert r.status_code == 422 and r.json()["error"]["code"] == "invalid_url"


# ------------------------------------------------------------------ screenshot
@pytest.mark.skipif(not HAS_TESSERACT, reason="Tesseract not installed")
def test_screenshot_analysis_with_ocr(client):
    r = client.post("/api/analyze/screenshot", files={"file": ("s.png", png_bytes(), "image/png")})
    j = r.json()
    assert r.status_code == 200 and j["input_type"] == "screenshot"
    assert j["extra"]["extraction"]["engine"].startswith("Tesseract")
    assert j["risk_score"] > 0


def test_screenshot_ocr_unavailable_falls_back_gracefully(client, monkeypatch):
    from app.api import routes
    from app.services.ocr import OcrUnavailable

    def boom(img):
        raise OcrUnavailable("Tesseract OCR is not installed or not on PATH. Paste the text manually instead.")
    monkeypatch.setattr(routes, "extract_text", boom)
    r = client.post("/api/analyze/screenshot", files={"file": ("s.png", png_bytes(), "image/png")})
    assert r.status_code == 503 and r.json()["error"]["code"] == "ocr_unavailable"


def test_screenshot_rejects_non_image_even_with_image_extension(client):
    r = client.post("/api/analyze/screenshot", files={"file": ("s.png", b"<html>not an image</html>", "image/png")})
    assert r.status_code == 415 and r.json()["error"]["code"] == "invalid_image"


def test_screenshot_rejects_unsupported_image_format(client):
    buf = io.BytesIO()
    Image.new("RGB", (20, 20)).save(buf, "GIF")
    r = client.post("/api/analyze/screenshot", files={"file": ("s.gif", buf.getvalue(), "image/gif")})
    assert r.status_code == 415 and r.json()["error"]["code"] == "unsupported_image_type"


def test_screenshot_rejects_empty_and_oversize(client, monkeypatch, settings):
    assert client.post("/api/analyze/screenshot", files={"file": ("s.png", b"", "image/png")}).status_code == 400
    monkeypatch.setattr(settings, "max_image_mb", 0)
    r = client.post("/api/analyze/screenshot", files={"file": ("s.png", png_bytes(), "image/png")})
    assert r.status_code == 413 and r.json()["error"]["code"] == "file_too_large"


def test_screenshot_requires_file(client):
    assert client.post("/api/analyze/screenshot").status_code == 422


# ------------------------------------------------------------------ audio
WAV = b"RIFF\x24\x00\x00\x00WAVEfmt " + b"\x00" * 40


def test_audio_rejects_non_audio(client):
    r = client.post("/api/analyze/audio", files={"file": ("a.wav", b"this is plain text", "audio/wav")})
    assert r.status_code == 415 and r.json()["error"]["code"] == "unsupported_audio_type"


def test_audio_stt_unavailable_returns_503_without_manual_transcript(client):
    from app.services.stt import stt_status
    if stt_status()["available"]:
        pytest.skip("A speech-recognition backend is installed here; fallback path not applicable")
    r = client.post("/api/analyze/audio", files={"file": ("a.wav", WAV, "audio/wav")})
    assert r.status_code == 503 and r.json()["error"]["code"] == "stt_unavailable"


def test_audio_with_manual_transcript_is_analyzed_and_labeled(client):
    r = client.post("/api/analyze/audio", files={"file": ("a.wav", WAV, "audio/wav")},
                    data={"transcript": "Please share your OTP immediately", "language": "en"})
    j = r.json()
    assert r.status_code == 200 and j["input_type"] == "voice"
    assert j["extra"]["extraction"]["engine"] == "manual transcript entered by user"


def test_audio_empty_transcript_and_empty_file(client):
    assert client.post("/api/analyze/audio", files={"file": ("a.wav", b"", "audio/wav")}).status_code == 400


# ------------------------------------------------------------------ history
def test_history_create_list_get(client):
    a = client.post("/api/analyze/message", json={"text": "Share your OTP now"}).json()
    b = client.post("/api/analyze/url", json={"url": "https://www.google.com/"}).json()
    lst = client.get("/api/history").json()
    assert lst["total"] == 2 and {i["id"] for i in lst["items"]} == {a["id"], b["id"]}
    assert client.get(f"/api/history/{a['id']}").json()["id"] == a["id"]


def test_history_filters_and_search(client):
    client.post("/api/analyze/message", json={"text": "Share your OTP now"})
    client.post("/api/analyze/url", json={"url": "https://www.google.com/"})
    assert client.get("/api/history?input_type=url").json()["total"] == 1
    assert client.get("/api/history?level=high").json()["total"] == 1
    assert client.get("/api/history?search=otp").json()["total"] == 1
    assert client.get("/api/history?level=bogus").status_code == 422


def test_history_delete_one_and_missing(client):
    a = client.post("/api/analyze/message", json={"text": "Share your OTP now"}).json()
    client.post("/api/analyze/message", json={"text": "Share your password now"})
    assert client.delete(f"/api/history/{a['id']}").json() == {"deleted": 1}
    assert client.get(f"/api/history/{a['id']}").status_code == 404
    assert client.delete(f"/api/history/{a['id']}").status_code == 404
    assert client.get("/api/history").json()["total"] == 1


def test_clear_all_history(client):
    for _ in range(3):
        client.post("/api/analyze/message", json={"text": "Share your OTP now"})
    assert client.delete("/api/history").json()["deleted"] == 3
    assert client.get("/api/history").json()["total"] == 0


def test_history_persists_in_database(client, db_session):
    from app.db.models import Analysis
    a = client.post("/api/analyze/message", json={"text": "Share your OTP 482913 now"}).json()
    row = db_session.get(Analysis, a["id"])
    assert row is not None and "482913" not in row.content_masked and row.risk_level == "high"


# ------------------------------------------------------------------ stats / demo / reports
def test_stats_empty_state_has_no_invented_numbers(client):
    j = client.get("/api/stats").json()
    assert j["total"] == 0 and j["average_score"] is None and j["recent"] == []
    assert sum(p["count"] for p in j["risk_distribution"]) == 0
    assert sum(p["total"] for p in j["trend_daily"]) == 0


def test_stats_reflect_stored_records(client):
    client.post("/api/analyze/message", json={"text": "Share your OTP now"})
    client.post("/api/analyze/message", json={"text": "Lunch at one?"})
    j = client.get("/api/stats").json()
    assert j["total"] == 2 and j["high_risk"] == 1 and j["low_risk"] == 1
    assert sum(p["total"] for p in j["trend_daily"]) == 2 and j["categories"][0]["category"] == "otp_theft"


def test_demo_records_are_separate_from_user_stats(client):
    assert client.post("/api/demo/load").json()["loaded"] == 11
    assert client.post("/api/demo/load").json()["loaded"] == 0
    assert client.get("/api/stats").json()["total"] == 0
    assert client.get("/api/stats?include_demo=true").json()["total"] == 11
    assert client.get("/api/history?source=demo").json()["total"] == 11
    assert client.delete("/api/history?scope=demo").json()["deleted"] == 11


def test_report_markdown_is_masked_and_labeled(client):
    a = client.post("/api/analyze/message", json={"text": "Share your OTP 482913 now"}).json()
    r = client.get(f"/api/analyses/{a['id']}/report")
    assert r.status_code == 200 and "482913" not in r.text
    for needle in ("Risk score", "Evidence", "Recommended actions", "mock", "no AI model", "HAFSA SHAIK"):
        assert needle in r.text
    assert client.get("/api/analyses/nope/report").status_code == 404


def test_csv_export_neutralizes_formula_injection(client):
    client.post("/api/analyze/message", json={"text": "=HYPERLINK(\"http://x\") share your OTP now"})
    r = client.get("/api/export/history.csv")
    assert r.status_code == 200 and "'=HYPERLINK" in r.text


# ------------------------------------------------------------------ assistant
def test_assistant_answers_in_each_language_and_is_labeled(client):
    for lang in ("en", "hi", "te", "ur"):
        j = client.post("/api/assistant", json={"question": "What is an OTP scam?", "language": lang}).json()
        assert j["topic"] == "otp" and j["ai_generated"] is False and "no AI model" in j["label"]
    hi = client.post("/api/assistant", json={"question": "OTP", "language": "hi"}).json()["answer"]
    assert hi.isascii() is False


def test_assistant_explains_a_stored_analysis_and_404s_unknown(client):
    a = client.post("/api/analyze/message", json={"text": "Share your OTP now"}).json()
    j = client.post("/api/assistant", json={"question": "", "analysis_id": a["id"]}).json()
    assert str(a["risk_score"]) in j["answer"]
    assert client.post("/api/assistant", json={"question": "x", "analysis_id": "nope"}).status_code == 404


# ------------------------------------------------------------------ errors / security
def test_unknown_route_returns_json_error(client):
    r = client.get("/api/nope")
    assert r.status_code == 404 and r.json()["error"]["code"] == "not_found"


def test_unexpected_error_is_generic_and_leaks_nothing(client, monkeypatch):
    from app.api import routes

    def boom(*a, **k):
        raise RuntimeError("secret-internal-detail")
    monkeypatch.setattr(routes.svc, "analyze_text", boom)
    r = client.post("/api/analyze/message", json={"text": "hello there"})
    assert r.status_code == 500 and "secret-internal-detail" not in r.text
    assert r.json()["error"]["code"] == "internal_error"


def test_security_headers_and_no_store(client):
    r = client.get("/api/health")
    assert r.headers["x-content-type-options"] == "nosniff" and r.headers["cache-control"] == "no-store"


def test_cors_allows_configured_origin_only(client):
    ok = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    bad = client.get("/api/health", headers={"Origin": "http://evil.example"})
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert "access-control-allow-origin" not in bad.headers


def test_request_bodies_are_not_logged(client, caplog):
    import logging
    with caplog.at_level(logging.DEBUG):
        client.post("/api/analyze/message", json={"text": "UNIQUE_LOG_CANARY share your OTP"})
        client.get("/api/history?search=QUERY_CANARY")
    # Inspect SERVER-side loggers only (the test client's own httpx logger echoes the URL and is not part of the app).
    server = [r for r in caplog.records if not r.name.startswith("httpx")]
    text = "\n".join(r.getMessage() for r in server)
    assert "GET /api/history -> 200" in text and "POST /api/analyze/message -> 200" in text  # it did log
    assert "UNIQUE_LOG_CANARY" not in text and "QUERY_CANARY" not in text
