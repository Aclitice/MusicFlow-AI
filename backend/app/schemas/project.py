from pydantic import BaseModel
from datetime import datetime


class ProjectCreate(BaseModel):
    title: str
    genre: str = "pop"
    bpm: int | None = None
    key: str | None = None
    description: str | None = None


class ProjectUpdate(BaseModel):
    title: str | None = None
    genre: str | None = None
    bpm: int | None = None
    key: str | None = None
    description: str | None = None
    status: str | None = None


class SegmentVersionResponse(BaseModel):
    id: str
    audio_path: str
    generation_params: dict | None
    duration_sec: float | None
    created_at: datetime

    model_config = {"from_attributes": True}


class SegmentResponse(BaseModel):
    id: str
    project_id: str
    type: str
    order: int
    lyrics: str | None
    prompt_override: str | None
    selected_version_id: str | None
    versions: list[SegmentVersionResponse] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class ProjectResponse(BaseModel):
    id: str
    title: str
    genre: str
    bpm: int | None
    key: str | None
    description: str | None
    reference_audio_path: str | None
    status: str
    segments: list[SegmentResponse] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class ProjectListItem(BaseModel):
    id: str
    title: str
    genre: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
