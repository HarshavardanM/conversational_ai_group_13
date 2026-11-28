"""
Guardrail nodes for LangGraph orchestration.

Responsibilities:
1. Validate user input for common prompt-injection patterns.
2. Redact supported PII before the query enters memory or worker agents.
3. Verify output grounding against calculated metrics.
4. Redact supported PII from the final output.
"""

from typing import Any, Dict

from security.input_guardrails import validate_input
from security.pii_detection import detect_and_redact_pii
from security.output_guardrails import validate_output


BLOCKED_INPUT_PLACEHOLDER = "[BLOCKED INPUT REDACTED]"

SAFE_INPUT_REJECTION_MESSAGE = (
    "The request was blocked by the input security guardrail. "
    "Please rephrase your request."
)

SAFE_OUTPUT_REJECTION_MESSAGE = (
    "The generated response could not be released because it "
    "did not pass output validation."
)


def input_guardrail_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate input and redact PII before downstream processing.

    Raw user input is not retained in the returned state.
    """

    query = state.get("raw_query", "")

    validation = validate_input(query)

    if not validation.allowed:
        return {
            "raw_query": BLOCKED_INPUT_PLACEHOLDER,
            "sanitized_query": "",
            "is_safe": False,
            "security_flag": "INPUT_REJECTED",
            "errors": [SAFE_INPUT_REJECTION_MESSAGE],
            "execution_trace": [
                "[Input Guardrail]: Request rejected before memory retrieval."
            ]
        }

    pii_result = detect_and_redact_pii(query)
    sanitized_query = pii_result.sanitized_text

    security_flag = (
        "PII_REDACTED"
        if pii_result.detection_count > 0
        else None
    )

    trace = [
        "[Input Guardrail]: Input validation passed."
    ]

    if pii_result.detection_count > 0:
        trace.append(
            "[Input Guardrail]: Supported PII was redacted before downstream processing."
        )
    else:
        trace.append(
            "[Input Guardrail]: No supported PII patterns were detected."
        )

    return {
        # Store only the sanitized query in checkpointed state.
        "raw_query": sanitized_query,
        "sanitized_query": sanitized_query,
        "is_safe": True,
        "security_flag": security_flag,
        "execution_trace": trace
    }


def output_guardrail_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Verify numerical grounding and then validate/redact the output.

    A failed grounding or output validation check must not release
    the original draft.
    """

    trace = [
        "[Output Guardrail]: Checking numerical grounding and output safety."
    ]

    draft = state.get("draft_response", "")

    # ---------------------------------------------------------
    # 1. Preserve the existing numerical grounding check.
    # ---------------------------------------------------------
    calcs = state.get("calculated_metrics", {})

    nvda_pct = calcs.get("NVDA_Q1_to_Q3_growth_pct")

    if nvda_pct is None:
        trace.append(
            "[Output Guardrail]: Grounding failed; NVIDIA growth metric is missing."
        )

        return {
            "final_output": SAFE_OUTPUT_REJECTION_MESSAGE,
            "is_hallucination_detected": True,
            "security_flag": "OUTPUT_GROUNDING_FAILED",
            "errors": [
                "Output was blocked because the expected calculated metric was unavailable."
            ],
            "execution_trace": trace
        }

    # Match the formatting used by the synthesis agent.
    expected_value = str(nvda_pct)

    if expected_value not in draft:
        trace.append(
            "[Output Guardrail]: Grounding failed; expected calculated value was not found."
        )

        return {
            "final_output": SAFE_OUTPUT_REJECTION_MESSAGE,
            "is_hallucination_detected": True,
            "security_flag": "OUTPUT_GROUNDING_FAILED",
            "errors": [
                "Output was blocked because its NVIDIA growth figure did not match the calculated metric."
            ],
            "execution_trace": trace
        }

    trace.append(
        "[Output Guardrail]: Numerical grounding check passed."
    )

    # ---------------------------------------------------------
    # 2. Validate output and redact supported PII.
    # ---------------------------------------------------------
    output_result = validate_output(draft)

    if not output_result.allowed:
        trace.append(
            "[Output Guardrail]: Output validation failed; draft was blocked."
        )

        return {
            "final_output": SAFE_OUTPUT_REJECTION_MESSAGE,
            "is_hallucination_detected": False,
            "security_flag": "OUTPUT_VALIDATION_FAILED",
            "errors": [
                "Output was blocked by output validation."
            ],
            "execution_trace": trace
        }

    if output_result.pii_detection_count > 0:
        trace.append(
            "[Output Guardrail]: Supported PII was redacted from the output."
        )
    else:
        trace.append(
            "[Output Guardrail]: No supported PII patterns were detected in the output."
        )

    trace.append(
        "[Output Guardrail]: Output passed validation and is ready for release."
    )

    return {
        "final_output": output_result.sanitized_output,
        "is_hallucination_detected": False,
        "security_flag": (
            "OUTPUT_PII_REDACTED"
            if output_result.pii_detection_count > 0
            else state.get("security_flag")
        ),
        "execution_trace": trace
    }
