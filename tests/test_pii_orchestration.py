"""
End-to-end PII protection test for the LangGraph orchestration workflow.

Verifies that supported PII is redacted by the input guardrail
before the memory node receives the query.
"""

import unittest
from unittest.mock import patch

from langgraph.checkpoint.memory import MemorySaver

from orchestration import graph as graph_module


class TestPIIOrchestration(unittest.TestCase):

    def test_pii_is_redacted_before_memory_recall(self):
        """
        Verify that email addresses and Indian mobile numbers
        are removed before the memory node receives the query.
        """

        original_memory_recall = graph_module.mock_memory_recall

        # Store the state observed by the memory node.
        observed_state = {}

        def observing_memory_recall(state):
            observed_state["raw_query"] = state.get("raw_query", "")
            observed_state["sanitized_query"] = state.get(
                "sanitized_query", ""
            )

            # Continue using the original mock memory implementation.
            return original_memory_recall(state)

        initial_state = {
            "session_id": "session_test_pii",
            "user_id": "user_pii_test",
            "raw_query": (
                "Compare NVIDIA and AMD Q1-Q3 revenue growth "
                "and check TSMC supply chain risks. "
                "My email is student@example.com and "
                "my phone number is 9876543210."
            ),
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

        config = {
            "configurable": {
                "thread_id": "session_test_pii"
            }
        }

        # Temporarily replace the memory node with an observer.
        # The original memory implementation still executes.
        with patch(
            "orchestration.graph.mock_memory_recall",
            side_effect=observing_memory_recall
        ):
            app = graph_module.build_orchestrator_graph(
                checkpointer=MemorySaver()
            )

            result = app.invoke(initial_state, config=config)

        # ------------------------------------------------------
        # Assertions: PII must be removed before memory retrieval.
        # ------------------------------------------------------

        self.assertIn(
            "raw_query",
            observed_state,
            "The memory node should have executed."
        )

        self.assertIn(
            "sanitized_query",
            observed_state
        )

        memory_query = observed_state["sanitized_query"]

        self.assertNotIn(
            "student@example.com",
            memory_query,
            "Email address must be redacted before memory retrieval."
        )

        self.assertNotIn(
            "9876543210",
            memory_query,
            "Phone number must be redacted before memory retrieval."
        )

        self.assertNotIn(
            "student@example.com",
            observed_state["raw_query"]
        )

        self.assertNotIn(
            "9876543210",
            observed_state["raw_query"]
        )

        # The graph should pass the same sanitized query
        # through both query fields.
        self.assertEqual(
            observed_state["raw_query"],
            observed_state["sanitized_query"]
        )

        # Confirm that redaction markers were inserted.
        self.assertIn(
            "REDACTED",
            memory_query.upper()
        )

        # Confirm that memory retrieval and orchestration continued.
        self.assertTrue(result["is_safe"])
        self.assertIsNotNone(result["recalled_context"])

        print("\nPII ORCHESTRATION TEST PASSED")
        print("Email and phone number were redacted before memory retrieval.")
        print("Memory node received only the sanitized query.")


if __name__ == "__main__":
    unittest.main()
