"""Lightweight evaluators for generated AI artifacts."""

from __future__ import annotations

import re
from typing import Any


def evaluate_lyrics(lyrics_text: str, expected_structure: list[str] | None = None) -> dict[str, Any]:
    lines = [l.strip() for l in lyrics_text.splitlines() if l.strip()]
    section_headers = [l for l in lines if re.match(r"^\[.+\]$", l)]
    content_lines = [l for l in lines if l not in section_headers]

    structure_score = _score_structure(section_headers, expected_structure)
    density_score = _score_density(content_lines)
    rhythm_score = _score_line_length_consistency(content_lines)
    rhyme_score = _score_line_end_similarity(content_lines)

    total = round(
        0.35 * structure_score
        + 0.20 * density_score
        + 0.25 * rhythm_score
        + 0.20 * rhyme_score
    )
    issues: list[str] = []
    if structure_score < 60:
        issues.append("Section structure is weak or inconsistent with expected flow.")
    if density_score < 60:
        issues.append("Too few lyrical lines per section.")
    if rhythm_score < 60:
        issues.append("Line lengths are highly uneven; singability may suffer.")
    if rhyme_score < 45:
        issues.append("Line endings show weak rhyme/motif consistency.")

    return {
        "score": int(max(0, min(total, 100))),
        "subscores": {
            "structure": structure_score,
            "density": density_score,
            "rhythm": rhythm_score,
            "rhyme_motif": rhyme_score,
        },
        "issues": issues,
    }


def _score_structure(headers: list[str], expected: list[str] | None) -> int:
    if not headers:
        return 0
    normalized = [h.strip("[]").lower().replace("-", "_").replace(" ", "_") for h in headers]
    if expected:
        exp = [e.lower().replace("-", "_").replace(" ", "_") for e in expected]
        hits = sum(1 for e in exp if any(e in n for n in normalized))
        order_hits = _count_order_hits(normalized, exp)
        score = int((0.65 * (hits / max(1, len(exp))) + 0.35 * order_hits) * 100)
        return max(0, min(score, 100))

    must_have = ["verse", "chorus"]
    hits = sum(1 for m in must_have if any(m in n for n in normalized))
    return 60 + 20 * hits if len(headers) >= 3 else 40 + 20 * hits


def _count_order_hits(actual: list[str], expected: list[str]) -> float:
    idx = 0
    matched = 0
    for e in expected:
        while idx < len(actual):
            if e in actual[idx]:
                matched += 1
                idx += 1
                break
            idx += 1
    return matched / max(1, len(expected))


def _score_density(lines: list[str]) -> int:
    if not lines:
        return 0
    count = len(lines)
    if count >= 28:
        return 100
    if count >= 20:
        return 85
    if count >= 14:
        return 70
    if count >= 8:
        return 50
    return 30


def _score_line_length_consistency(lines: list[str]) -> int:
    if len(lines) < 4:
        return 40
    lengths = [len(l) for l in lines]
    avg = sum(lengths) / len(lengths)
    variance = sum((x - avg) ** 2 for x in lengths) / len(lengths)
    if variance < 30:
        return 95
    if variance < 70:
        return 80
    if variance < 130:
        return 65
    if variance < 220:
        return 50
    return 35


def _score_line_end_similarity(lines: list[str]) -> int:
    if len(lines) < 6:
        return 40
    endings = []
    for l in lines:
        token = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "", l.lower())
        if not token:
            continue
        endings.append(token[-2:] if len(token) >= 2 else token)

    if not endings:
        return 30

    freq: dict[str, int] = {}
    for e in endings:
        freq[e] = freq.get(e, 0) + 1
    top = sorted(freq.values(), reverse=True)[:3]
    concentration = sum(top) / len(endings)
    return int(max(30, min(100, concentration * 100)))

