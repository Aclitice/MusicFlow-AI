from pydantic import BaseModel


class UploadAnalyzeResponse(BaseModel):
    task_id: str


class SeparateRequest(BaseModel):
    task_id: str


class SeparateResponse(BaseModel):
    task_id: str


class VoiceConvertRequest(BaseModel):
    audio_path: str
    voice_model_id: str
    transpose: int = 0


class VoiceConvertResponse(BaseModel):
    task_id: str


class RestyleRequest(BaseModel):
    audio_path: str
    target_style: str
    prompt: str | None = None


class RestyleResponse(BaseModel):
    task_id: str


class RemixRequest(BaseModel):
    vocals_path: str
    accompaniment_path: str


class RemixResponse(BaseModel):
    task_id: str
