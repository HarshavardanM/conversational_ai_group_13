import pytest

from security.pii_detection import detect_and_redact_pii


def test_email_detection():
    result = detect_and_redact_pii(
        "Contact me at harsh@example.com."
    )

    assert "harsh@example.com" not in result.sanitized_text
    assert "[EMAIL_REDACTED]" in result.sanitized_text
    assert "EMAIL" in result.detected_types


def test_phone_detection():
    result = detect_and_redact_pii(
        "My mobile number is 9876543210."
    )

    assert "9876543210" not in result.sanitized_text
    assert "[PHONE_REDACTED]" in result.sanitized_text


def test_indian_country_code_phone_detection():
    result = detect_and_redact_pii(
        "Call me at +91 9876543210."
    )

    assert "9876543210" not in result.sanitized_text
    assert "[PHONE_REDACTED]" in result.sanitized_text


def test_api_key_detection():
    result = detect_and_redact_pii(
        "My API key is sk-1234567890abcdef."
    )

    assert "sk-1234567890abcdef" not in result.sanitized_text
    assert "[API_KEY_REDACTED]" in result.sanitized_text


def test_multiple_pii_detection():
    result = detect_and_redact_pii(
        "Email harsh@example.com or call 9876543210."
    )

    assert result.detection_count == 2
    assert "EMAIL" in result.detected_types
    assert "PHONE" in result.detected_types


def test_normal_text_remains_unchanged():
    text = "Explain how conversational AI works."

    result = detect_and_redact_pii(text)

    assert result.sanitized_text == text
    assert result.detection_count == 0


def test_invalid_input_type():
    with pytest.raises(TypeError):
        detect_and_redact_pii(12345)


def test_multiple_emails():
    result = detect_and_redact_pii(
        "Contact a@example.com and b@example.com."
    )

    assert result.detection_count == 2
    assert result.sanitized_text.count("[EMAIL_REDACTED]") == 2
