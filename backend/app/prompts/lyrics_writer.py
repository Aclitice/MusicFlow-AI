import re

SYSTEM_PROMPT = """You are a professional songwriter and lyricist. You write song lyrics with clear structure, emotional depth, and singability.

Rules:
1. Always output lyrics with section labels in square brackets: [Intro], [Verse 1], [Pre-Chorus], [Chorus], [Verse 2], [Bridge], [Outro]
2. Each section should have 4-8 lines
3. Maintain consistent rhyme schemes within sections (AABB or ABAB)
4. Chorus lyrics should be catchy and repeatable
5. Consider syllable count per line for singability — keep lines roughly equal length
6. Match the mood and genre requested
7. If writing in Chinese, pay attention to tonal patterns that work well with melodies

Output ONLY the lyrics with section labels. No explanations."""


DEFAULT_STRUCTURE = ["intro", "verse", "pre_chorus", "chorus", "verse", "chorus", "bridge", "chorus", "outro"]


def build_lyrics_prompt(
    genre: str,
    bpm: int | None,
    theme: str,
    mood: str,
    language: str = "zh",
    structure: list[str] | None = None,
    context_user_block: str | None = None,
    context_system_block: str | None = None,
    rag_snippets: list[str] | None = None,
) -> tuple[str, str]:
    """Build system prompt and user message for lyrics generation."""
    if structure is None:
        structure = DEFAULT_STRUCTURE

    structure_str = " -> ".join(f"[{s.replace('_', ' ').title()}]" for s in structure)
    lang_name = "Chinese" if language == "zh" else "English"

    user_message = f"""Write a complete song in {lang_name}.

Genre: {genre}
{"BPM: " + str(bpm) if bpm else ""}
Theme: {theme or "free choice"}
Mood: {mood or "match the genre"}
Structure: {structure_str}

Write the full lyrics now."""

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


def parse_lyrics_segments(lyrics_text: str) -> list[dict]:
    """Parse LLM output into structured segments.

    Returns a list of dicts: [{"type": "verse", "lyrics": "..."}]
    """
    segments = []
    current_type = None
    current_lines = []

    section_map = {
        "intro": "intro",
        "verse": "verse",
        "verse 1": "verse",
        "verse 2": "verse",
        "verse 3": "verse",
        "pre-chorus": "pre_chorus",
        "pre chorus": "pre_chorus",
        "chorus": "chorus",
        "bridge": "bridge",
        "outro": "outro",
        "hook": "chorus",
        "interlude": "bridge",
    }

    for line in lyrics_text.split("\n"):
        match = re.match(r"\[(.+?)\]", line.strip())
        if match:
            if current_type and current_lines:
                segments.append({
                    "type": current_type,
                    "lyrics": "\n".join(current_lines).strip(),
                })
                current_lines = []

            label = match.group(1).lower().strip()
            current_type = section_map.get(label, "verse")
            remaining = line[match.end():].strip()
            if remaining:
                current_lines.append(remaining)
        elif line.strip():
            current_lines.append(line.strip())

    if current_type and current_lines:
        segments.append({
            "type": current_type,
            "lyrics": "\n".join(current_lines).strip(),
        })

    if not segments and lyrics_text.strip():
        segments.append({"type": "verse", "lyrics": lyrics_text.strip()})

    return segments
