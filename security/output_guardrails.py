"""
Output Guardrails for Conversational AI
----------------------------------------
Validates AI-generated responses before they are
returned to the user.

Checks:
1. Response type
2. Empty responses
3. Maximum response length
4. Detection and redaction of supported PII
"""

from dataclasses import dataclass

from security.pii_detection import detect_and_redact_pii


# Maximum permitted response length
MAX_OUTPUT_LENGTH = 5000


@dataclass
class OutputGuardrailResult:
    """Stores the result of output validation."""

    allowed: bool
    reason: str
    sanitized_output: str
    detected_pii_types: list
    pii_detection_count: int


def validate_output(output: str) -> OutputGuardrailResult:
    """
    Validates an AI-generated response before delivery.

    PII is redacted rather than returned in its original form.
    """

    # Check whether output is a string
    if not isinstance(output, str):
        return OutputGuardrailResult(
            allowed=False,
            reason="Invalid output type. A text string is required.",
            sanitized_output="",
            detected_pii_types=[],
            pii_detection_count=0
        )

    # Reject empty or whitespace-only output
    if not output.strip():
        return OutputGuardrailResult(
            allowed=False,
            reason="Empty output is not allowed.",
            sanitized_output="",
            detected_pii_types=[],
            pii_detection_count=0
        )

    # Reject responses exceeding the maximum length
    if len(output) > MAX_OUTPUT_LENGTH:
        return OutputGuardrailResult(
            allowed=False,
            reason=f"Output exceeds the maximum limit of {MAX_OUTPUT_LENGTH} characters.",
            sanitized_output="",
            detected_pii_types=[],
            pii_detection_count=0
        )

    # Detect and redact supported PII in the response
    pii_result = detect_and_redact_pii(output)

    return OutputGuardrailResult(
        allowed=True,
        reason=(
            "Output passed validation. "
            "Sensitive information was redacted where detected."
        ),
        sanitized_output=pii_result.sanitized_text,
        detected_pii_types=pii_result.detected_types,
        pii_detection_count=pii_result.detection_count
    )


if __name__ == "__main__":

    sample_outputs = [
        "Machine learning enables systems to learn from data.",
        "You can contact support at support@example.com.",
        "Please call 9876543210 for further assistance.",
        "",
        "A" * 5001
    ]

    for sample in sample_outputs:

        result = validate_output(sample)

        print("-" * 60)
        print("Original output:", repr(sample[:100]))
        print("Allowed:", result.allowed)
        print("Reason:", result.reason)
        print("Sanitized output:", result.sanitized_output[:100])
        print("Detected PII:", result.detected_pii_types)
        print("PII count:", result.pii_detection_count)
