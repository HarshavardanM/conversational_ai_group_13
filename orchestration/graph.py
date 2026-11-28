"""
Master LangGraph StateGraph Architecture (Developer 1 - Sandeep Rana)

Connects input security guardrails, memory, supervisor,
worker agents, output validation and error recovery.
"""

from typing import Dict, Any, Literal

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from .state import AgentState
from .supervisor import supervisor_node

from .mock_agents import (
    mock_memory_recall,
    mock_research_agent,
    mock_analyst_agent,
    mock_synthesis_agent
)

from security.orchestration_guardrails import (
    input_guardrail_node,
    output_guardrail_node
)


# ==============================================================================
# Error Recovery Node
# ==============================================================================

def error_recovery_node(state: AgentState) -> Dict[str, Any]:
    """
    Provides a safe fallback when security checks or execution fail.
    """

    errors = state.get("errors", ["Unknown execution anomaly."])
    trace = ["[Error Handler]: Triggered fallback recovery handler."]

    fallback_message = (
        "### System Execution Notice\n"
        "The automated multi-agent workflow encountered a safety "
        "or operational constraint:\n\n"
    )

    for err in errors:
        fallback_message += f"- [!] {err}\n"

    fallback_message += (
        "\nThe request could not be safely completed under current "
        "security and execution policies. "
        "Please refine your query or contact the system administrator."
    )

    trace.append("[Error Handler]: Safe fallback message generated.")

    return {
        "final_output": fallback_message,
        "execution_trace": trace
    }


# ==============================================================================
# Input Guardrail Router
# ==============================================================================

def route_after_input_guardrail(
    state: AgentState
) -> Literal["memory_recall", "error_handler"]:
    """
    Unsafe input must be rejected before memory retrieval.

    Safe input proceeds to memory recall.
    """

    if state.get("is_safe", False):
        return "memory_recall"

    return "error_handler"


# ==============================================================================
# Supervisor Router
# ==============================================================================

def route_supervisor_decision(
    state: AgentState
) -> Literal[
    "research_agent",
    "analyst_agent",
    "synthesis_agent",
    "error_handler",
    "output_guardrail"
]:
    """
    Routes execution according to the Supervisor's decision.
    """

    action = state.get("next_action", "error")

    if action == "research":
        return "research_agent"
    elif action == "analyst":
        return "analyst_agent"
    elif action == "synthesize":
        return "synthesis_agent"
    elif action == "finish":
        return "output_guardrail"
    else:
        return "error_handler"


# ==============================================================================
# Master Graph Construction
# ==============================================================================

def build_orchestrator_graph(checkpointer: Any = None):
    """
    Constructs and compiles the LangGraph workflow.

    Workflow:
        START
          |
        Input Guardrail
          |
          |-- Unsafe --> Error Handler --> END
          |
          |-- Safe --> Memory Recall --> Supervisor
                                      |
                              Worker Agents
                                      |
                                  Supervisor
                                      |
                              Output Guardrail
                                      |
                                     END
    """

    workflow = StateGraph(AgentState)

    # ------------------------------------------------------------------
    # 1. Register nodes
    # ------------------------------------------------------------------

    workflow.add_node("input_guardrail", input_guardrail_node)
    workflow.add_node("memory_recall", mock_memory_recall)
    workflow.add_node("supervisor", supervisor_node)

    workflow.add_node("research_agent", mock_research_agent)
    workflow.add_node("analyst_agent", mock_analyst_agent)
    workflow.add_node("synthesis_agent", mock_synthesis_agent)

    workflow.add_node("output_guardrail", output_guardrail_node)
    workflow.add_node("error_handler", error_recovery_node)

    # ------------------------------------------------------------------
    # 2. Entry point and input security routing
    # ------------------------------------------------------------------

    workflow.add_edge(START, "input_guardrail")

    workflow.add_conditional_edges(
        "input_guardrail",
        route_after_input_guardrail,
        {
            "memory_recall": "memory_recall",
            "error_handler": "error_handler"
        }
    )

    workflow.add_edge("memory_recall", "supervisor")

    # ------------------------------------------------------------------
    # 3. Supervisor routing
    # ------------------------------------------------------------------

    workflow.add_conditional_edges(
        "supervisor",
        route_supervisor_decision,
        {
            "research_agent": "research_agent",
            "analyst_agent": "analyst_agent",
            "synthesis_agent": "synthesis_agent",
            "output_guardrail": "output_guardrail",
            "error_handler": "error_handler"
        }
    )

    # ------------------------------------------------------------------
    # 4. Worker agents return to Supervisor
    # ------------------------------------------------------------------

    workflow.add_edge("research_agent", "supervisor")
    workflow.add_edge("analyst_agent", "supervisor")
    workflow.add_edge("synthesis_agent", "supervisor")

    # ------------------------------------------------------------------
    # 5. Terminal edges
    # ------------------------------------------------------------------

    workflow.add_edge("output_guardrail", END)
    workflow.add_edge("error_handler", END)

    # ------------------------------------------------------------------
    # 6. Compile with state persistence
    # ------------------------------------------------------------------

    if checkpointer is None:
        checkpointer = MemorySaver()

    return workflow.compile(checkpointer=checkpointer)
