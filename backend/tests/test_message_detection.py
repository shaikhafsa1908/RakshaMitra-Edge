from app.detection import analyze_message
from app.detection.types import combine_weights, level_for


def ids(result):
    return {e.rule_id for e in result.evidence}


def test_otp_request_is_high_risk():
    r = analyze_message("Please share your OTP to verify your account")
    assert "msg_otp_request" in ids(r) and r.risk_level == "high" and r.category == "otp_theft"


def test_legitimate_do_not_share_notice_is_not_flagged():
    r = analyze_message("Your OTP is 123456. Do not share it with anyone. - Demo Bank")
    assert "msg_otp_request" not in ids(r) and r.risk_level == "low"


def test_benign_message_scores_zero_and_never_claims_safe():
    r = analyze_message("Hi, are we still meeting at 6 pm for dinner tomorrow?")
    assert r.risk_score == 0 and r.evidence == [] and r.category == "none"
    assert "guarantee" in r.explanation.lower()
    assert any("does not mean" in x for x in r.limitations)


def test_remote_access_request():
    assert "msg_remote_access" in ids(analyze_message("Install AnyDesk and tell me the code so I can help"))


def test_prize_scam_with_fee():
    r = analyze_message("Congratulations! You have won a lottery prize. Pay a processing fee of Rs 999 to claim.")
    assert {"msg_prize", "msg_payment_request"} <= ids(r)


def test_upi_collect_trick():
    r = analyze_message("To receive your refund, enter your UPI PIN in the request")
    assert "msg_upi_collect" in ids(r) and r.risk_level == "high"


def test_threat_and_urgency_combine():
    r = analyze_message("Your account will be blocked today. Act now, last warning!")
    assert {"msg_threat", "msg_urgency"} <= ids(r)
    assert r.risk_score > max(e.weight for e in r.evidence) * 100 - 1


def test_job_scam():
    assert "msg_job_scam" in ids(analyze_message("Part time job: earn Rs 5000 per day from home. Join our Telegram group."))


def test_delivery_scam():
    assert "msg_delivery_scam" in ids(analyze_message("Your parcel is on hold due to an incomplete address. Pay redelivery fee."))


def test_secrecy_request():
    assert "msg_secrecy" in ids(analyze_message("Do not tell anyone about this call and do not disconnect the call."))


def test_hindi_telugu_urdu_urgency_keywords():
    assert "msg_urgency" in ids(analyze_message("कृपया तुरंत जवाब दें"))
    assert "msg_urgency" in ids(analyze_message("దయచేసి వెంటనే స్పందించండి"))
    assert "msg_urgency" in ids(analyze_message("براہ کرم فوری جواب دیں"))


def test_link_inside_message_adds_url_evidence():
    r = analyze_message("Verify here: http://paypa1.com/login")
    assert r.linked_urls and any(i.startswith("url_") for i in ids(r))


def test_evidence_excerpt_is_masked():
    r = analyze_message("Share your OTP 482913 right now")
    assert r.evidence and all("482913" not in e.excerpt for e in r.evidence)
    assert r.redaction_counts.get("otp") == 1


def test_short_text_lowers_confidence_and_notes_limitation():
    r = analyze_message("urgent")
    assert r.confidence == "low" and "very short" in r.limitations[0]


def test_scoring_is_noisy_or():
    assert combine_weights([]) == 0
    assert combine_weights([0.5, 0.5]) == 75
    assert combine_weights([0.99]) == 95  # single weights are capped


def test_level_thresholds():
    assert [level_for(s) for s in (0, 29, 30, 64, 65, 100)] == ["low", "low", "medium", "medium", "high", "high"]


def test_detection_is_deterministic():
    text = "Dear customer, share your OTP immediately or your account will be blocked."
    a, b = analyze_message(text), analyze_message(text)
    assert a.model_dump() == b.model_dump()


def test_every_nonzero_score_has_evidence_and_guidance():
    r = analyze_message("Congratulations you won a lottery, click the link to claim your prize")
    assert r.risk_score > 0 and r.evidence and r.recommended_actions and r.things_to_avoid and r.limitations
