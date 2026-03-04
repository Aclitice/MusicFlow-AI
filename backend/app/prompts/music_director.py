"""Music Director: converts structured song metadata into music generation prompts.

Key responsibility: adapt the prompt format to the target provider
(MusicGen, Suno, Udio each expect different prompt styles).
"""

GENRE_INSTRUMENTS = {
    "pop": "piano, synth pad, acoustic guitar, light drums",
    "rock": "electric guitar, bass guitar, drums, power chords",
    "jazz": "saxophone, upright bass, brushed drums, rhodes piano",
    "r&b": "rhodes piano, smooth bass, finger snaps, soft synth",
    "hip-hop": "808 bass, hi-hats, trap drums, synth melody",
    "electronic": "synthesizer, drum machine, arpeggiated bass, pad",
    "classical": "strings, piano, orchestral arrangement",
    "lo-fi": "vinyl crackle, mellow piano, soft drums, warm bass",
    "country": "acoustic guitar, fiddle, steel guitar, light percussion",
    "folk": "acoustic guitar, harmonica, light percussion, cello",
    "metal": "distorted guitar, double bass drums, heavy bass, aggressive vocals",
    "latin": "congas, acoustic guitar, trumpet, latin percussion",
    "blues": "blues guitar, harmonica, walking bass, shuffle drums",
}

SEGMENT_ENERGY = {
    "intro": "gentle, building, atmospheric",
    "verse": "moderate energy, storytelling, rhythmic",
    "pre_chorus": "building tension, rising energy",
    "chorus": "high energy, powerful, memorable, full arrangement",
    "bridge": "contrasting, reflective, dynamic shift",
    "outro": "resolving, fading, peaceful",
}


def build_music_prompt(
    genre: str,
    bpm: int | None,
    segment_type: str,
    lyrics: str | None = None,
    prompt_override: str | None = None,
    provider: str = "musicgen_local",
    rag_snippets: list[str] | None = None,
) -> str:
    """Build a generation prompt adapted to the target provider."""
    if prompt_override:
        return prompt_override

    instruments = GENRE_INSTRUMENTS.get(genre.lower(), "mixed instruments")
    energy = SEGMENT_ENERGY.get(segment_type, "moderate energy")

    if provider in ("musicgen_local",):
        return _build_musicgen_prompt(genre, bpm, instruments, energy, lyrics, rag_snippets)
    elif provider == "suno":
        return _build_suno_prompt(genre, bpm, segment_type, instruments, energy, rag_snippets)
    else:
        return _build_musicgen_prompt(genre, bpm, instruments, energy, lyrics, rag_snippets)


def _build_musicgen_prompt(
    genre: str,
    bpm: int | None,
    instruments: str,
    energy: str,
    lyrics: str | None,
    rag_snippets: list[str] | None,
) -> str:
    """MusicGen expects descriptive text prompts."""
    parts = [
        f"High quality {genre} music",
        energy,
        f"featuring {instruments}",
    ]
    if bpm:
        parts.append(f"{bpm} BPM")
    if lyrics:
        mood_hint = f"matching the mood of: {lyrics[:100]}"
        parts.append(mood_hint)
    if rag_snippets:
        parts.append(f"style references: {'; '.join(rag_snippets[:2])[:220]}")

    return ", ".join(parts)


def _build_suno_prompt(
    genre: str,
    bpm: int | None,
    segment_type: str,
    instruments: str,
    energy: str,
    rag_snippets: list[str] | None,
) -> str:
    """Suno uses tag-style prompts."""
    tags = [
        f"[{segment_type.replace('_', ' ').title()}]",
        f"[{genre}]",
        f"[{energy}]",
        f"[{instruments}]",
    ]
    if bpm:
        tags.append(f"[{bpm} BPM]")
    if rag_snippets:
        tags.append(f"[Reference: {rag_snippets[0][:80]}]")
    return " ".join(tags)
