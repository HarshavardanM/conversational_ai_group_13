import pytest

from security.output_guardrails import validate_output


def test_normal_output_is_allowed():
    result = validate_output(
        "Machine learning enables systems to learn from data."
    )
    assert result.allowed is True


def test_email_in_output_is_redacted():
    result = validate_output(
        "Contact support at support@example.com."
    )

    assert result.allowed is True
    assert "support@example.com" not in result.sanitized_output
    assert "[EMAIL_REDACTED]" in result.sanitized_output


def test_phone_in_output_is_redacted():
    result = validate_output(
        "Call 9876543210 for assistance."
    )

    assert result.allowed is True
    assert "9876543210" not in result.sanitized_output
    assert "[PHONE_REDACTED]" in result.sanitized_output


def test_api_key_in_output_is_redacted():
    result = validate_output(
        "The key is sk-1234567890abcdef."
    )

    assert result.allowed is True
    assert "sk-1234567890abcdef" not in result.sanitized_output
    assert "[API_KEY_REDACTED]" in result.sanitized_output


def test_empty_output_is_rejected():
    result = validate_output("")
    assert result.allowed is False


def test_whitespace_output_is_rejected():
    result = validate_output("    ")
    assert result.allowed is False


def test_excessively_long_output_is_rejected():
    result = validate_output("A" * 5001)

    assert result.allowed is False
    assert "maximum limit" in result.reason.lower()


def test_invalid_output_type_is_rejected():
    result = validate_output(12345)

    assert result.allowed is False
    assert "type" in result.reason.lower()
