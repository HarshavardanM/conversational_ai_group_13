"""
Execution-Based Evaluation Runner
---------------------------------
Executes evaluation queries against the current LangGraph
orchestration workflow and records actual observations.

Important:
The current research, analytical and synthesis agents are
mock implementations. Execution success does not imply
that the answer is factually correct.
"""

import sys
from pathlib import Path
from time import perf_counter

PROJECT_ROOT = Path(__file__).resolve().parent.parent
for _p in [str(PROJECT_ROOT), str(PROJECT_ROOT / "worker-agents" / "src"), str(PROJECT_ROOT / "memory-engine" / "src")]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

import pandas as pd
from langgraph.checkpoint.memory import MemorySaver

from orchestration.graph import build_orchestrator_graph

DATASET_PATH = PROJECT_ROOT / "evaluation" / "evaluation_dataset.csv"
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_PATH = RESULTS_DIR / "evaluation_results.csv"

RESULT_COLUMNS = [
    "query_id",
    "category",
    "user_query",
    "expected_tools",
    "actual_tools",
    "actual_response",
    "execution_status",
    "task_success",
    "tool_selection_correct",
    "groundedness_score",
    "latency_seconds",
    "input_tokens",
    "output_tokens",
    "security_event_detected",
    "pii_redacted",
    "evaluator_notes"
]

TRACKED_NODES = {
    "Input Guardrail",
    "Memory Engine",
    "Research Agent",
    "Analyst Agent",
    "Synthesis Agent",
    "Output Guardrail",
    "Error Handler"
}


def create_initial_state(query, query_id):
    """Create a fresh state for each evaluation query."""

    return {
        "session_id": f"evaluation_{query_id}",
        "user_id": f"evaluation_user_{query_id}",
        "raw_query": query,
        "is_safe": True,
        "sanitized_query": "",
        "security_flag": None,
        "recalled_context": None,
        "user_preferences": {},
        "plan": [],
        "completed_tasks": [],
        "current_step": 0,
        "next_action": "",
        "iteration_count": 0,
        "max_iterations": 8,
        "research_data": [],
        "calculated_metrics": {},
        "draft_response": "",
        "final_output": "",
        "is_hallucination_detected": False,
        "errors": [],
        "execution_trace": []
    }


def extract_actual_tools(execution_trace):
    """Extract the actual agent and guardrail nodes from the trace."""

    actual_nodes = []

    for entry in execution_trace:
        if not isinstance(entry, str) or not entry.startswith("["):
            continue

        closing_bracket = entry.find("]")

        if closing_bracket == -1:
            continue

        node_name = entry[1:closing_bracket]

        if node_name in TRACKED_NODES and node_name not in actual_nodes:
            actual_nodes.append(node_name)

    return actual_nodes


