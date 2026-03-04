from pydantic import BaseModel


class LyricsGenerateRequest(BaseModel):
    project_id: str
    theme: str | None = None
    mood: str | None = None
    language: str = "zh"
    structure: list[str] | None = None


class LyricsGenerateResponse(BaseModel):
    task_id: str


class ArrangementRequest(BaseModel):
    project_id: str
    genre: str | None = None
    mood: str | None = None


class ArrangementResponse(BaseModel):
    task_id: str


class StitchRequest(BaseModel):
    crossfade_sec: float = 0.5


class StitchResponse(BaseModel):
    task_id: str
