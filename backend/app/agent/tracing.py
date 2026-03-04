"""Utility helpers for safe, auditable agent traces."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


REDACT_KEYS = {"api_key", "token", "authorization", "secret", "password"}


def _sanitize(value: Any, depth: int = 0) -> Any:
    if depth > 4:
        return "<truncated>"
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for k, v in value.items():
            lk = k.lower()
            if any(rk in lk for rk in REDACT_KEYS):
                out[k] = "<redacted>"
            else:
                out[k] = _sanitize(v, depth + 1)
        return out
    if isinstance(value, list):
        return [_sanitize(v, depth + 1) for v in value[:30]]
    if isinstance(value, str):
        return value[:800]
    return value


def make_trace_event(name: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "ts": datetime.now(timezone.utc).isoformat(),
        "event": name,
        "payload": _sanitize(payload or {}),
    }


def append_trace(trace: list[dict[str, Any]], event: dict[str, Any], max_events: int = 120) -> list[dict[str, Any]]:
    merged = trace + [event]
    if len(merged) > max_events:
        return merged[-max_events:]
    return merged

