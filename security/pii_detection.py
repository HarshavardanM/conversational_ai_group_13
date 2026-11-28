"""
PII Detection and Redaction for Conversational AI
--------------------------------------------------
Detects common sensitive information in user input
and replaces it with appropriate placeholders.

This is a basic regex-based implementation.
"""

import re
from dataclasses import dataclass


@dataclass
class PIIDetectionResult:
    """Stores detected PII and the sanitized text."""

    sanitized_text: str
    detected_types: list
    detection_count: int


# Patterns for common sensitive information
PII_PATTERNS = {
    "EMAIL": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),

    # Basic 10-digit Indian mobile number pattern.
    # Also supports an optional +91 country code.
    "PHONE": re.compile(
        r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)"
    ),

    # Illustrative credential patterns.
    "API_KEY": re.compile(
        r"\b(?:sk-[A-Za-z0-9_-]{10,}|"
        r"ghp_[A-Za-z0-9]{10,}|"
        r"AIza[A-Za-z0-9_-]{10,}|"
        r"xox[baprs]-[A-Za-z0-9-]{10,})\b"
    )
}


def detect_and_redact_pii(text: str) -> PIIDetectionResult:
    """
    Detects and redacts email addresses, phone numbers
    and selected API key/token formats.

    Returns:
        PIIDetectionResult containing sanitized text,
        detected information types and detection count.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    sanitized_text = text
    detected_types = []
    detection_count = 0

    # Process each PII category
    for pii_type, pattern in PII_PATTERNS.items():

        matches = pattern.findall(sanitized_text)

        if matches:
            detected_types.append(pii_type)
            detection_count += len(matches)

            placeholder = f"[{pii_type}_REDACTED]"

            sanitized_text = pattern.sub(
                placeholder,
                sanitized_text
            )

    return PIIDetectionResult(
        sanitized_text=sanitized_text,
        detected_types=detected_types,
        detection_count=detection_count
    )


if __name__ == "__main__":

    sample_inputs = [
        "Contact me at harsh@example.com.",
        "My mobile number is 9876543210.",
        "My API key is sk-1234567890abcdef.",
        "Email harsh@example.com or call 9876543210."
    ]

    for sample in sample_inputs:

        result = detect_and_redact_pii(sample)

        print("-" * 60)
        print("Original:", sample)
        print("Sanitized:", result.sanitized_text)
        print("Detected types:", result.detected_types)
        print("Detection count:", result.detection_count)