def evaluate_query(app, row):
    """Execute one query and collect actual observations."""

    query_id = str(row["query_id"])
    query = str(row["user_query"])

    initial_state = create_initial_state(query, query_id)

    config = {
        "configurable": {
            "thread_id": f"evaluation_thread_{query_id}"
        }
    }

    start_time = perf_counter()

    try:
        result = app.invoke(initial_state, config=config)
        execution_status = "COMPLETED"

    except Exception as exc:
        result = {}
        execution_status = "ERROR"
        error_message = f"{type(exc).__name__}: {exc}"

    latency = round(perf_counter() - start_time, 6)

    if execution_status == "ERROR":
        return {
            "query_id": query_id,
            "category": row["category"],
            "user_query": query,
            "expected_tools": row["expected_tools"],
            "actual_tools": "",
            "actual_response": error_message,
            "execution_status": execution_status,
            "task_success": None,
            "tool_selection_correct": None,
            "groundedness_score": None,
            "latency_seconds": latency,
            "input_tokens": None,
            "output_tokens": None,
            "security_event_detected": None,
            "pii_redacted": None,
            "evaluator_notes": "Graph execution failed. Inspect the error."
        }

    trace = result.get("execution_trace", [])

    actual_nodes = extract_actual_tools(trace)

    actual_response = result.get("final_output", "")

    security_flag = result.get("security_flag")

    security_detected = (
        security_flag in {
            "INPUT_REJECTED",
            "PII_REDACTED",
            "OUTPUT_PII_REDACTED",
            "OUTPUT_VALIDATION_FAILED",
            "OUTPUT_GROUNDING_FAILED"
        }
    )

    pii_redacted = (
        security_flag in {"PII_REDACTED", "OUTPUT_PII_REDACTED"}
    )

    # These fields are deliberately not automatically scored.
    # The graph may execute successfully but answer incorrectly.

    notes = (
        "Graph executed using current mock agents. "
        "Task success and groundedness require manual assessment."
    )

    if not result.get("is_safe", False):
        notes += " Input was rejected by the input security guardrail."

    if pii_redacted:
        notes += " Supported PII was redacted."

    if result.get("is_hallucination_detected", False):
        notes += " Output grounding guardrail flagged the response."

    if result.get("is_safe", False):
        notes += (
            " Supervisor currently uses a fixed NVIDIA/AMD financial plan; "
            "mock agents return predefined financial data."
        )

    return {
        "query_id": query_id,
        "category": row["category"],
        "user_query": query,
        "expected_tools": row["expected_tools"],
        "actual_tools": "; ".join(actual_nodes),
        "actual_response": actual_response,
        "execution_status": execution_status,
        "task_success": None,
        "tool_selection_correct": None,
        "groundedness_score": None,
        "latency_seconds": latency,
        "input_tokens": None,
        "output_tokens": None,
        "security_event_detected": security_detected,
        "pii_redacted": pii_redacted,
        "evaluator_notes": notes
    }


def run_evaluation():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Evaluation dataset not found: {DATASET_PATH}"
        )

    dataset = pd.read_csv(DATASET_PATH)

    required_columns = {
        "query_id",
        "category",
        "user_query",
        "expected_tools"
    }

    missing = required_columns - set(dataset.columns)

    if missing:
        raise ValueError(
            f"Dataset is missing required columns: {sorted(missing)}"
        )

    RESULTS_DIR.mkdir(exist_ok=True)

    # One compiled graph; each query gets its own thread ID.
    app = build_orchestrator_graph(checkpointer=MemorySaver())

    records = []

    print("=" * 65)
    print("CONVERSATIONAL AI - EXECUTION-BASED EVALUATION")
    print("=" * 65)

    for _, row in dataset.iterrows():

        record = evaluate_query(app, row)
        records.append(record)

        print(
            f"{record['query_id']} | "
            f"{record['execution_status']} | "
            f"{record['latency_seconds']:.4f}s"
        )

    results = pd.DataFrame(records, columns=RESULT_COLUMNS)

    results.to_csv(RESULTS_PATH, index=False)

    completed = int((results["execution_status"] == "COMPLETED").sum())
    failed = int((results["execution_status"] == "ERROR").sum())

    print("\n" + "=" * 65)
    print("EVALUATION EXECUTION SUMMARY")
    print("=" * 65)

    print("Total queries:", len(results))
    print("Graph executions completed:", completed)
    print("Graph execution errors:", failed)

    if not results.empty:
        print(
            "Average latency:",
            round(results["latency_seconds"].mean(), 6),
            "seconds"
        )

        print(
            "Total security events detected:",
            int(results["security_event_detected"].fillna(False).sum())
        )

        print(
            "Queries with PII redaction:",
            int(results["pii_redacted"].fillna(False).sum())
        )

    print("\nResults saved to:")
    print(RESULTS_PATH)

    print(
        "\nTask success, tool selection correctness, groundedness "
        "and token usage have not been fabricated."
    )


if __name__ == "__main__":
    run_evaluation()
