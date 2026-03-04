from pydantic import BaseModel
from datetime import datetime


class VoiceModelResponse(BaseModel):
    id: str
    name: str
    description: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
