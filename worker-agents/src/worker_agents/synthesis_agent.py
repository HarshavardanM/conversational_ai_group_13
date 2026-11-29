import json
from typing import Any

from .exceptions import SynthesisAgentError
from .schemas import SynthesisRequest, SynthesisResponse


SYSTEM_PROMPT = """
You are a synthesis agent in a multi-agent AI system.

Use only the supplied research findings,
analytical findings, and memory context.

Rules:
1. Answer the original question clearly.
2. Produce structured Markdown.
3. Do not invent facts.
4. Preserve available source URLs.
5. Mention limitations when evidence is insufficient.
"""


class SynthesisAgent:
    name = "synthesis"

    def __init__(self, model: Any = None) -> None:
        self.model = model

    def run(
        self,
        request: SynthesisRequest,
    ) -> SynthesisResponse:

        try:
            payload = request.model_dump(mode="json")

            if self.model is not None:
                prompt = (
                    SYSTEM_PROMPT
                    + "\n\nOriginal query and findings:\n"
                    + json.dumps(payload, indent=2)
                )

                response = self.model.invoke(prompt)

                content = getattr(
                    response,
                    "content",
                    str(response),
                )
            else:
                # Built-in structured synthesis when model is not explicitly passed
                sections = [f"# Synthesis Report\n\n**Query:** {request.original_query}\n"]
                if request.research_findings and request.research_findings.sources:
                    sections.append("## Research Intelligence\n")
                    for s in request.research_findings.sources:
                        sections.append(f"- **{s.title}**: {s.content[:200]} (Source: {s.url})")
                if request.analytical_findings:
                    sections.append(f"\n## Analytical Computations ({request.analytical_findings.operation})\n")
                    sections.append(f"```json\n{json.dumps(request.analytical_findings.result, indent=2)}\n```")
                if request.memory_context:
                    sections.append("\n## Contextual Memory\n")
                    for m in request.memory_context:
                        sections.append(f"- {m}")
                content = "\n".join(sections)

            citations = []

            if request.research_findings:
                citations = [
                    str(source.url)
                    for source
                    in request.research_findings.sources
                ]

            return SynthesisResponse(
                markdown=content,
                citations=citations,
                success=True,
            )

        except Exception as exc:
            raise SynthesisAgentError(
                f"Synthesis failed: {exc}"
            ) from exc