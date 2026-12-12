from app.core.redaction import is_sensitive_param, luhn_valid, redact_text, redact_with_counts


def test_otp_digits_are_redacted():
    out = redact_text("Your OTP is 482913. Valid for 10 minutes.")
    assert "482913" not in out and "[REDACTED_OTP]" in out


def test_password_value_is_redacted():
    out = redact_text("login with password: hunter2 now")
    assert "hunter2" not in out and "[REDACTED_PASSWORD]" in out


def test_password_word_in_normal_sentence_is_kept():
    assert redact_text("your password has expired") == "your password has expired"


def test_valid_card_number_is_redacted():
    out = redact_text("my card 4111 1111 1111 1111 expires soon")
    assert "4111" not in out and "[REDACTED_CARD]" in out


def test_luhn_invalid_number_is_not_treated_as_card():
    text = "reference 4111 1111 1111 1112"
    assert redact_text(text) == text
    assert luhn_valid("4111111111111111") and not luhn_valid("4111111111111112")


def test_card_redaction_keeps_following_word_separated():
    assert "[REDACTED_CARD] cvv" in redact_text("4111 1111 1111 1111 cvv 123")


def test_cvv_and_pin_are_redacted():
    out = redact_text("cvv 123 and upi pin: 4321")
    assert "123" not in out and "4321" not in out
    assert "[REDACTED_CVV]" in out and "[REDACTED_PIN]" in out


def test_twelve_digit_id_number_is_redacted():
    out = redact_text("id 1234 5678 9012 provided")
    assert "1234 5678 9012" not in out and "[REDACTED_ID_NUMBER]" in out


def test_phone_numbers_are_not_redacted():
    assert redact_text("call 9876543210") == "call 9876543210"


def test_counts_reported_per_kind():
    r = redact_with_counts("OTP is 482913 and cvv 123")
    assert r.counts == {"otp": 1, "cvv": 1} and r.total == 2


def test_sensitive_param_names():
    assert is_sensitive_param("Password") and is_sensitive_param("session_id") and not is_sensitive_param("page")
