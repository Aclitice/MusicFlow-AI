from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
import os

from app.database import get_db
from app.models import VoiceModel
from app.schemas import VoiceModelResponse
from app.utils.storage import save_upload
from app.config import settings

router = APIRouter()


@router.get("", response_model=list[VoiceModelResponse])
def list_voice_models(db: Session = Depends(get_db)):
    return db.query(VoiceModel).order_by(VoiceModel.created_at.desc()).all()


@router.post("", response_model=VoiceModelResponse)
async def upload_voice_model(
    name: str = Form(...),
    description: str = Form(None),
    model_file: UploadFile = File(...),
    index_file: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    """Upload an RVC voice model (.pth) and optional index (.index) file."""
    model_dir = os.path.join(settings.model_dir, "voice_models")
    os.makedirs(model_dir, exist_ok=True)

    model_path = await save_upload(model_file, subdir="voice_models")
    index_path = None
    if index_file:
        index_path = await save_upload(index_file, subdir="voice_models")

    voice_model = VoiceModel(
        name=name,
        description=description,
        file_path=model_path,
        index_path=index_path,
    )
    db.add(voice_model)
    db.commit()
    db.refresh(voice_model)
    return voice_model


@router.delete("/{model_id}")
def delete_voice_model(model_id: str, db: Session = Depends(get_db)):
    model = db.query(VoiceModel).filter(VoiceModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Voice model not found")
    db.delete(model)
    db.commit()
    return {"status": "deleted"}
