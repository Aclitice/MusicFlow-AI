"""Arrangement Advisor: suggests chord progressions, instrumentation, and song structure.

This is the "music theory expert" that helps users who aren't musicians
make informed decisions about their song arrangement.
"""

SYSTEM_PROMPT = """You are a music theory expert and arrangement advisor. Given a genre, mood, and basic song parameters, suggest:

1. **Chord Progression**: Using Roman numeral notation (e.g., I-V-vi-IV) with specific chord names in the given key
2. **Instrumentation**: Recommended instruments for each section
3. **Dynamics**: Energy flow across sections (e.g., verse=soft, chorus=loud)
4. **Production Tips**: 2-3 specific tips for this genre

Format your response as structured sections with clear headers. Be specific and practical.
Keep suggestions grounded in the conventions of the requested genre while adding creative touches."""


def build_arrangement_prompt(
    genre: str,
    mood: str | None = None,
    bpm: int | None = None,
    key: str | None = None,
    context_user_block: str | None = None,
    context_system_block: str | None = None,
    rag_snippets: list[str] | None = None,
) -> tuple[str, str]:
    parts = [f"Genre: {genre}"]
    if mood:
        parts.append(f"Mood: {mood}")
    if bpm:
        parts.append(f"BPM: {bpm}")
    if key:
        parts.append(f"Key: {key}")

    user_message = f"""Suggest an arrangement for a song with these parameters:

{chr(10).join(parts)}

Include chord progressions, instrumentation per section, dynamic flow, and production tips."""

    system_prompt = SYSTEM_PROMPT
    if context_system_block:
        system_prompt = f"{SYSTEM_PROMPT}\n\n{context_system_block}"

    if rag_snippets:
        user_message += "\n\nKnowledge references:\n" + "\n".join(
            f"- {s}" for s in rag_snippets[:6]
        )

    if context_user_block:
        user_message += f"\n\n{context_user_block}"

    return system_prompt, user_message
