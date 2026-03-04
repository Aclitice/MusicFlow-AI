from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Task
from app.schemas import (
    UploadAnalyzeResponse, SeparateRequest, SeparateResponse,
    VoiceConvertRequest, VoiceConvertResponse,
    RestyleRequest, RestyleResponse,
    RemixRequest, RemixResponse,
)
from app.utils.storage import save_upload

router = APIRouter()


@router.post("/upload", response_model=UploadAnalyzeResponse)
async def upload_and_analyze(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Upload a song and auto-analyze (BPM, key, structure)."""
    file_path = await save_upload(file, subdir="transform")

    task = Task(
        type="analyze",
        status="pending",
        input_params={"file_path": file_path},
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    from app.tasks.transform_task import analyze_audio_task
    celery_result = analyze_audio_task.delay(task.id)
    task.celery_task_id = celery_result.id
    db.commit()

    return UploadAnalyzeResponse(task_id=task.id)


@router.post("/separate", response_model=SeparateResponse)
def separate_audio(body: SeparateRequest, db: Session = Depends(get_db)):
    """Run Demucs stem separation."""
    task = Task(
        type="separate",
        status="pending",
        input_params={"source_task_id": body.task_id},
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    from app.tasks.transform_task import separate_audio_task
    celery_result = separate_audio_task.delay(task.id)
    task.celery_task_id = celery_result.id
    db.commit()

    return SeparateResponse(task_id=task.id)


@router.post("/convert", response_model=VoiceConvertResponse)
def convert_voice(body: VoiceConvertRequest, db: Session = Depends(get_db)):
    """Run RVC voice conversion on vocals."""
    task = Task(
        type="voice_convert",
        status="pending",
        input_params=body.model_dump(),
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    from app.tasks.transform_task import voice_convert_task
    celery_result = voice_convert_task.delay(task.id)
    task.celery_task_id = celery_result.id
    db.commit()

    return VoiceConvertResponse(task_id=task.id)


@router.post("/restyle", response_model=RestyleResponse)
def restyle_audio(body: RestyleRequest, db: Session = Depends(get_db)):
    """Regenerate accompaniment in a new style."""
    task = Task(
        type="restyle",
        status="pending",
        input_params=body.model_dump(),
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    from app.tasks.transform_task import restyle_task
    celery_result = restyle_task.delay(task.id)
    task.celery_task_id = celery_result.id
    db.commit()

    return RestyleResponse(task_id=task.id)


@router.post("/remix", response_model=RemixResponse)
def remix_audio(body: RemixRequest, db: Session = Depends(get_db)):
    """Remix converted/restyled stems + mastering."""
    task = Task(
        type="remix",
        status="pending",
        input_params=body.model_dump(),
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    from app.tasks.transform_task import remix_task
    celery_result = remix_task.delay(task.id)
    task.celery_task_id = celery_result.id
    db.commit()

    return RemixResponse(task_id=task.id)
