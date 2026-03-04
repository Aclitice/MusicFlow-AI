from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import UserSettings
from app.schemas import SettingsResponse, SettingsUpdate
from app.utils.crypto import encrypt_key, mask_key

router = APIRouter()

ENCRYPTED_FIELDS = ["llm_api_key", "music_api_key", "search_api_key"]


@router.get("", response_model=SettingsResponse)
def get_settings(db: Session = Depends(get_db)):
    s = db.query(UserSettings).filter(UserSettings.id == 1).first()
    data = {c.name: getattr(s, c.name) for c in s.__table__.columns}
    for field in ENCRYPTED_FIELDS:
        data[field] = mask_key(data.get(field))
    return SettingsResponse(**data)


@router.put("", response_model=SettingsResponse)
def update_settings(body: SettingsUpdate, db: Session = Depends(get_db)):
    s = db.query(UserSettings).filter(UserSettings.id == 1).first()
    update_data = body.model_dump(exclude_unset=True)

    for field in ENCRYPTED_FIELDS:
        if field in update_data and update_data[field]:
            update_data[field] = encrypt_key(update_data[field])

    for key, val in update_data.items():
        setattr(s, key, val)

    db.commit()
    db.refresh(s)

    data = {c.name: getattr(s, c.name) for c in s.__table__.columns}
    for field in ENCRYPTED_FIELDS:
        data[field] = mask_key(data.get(field))
    return SettingsResponse(**data)


@router.post("/test/{provider}")
def test_provider(provider: str, db: Session = Depends(get_db)):
    """Test connection to a specific provider."""
    s = db.query(UserSettings).filter(UserSettings.id == 1).first()

    if provider == "ollama":
        import httpx
        try:
            resp = httpx.get(f"{s.llm_base_url}/api/tags", timeout=5)
            models = resp.json().get("models", [])
            return {"status": "ok", "models": [m["name"] for m in models]}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    if provider in ("openai", "claude", "deepseek", "qwen"):
        return {"status": "ok", "message": "API key saved. Will be tested on first use."}

    if provider in ("suno", "udio"):
        return {"status": "ok", "message": "API key saved. Will be tested on first use."}

    return {"status": "error", "message": f"Unknown provider: {provider}"}
