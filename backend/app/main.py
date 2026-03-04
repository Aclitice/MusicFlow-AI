from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from fastapi import Depends

from app.config import settings
from app.database import init_db, get_db
from app.api.routes import health, settings as settings_routes, projects, segments
from app.api.routes import generate, transform, tasks, voice_models
from app.api.routes import mcp as mcp_routes
from app.knowledge.rag_engine import index_knowledge


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.ensure_dirs()
    init_db()
    _seed_default_settings()
    index_knowledge()
    yield


def _seed_default_settings():
    from app.database import SessionLocal
    from app.models import UserSettings

    db = SessionLocal()
    try:
        if not db.query(UserSettings).first():
            db.add(UserSettings(id=1))
            db.commit()
    finally:
        db.close()


app = FastAPI(
    title="MusicFlow AI",
    description="AI Music Orchestration Platform",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(settings_routes.router, prefix="/api/settings", tags=["settings"])
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(segments.router, prefix="/api/segments", tags=["segments"])
app.include_router(generate.router, prefix="/api/create", tags=["create"])
app.include_router(transform.router, prefix="/api/transform", tags=["transform"])
app.include_router(tasks.router, prefix="/api/tasks", tags=["tasks"])
app.include_router(voice_models.router, prefix="/api/voice-models", tags=["voice-models"])
app.include_router(mcp_routes.router, prefix="/api/mcp", tags=["mcp"])

# Nested route: POST /api/projects/{project_id}/segments
@app.post("/api/projects/{project_id}/segments", tags=["segments"])
def add_segment_to_project(project_id: str, body: dict, db=Depends(get_db)):
    from app.schemas import SegmentCreate
    seg_data = SegmentCreate(**body)
    return segments.create_segment(project_id, seg_data, db)

# Always expose generated audio files. Directories are created during startup.
app.mount("/files", StaticFiles(directory=str(Path(settings.output_dir)), check_dir=False), name="files")
