"""MCP tool registry for agent-facing capabilities."""

from __future__ import annotations

from typing import Any

from app.agent.context_protocol import build_context_protocol
from app.agent.evaluator import evaluate_lyrics
from app.agent.planner import plan_song
from app.agent.tracing import make_trace_event
from app.knowledge.rag_engine import query_knowledge
from app.prompts.arrangement_advisor import build_arrangement_prompt
from app.prompts.lyrics_writer import build_lyrics_prompt
from app.prompts.music_director import build_music_prompt
from app.prompts.style_analyzer import build_style_analysis_prompt


TOOL_SPECS: list[dict[str, Any]] = [
    {
        "name": "rag.search_music_knowledge",
        "description": "Retrieve music theory and style knowledge from local RAG store.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "category": {"type": "string"},
                "genre": {"type": "string"},
                "n_results": {"type": "integer", "minimum": 1, "maximum": 12},
            },
            "required": ["query"],
        },
    },
    {
        "name": "prompt.build_lyrics",
        "description": "Build context-aware system/user prompts for lyrics generation.",
        "input_schema": {
            "type": "object",
            "properties": {
                "genre": {"type": "string"},
                "bpm": {"type": "integer"},
                "theme": {"type": "string"},
                "mood": {"type": "string"},
                "language": {"type": "string"},
                "structure": {"type": "array", "items": {"type": "string"}},
                "knowledge": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["genre"],
        },
    },
    {
        "name": "prompt.build_arrangement",
        "description": "Build context-aware prompts for arrangement advising.",
        "input_schema": {
            "type": "object",
            "properties": {
                "genre": {"type": "string"},
                "mood": {"type": "string"},
                "bpm": {"type": "integer"},
                "key": {"type": "string"},
                "knowledge": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["genre"],
        },
    },
    {
        "name": "prompt.build_music_generation",
        "description": "Build provider-aware music generation prompt.",
        "input_schema": {
            "type": "object",
            "properties": {
                "genre": {"type": "string"},
                "bpm": {"type": "integer"},
                "segment_type": {"type": "string"},
                "lyrics": {"type": "string"},
                "provider": {"type": "string"},
                "knowledge": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["genre", "segment_type"],
        },
    },
    {
        "name": "context.build",
        "description": "Build standardized context protocol payload for an agent turn.",
        "input_schema": {
            "type": "object",
            "properties": {
                "task_type": {"type": "string"},
                "objective": {"type": "string"},
                "project": {"type": "object"},
                "user_constraints": {"type": "object"},
                "knowledge": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["task_type", "objective"],
        },
    },
    {
        "name": "prompt.build_style_analysis",
        "description": "Build prompts to analyze track style from audio metadata.",
        "input_schema": {
            "type": "object",
            "properties": {
                "bpm": {"type": "integer"},
                "key": {"type": "string"},
                "duration_sec": {"type": "number"},
                "genre_hint": {"type": "string"},
            },
            "required": [],
        },
    },
    {
        "name": "agent.plan_song",
        "description": "Generate an end-to-end AI song production plan with evidence.",
        "input_schema": {
            "type": "object",
            "properties": {
                "genre": {"type": "string"},
                "mood": {"type": "string"},
                "theme": {"type": "string"},
                "bpm": {"type": "integer"},
                "structure": {"type": "array", "items": {"type": "string"}},
                "constraints": {"type": "object"},
            },
            "required": ["genre"],
        },
    },
    {
        "name": "agent.eval_lyrics",
        "description": "Evaluate generated lyrics quality and structure.",
        "input_schema": {
            "type": "object",
            "properties": {
                "lyrics_text": {"type": "string"},
                "expected_structure": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["lyrics_text"],
        },
    },
    {
        "name": "agent.trace_event",
        "description": "Normalize/sanitize a trace event for audit logs.",
        "input_schema": {
            "type": "object",
            "properties": {
                "event": {"type": "string"},
                "payload": {"type": "object"},
            },
            "required": ["event"],
        },
    },
]


def list_tools() -> list[dict[str, Any]]:
    return TOOL_SPECS


def invoke_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "rag.search_music_knowledge":
        docs = query_knowledge(
            query=arguments.get("query", ""),
            n_results=arguments.get("n_results", 5),
            genre_filter=arguments.get("genre"),
            category_filter=arguments.get("category"),
        )
        return {"documents": docs}

    if name == "prompt.build_lyrics":
        cp = build_context_protocol(
            task_type="lyrics_generation",
            objective="Generate singable structured lyrics",
            project={"genre": arguments.get("genre"), "bpm": arguments.get("bpm")},
            user_constraints={
                "theme": arguments.get("theme"),
                "mood": arguments.get("mood"),
                "language": arguments.get("language", "zh"),
                "structure": arguments.get("structure"),
            },
            rag_knowledge=arguments.get("knowledge") or [],
        )
        context_system, context_user = cp.to_prompt_blocks()
        system_prompt, user_prompt = build_lyrics_prompt(
            genre=arguments.get("genre", "pop"),
            bpm=arguments.get("bpm"),
            theme=arguments.get("theme", ""),
            mood=arguments.get("mood", ""),
            language=arguments.get("language", "zh"),
            structure=arguments.get("structure"),
            context_user_block=context_user,
            context_system_block=context_system,
            rag_snippets=arguments.get("knowledge") or [],
        )
        return {"system_prompt": system_prompt, "user_prompt": user_prompt}

    if name == "prompt.build_arrangement":
        cp = build_context_protocol(
            task_type="arrangement_advice",
            objective="Provide practical arrangement guidance",
            project={"genre": arguments.get("genre"), "bpm": arguments.get("bpm"), "key": arguments.get("key")},
            user_constraints={"mood": arguments.get("mood")},
            rag_knowledge=arguments.get("knowledge") or [],
        )
        context_system, context_user = cp.to_prompt_blocks()
        system_prompt, user_prompt = build_arrangement_prompt(
            genre=arguments.get("genre", "pop"),
            mood=arguments.get("mood"),
            bpm=arguments.get("bpm"),
            key=arguments.get("key"),
            context_user_block=context_user,
            context_system_block=context_system,
            rag_snippets=arguments.get("knowledge") or [],
        )
        return {"system_prompt": system_prompt, "user_prompt": user_prompt}

    if name == "prompt.build_music_generation":
        prompt = build_music_prompt(
            genre=arguments.get("genre", "pop"),
            bpm=arguments.get("bpm"),
            segment_type=arguments.get("segment_type", "verse"),
            lyrics=arguments.get("lyrics"),
            provider=arguments.get("provider", "musicgen_local"),
            rag_snippets=arguments.get("knowledge") or [],
        )
        return {"prompt": prompt}

    if name == "context.build":
        cp = build_context_protocol(
            task_type=arguments.get("task_type", "unknown"),
            objective=arguments.get("objective", ""),
            project=arguments.get("project") or {},
            user_constraints=arguments.get("user_constraints") or {},
            rag_knowledge=arguments.get("knowledge") or [],
        )
        system_block, user_block = cp.to_prompt_blocks()
        return {"context": cp.as_dict(), "system_block": system_block, "user_block": user_block}

    if name == "prompt.build_style_analysis":
        system_prompt, user_prompt = build_style_analysis_prompt(
            bpm=arguments.get("bpm"),
            key=arguments.get("key"),
            duration_sec=arguments.get("duration_sec"),
            genre_hint=arguments.get("genre_hint"),
        )
        return {"system_prompt": system_prompt, "user_prompt": user_prompt}

    if name == "agent.plan_song":
        plan = plan_song(
            genre=arguments.get("genre", "pop"),
            mood=arguments.get("mood"),
            theme=arguments.get("theme"),
            bpm=arguments.get("bpm"),
            structure=arguments.get("structure"),
            constraints=arguments.get("constraints"),
        )
        return {"plan": plan}

    if name == "agent.eval_lyrics":
        eval_result = evaluate_lyrics(
            lyrics_text=arguments.get("lyrics_text", ""),
            expected_structure=arguments.get("expected_structure"),
        )
        return {"evaluation": eval_result}

    if name == "agent.trace_event":
        trace_event = make_trace_event(
            arguments.get("event", "unknown"),
            arguments.get("payload") or {},
        )
        return {"trace_event": trace_event}

    raise ValueError(f"Unknown tool: {name}")

