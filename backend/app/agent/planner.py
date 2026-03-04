"""High-level planner for song generation workflows."""

from __future__ import annotations

from typing import Any

from app.agent.context_protocol import build_context_protocol
from app.knowledge.rag_engine import query_knowledge_with_metadata


def plan_song(
    *,
    genre: str,
    mood: str | None = None,
    theme: str | None = None,
    bpm: int | None = None,
    structure: list[str] | None = None,
    constraints: dict[str, Any] | None = None,
) -> dict[str, Any]:
    query = f"{genre} songwriting arrangement instrumentation chord progression {mood or ''} {theme or ''}"
    rag_hits = query_knowledge_with_metadata(query=query, n_results=8, genre_filter=genre)
    rag_snippets = [h["document"] for h in rag_hits[:6]]

    objective = "Produce a complete song with coherent lyrics, arrangement, and audio segments."
    ctx = build_context_protocol(
        task_type="song_planning",
        objective=objective,
        project={"genre": genre, "bpm": bpm},
        user_constraints={
            "theme": theme,
            "mood": mood,
            "structure": structure,
            **(constraints or {}),
        },
        rag_knowledge=rag_snippets,
    )

    steps = [
        {
            "id": "lyrics",
            "goal": "Draft full lyrics with explicit section labels.",
            "inputs": {"theme": theme, "mood": mood, "structure": structure},
            "checks": ["section coverage", "line length consistency", "lyrical coherence"],
        },
        {
            "id": "arrangement",
            "goal": "Define harmony, dynamics, instrumentation per section.",
            "inputs": {"genre": genre, "bpm": bpm, "mood": mood},
            "checks": ["genre conventions", "dynamic arc", "chord diversity"],
        },
        {
            "id": "segment_generation",
            "goal": "Generate section-level audio candidates and select best versions.",
            "inputs": {"provider": "music_provider", "segment_count": "from lyrics"},
            "checks": ["timbral consistency", "transition quality", "duration fit"],
        },
        {
            "id": "finalize",
            "goal": "Stitch selected segments and perform final mastering.",
            "inputs": {"crossfade_sec": 0.5},
            "checks": ["loudness balance", "clipping", "smooth transitions"],
        },
    ]

    risk_notes = _derive_risks(genre, mood, rag_hits)
    return {
        "plan_version": "musicflow.plan.v1",
        "context": ctx.as_dict(),
        "steps": steps,
        "risk_notes": risk_notes,
        "knowledge_evidence": rag_hits,
    }


def _derive_risks(genre: str, mood: str | None, rag_hits: list[dict[str, Any]]) -> list[str]:
    notes = [
        "Ensure section durations are consistent to avoid stitch artifacts.",
        "Avoid over-dense instrumentation in early sections; reserve lift for choruses.",
    ]
    if genre.lower() in {"lo-fi", "ambient"}:
        notes.append("Do not over-compress; preserve dynamics and noise texture.")
    if mood and mood.lower() in {"sad", "melancholic"}:
        notes.append("Keep lyric vocabulary coherent; avoid abrupt tonal optimism.")
    if not rag_hits:
        notes.append("Low RAG coverage: validate arrangement choices manually.")
    return notes

