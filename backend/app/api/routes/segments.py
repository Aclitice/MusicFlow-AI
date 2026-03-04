from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Segment, SegmentVersion, Task, Project
from app.schemas import (
    SegmentCreate, SegmentUpdate, GenerateSegmentRequest,
)
from app.schemas.project import SegmentResponse, SegmentVersionResponse
from app.schemas.task import TaskResponse

router = APIRouter()


@router.post("", response_model=SegmentResponse)
def create_segment(project_id: str, body: SegmentCreate, db: Session = Depends(get_db)):
    """Add a segment to a project. Called via /api/projects/{id}/segments."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    segment = Segment(project_id=project_id, **body.model_dump())
    db.add(segment)
    db.commit()
    db.refresh(segment)
    return segment


@router.get("/{segment_id}", response_model=SegmentResponse)
def get_segment(segment_id: str, db: Session = Depends(get_db)):
    segment = db.query(Segment).filter(Segment.id == segment_id).first()
    if not segment:
        raise HTTPException(status_code=404, detail="Segment not found")
    return segment


@router.put("/{segment_id}", response_model=SegmentResponse)
def update_segment(
    segment_id: str, body: SegmentUpdate, db: Session = Depends(get_db)
):
    segment = db.query(Segment).filter(Segment.id == segment_id).first()
    if not segment:
        raise HTTPException(status_code=404, detail="Segment not found")

    for key, val in body.model_dump(exclude_unset=True).items():
        setattr(segment, key, val)

    db.commit()
    db.refresh(segment)
    return segment


@router.delete("/{segment_id}")
def delete_segment(segment_id: str, db: Session = Depends(get_db)):
    segment = db.query(Segment).filter(Segment.id == segment_id).first()
    if not segment:
        raise HTTPException(status_code=404, detail="Segment not found")
    db.delete(segment)
    db.commit()
    return {"status": "deleted"}


@router.get("/{segment_id}/versions", response_model=list[SegmentVersionResponse])
def list_versions(segment_id: str, db: Session = Depends(get_db)):
    segment = db.query(Segment).filter(Segment.id == segment_id).first()
    if not segment:
        raise HTTPException(status_code=404, detail="Segment not found")
    return segment.versions


@router.put("/{segment_id}/select/{version_id}", response_model=SegmentResponse)
def select_version(segment_id: str, version_id: str, db: Session = Depends(get_db)):
    segment = db.query(Segment).filter(Segment.id == segment_id).first()
    if not segment:
        raise HTTPException(status_code=404, detail="Segment not found")

    version = db.query(SegmentVersion).filter(
        SegmentVersion.id == version_id,
        SegmentVersion.segment_id == segment_id,
    ).first()
    if not version:
        raise HTTPException(status_code=404, detail="Version not found")

    segment.selected_version_id = version_id
    db.commit()
    db.refresh(segment)
    return segment


@router.post("/{segment_id}/generate", response_model=TaskResponse)
def generate_segment(
    segment_id: str,
    body: GenerateSegmentRequest,
    db: Session = Depends(get_db),
):
    """Generate a new audio version for this segment via Celery task."""
    segment = db.query(Segment).filter(Segment.id == segment_id).first()
    if not segment:
        raise HTTPException(status_code=404, detail="Segment not found")

    task = Task(
        type="generate_segment",
        status="pending",
        input_params={
            "segment_id": segment_id,
            "prompt_override": body.prompt_override,
            "duration_sec": body.duration_sec,
        },
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    from app.tasks.create_task import generate_segment_audio
    celery_result = generate_segment_audio.delay(task.id)

    task.celery_task_id = celery_result.id
    db.commit()

    return task
