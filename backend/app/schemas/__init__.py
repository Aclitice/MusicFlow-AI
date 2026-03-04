from app.schemas.settings import SettingsResponse, SettingsUpdate
from app.schemas.project import (
    ProjectCreate, ProjectUpdate, ProjectResponse, ProjectListItem,
    SegmentResponse, SegmentVersionResponse,
)
from app.schemas.segment import SegmentCreate, SegmentUpdate, GenerateSegmentRequest
from app.schemas.task import TaskResponse, TaskCreate
from app.schemas.generate import (
    LyricsGenerateRequest, LyricsGenerateResponse,
    ArrangementRequest, ArrangementResponse,
    StitchRequest, StitchResponse,
)
from app.schemas.transform import (
    UploadAnalyzeResponse, SeparateRequest, SeparateResponse,
    VoiceConvertRequest, VoiceConvertResponse,
    RestyleRequest, RestyleResponse, RemixRequest, RemixResponse,
)
from app.schemas.voice_model import VoiceModelResponse
