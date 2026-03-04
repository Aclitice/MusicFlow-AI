from pydantic import BaseModel
from datetime import datetime


class TaskResponse(BaseModel):
    id: str
    type: str
    status: str
    progress: int
    stage: str | None
    input_params: dict | None = None
    result_filename: str | None
    error_message: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class TaskCreate(BaseModel):
    type: str
    input_params: dict | None = None
