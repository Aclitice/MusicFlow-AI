from pydantic import BaseModel


class SegmentCreate(BaseModel):
    type: str
    order: int = 0
    lyrics: str | None = None
    prompt_override: str | None = None


class SegmentUpdate(BaseModel):
    type: str | None = None
    order: int | None = None
    lyrics: str | None = None
    prompt_override: str | None = None
    selected_version_id: str | None = None


class GenerateSegmentRequest(BaseModel):
    """Request to generate a new audio version for a segment."""
    prompt_override: str | None = None
    duration_sec: int = 15
