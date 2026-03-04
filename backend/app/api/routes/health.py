from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
import redis

from app.database import get_db
from app.config import settings

router = APIRouter()


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    status = {"status": "ok", "services": {}}

    try:
        db.execute(text("SELECT 1"))
        status["services"]["postgres"] = "ok"
    except Exception as e:
        status["services"]["postgres"] = f"error: {e}"
        status["status"] = "degraded"

    try:
        r = redis.from_url(settings.redis_url)
        r.ping()
        status["services"]["redis"] = "ok"
    except Exception as e:
        status["services"]["redis"] = f"error: {e}"
        status["status"] = "degraded"

    try:
        import httpx
        resp = httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=3)
        if resp.status_code == 200:
            status["services"]["ollama"] = "ok"
        else:
            status["services"]["ollama"] = f"error: status {resp.status_code}"
            status["status"] = "degraded"
    except Exception:
        status["services"]["ollama"] = "unavailable"
        status["status"] = "degraded"

    return status
