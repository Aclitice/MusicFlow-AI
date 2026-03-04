from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Task, Project
from app.schemas import (
    LyricsGenerateRequest, LyricsGenerateResponse,
    ArrangementRequest, ArrangementResponse,
    StitchRequest, StitchResponse,
)

router = APIRouter()


@router.post("/lyrics", response_model=LyricsGenerateResponse)
def generate_lyrics(body: LyricsGenerateRequest, db: Session = Depends(get_db)):
    """Generate segmented lyrics for a project using LLM."""
    project = db.query(Project).filter(Project.id == body.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    task = Task(
        type="generate_lyrics",
        status="pending",
        input_params={
            "project_id": body.project_id,
            "theme": body.theme,
            "mood": body.mood,
            "language": body.language,
            "structure": body.structure,
        },
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    from app.tasks.create_task import generate_lyrics_task
    celery_result = generate_lyrics_task.delay(task.id)
    task.celery_task_id = celery_result.id
    db.commit()

    return LyricsGenerateResponse(task_id=task.id)


@router.post("/arrangement", response_model=ArrangementResponse)
def get_arrangement(body: ArrangementRequest, db: Session = Depends(get_db)):
    """Get AI-powered arrangement suggestions."""
    project = db.query(Project).filter(Project.id == body.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    task = Task(
        type="arrangement",
        status="pending",
        input_params={
            "project_id": body.project_id,
            "genre": body.genre or project.genre,
            "mood": body.mood,
        },
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    from app.tasks.create_task import arrangement_task
    celery_result = arrangement_task.delay(task.id)
    task.celery_task_id = celery_result.id
    db.commit()

    return ArrangementResponse(task_id=task.id)


@router.post("/stitch/{project_id}", response_model=StitchResponse)
def stitch_project(
    project_id: str, body: StitchRequest, db: Session = Depends(get_db)
):
    """Stitch all selected segment versions into a final song + mastering."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    task = Task(
        type="stitch",
        status="pending",
        input_params={
            "project_id": project_id,
            "crossfade_sec": body.crossfade_sec,
        },
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    from app.tasks.create_task import stitch_task
    celery_result = stitch_task.delay(task.id)
    task.celery_task_id = celery_result.id
    db.commit()

    return StitchResponse(task_id=task.id)
