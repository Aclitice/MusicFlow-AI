"""Context protocol used by prompt builders and MCP tools.

This module standardizes what runtime context is attached to LLM calls.
The format is intentionally plain text so different providers can consume it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class ContextProtocol:
    task_type: str
    objective: str
    project: dict[str, Any] = field(default_factory=dict)
    user_constraints: dict[str, Any] = field(default_factory=dict)
    rag_knowledge: list[str] = field(default_factory=list)
    web_grounding: list[dict[str, str]] = field(default_factory=list)
    memory: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "version": "musicflow.context.v1",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "task_type": self.task_type,
            "objective": self.objective,
            "project": self.project,
            "user_constraints": self.user_constraints,
            "memory": self.memory,
            "rag_knowledge": self.rag_knowledge,
            "web_grounding": self.web_grounding,
        }

    def to_prompt_blocks(self) -> tuple[str, str]:
        """Return (system_block, user_block) for model prompts."""
        system_block = (
            "CONTEXT_PROTOCOL::musicflow.context.v1\n"
            "You must prioritize USER_CONSTRAINTS and grounded references.\n"
            "If context conflicts, prefer explicit user constraints over defaults.\n"
            "Do not fabricate references not included in KNOWLEDGE or WEB_GROUNDING."
        )

        lines: list[str] = [
            "### CONTEXT",
            f"- task_type: {self.task_type}",
            f"- objective: {self.objective}",
        ]

        if self.project:
            lines.append("- project:")
            for k, v in self.project.items():
                lines.append(f"  - {k}: {v}")

        if self.user_constraints:
            lines.append("- user_constraints:")
            for k, v in self.user_constraints.items():
                lines.append(f"  - {k}: {v}")

        if self.memory:
            lines.append("- memory:")
            for k, v in self.memory.items():
                lines.append(f"  - {k}: {v}")

        if self.rag_knowledge:
            lines.append("- knowledge:")
            for i, item in enumerate(self.rag_knowledge[:8], start=1):
                lines.append(f"  {i}. {item}")

        if self.web_grounding:
            lines.append("- web_grounding:")
            for i, item in enumerate(self.web_grounding[:5], start=1):
                title = item.get("title", "")
                url = item.get("url", "")
                snippet = item.get("snippet", "")
                lines.append(f"  {i}. {title} | {url} | {snippet}")

        return system_block, "\n".join(lines)


def build_context_protocol(
    *,
    task_type: str,
    objective: str,
    project: dict[str, Any] | None = None,
    user_constraints: dict[str, Any] | None = None,
    rag_knowledge: list[str] | None = None,
    web_grounding: list[dict[str, str]] | None = None,
    memory: dict[str, Any] | None = None,
) -> ContextProtocol:
    return ContextProtocol(
        task_type=task_type,
        objective=objective,
        project=project or {},
        user_constraints=user_constraints or {},
        rag_knowledge=rag_knowledge or [],
        web_grounding=web_grounding or [],
        memory=memory or {},
    )

