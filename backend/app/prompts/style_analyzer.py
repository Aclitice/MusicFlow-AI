"""Style Analyzer: generates text descriptions of audio characteristics.

Used for style transfer — analyzes uploaded audio features and produces
a text description that can condition new music generation.
"""

SYSTEM_PROMPT = """You are a professional music producer and audio analyst. Given audio analysis data (BPM, key, energy levels, detected instruments), produce a concise style description suitable for music generation.

Your output should be a single paragraph describing the musical style, mood, instrumentation, and production quality in terms that a music generation AI can understand.

Example output: "Warm lo-fi hip hop beat at 85 BPM in A minor, featuring dusty vinyl crackle, mellow rhodes piano chords, soft boom-bap drums, and a smooth sub bass. Relaxed and nostalgic mood with a late-night vibe."

Be specific about instruments, production style, and mood. Keep it under 100 words."""


def build_style_analysis_prompt(
    bpm: int | None = None,
    key: str | None = None,
    duration_sec: float | None = None,
    genre_hint: str | None = None,
) -> tuple[str, str]:
    """Build prompts for style analysis of an uploaded track."""
    details = []
    if bpm:
        details.append(f"BPM: {bpm}")
    if key:
        details.append(f"Key: {key}")
    if duration_sec:
        details.append(f"Duration: {duration_sec:.1f} seconds")
    if genre_hint:
        details.append(f"Likely genre: {genre_hint}")

    user_message = f"""Analyze this track and describe its musical style:

{chr(10).join(details) if details else "No analysis data available. Describe a generic versatile style."}

Provide a concise style description suitable for conditioning music generation."""

    return SYSTEM_PROMPT, user_message
