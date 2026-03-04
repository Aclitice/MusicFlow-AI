from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base
from app.models.base import TimestampMixin


class UserSettings(Base, TimestampMixin):
    __tablename__ = "user_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)

    # LLM provider (default: Ollama local)
    llm_provider: Mapped[str] = mapped_column(String(50), default="ollama")
    llm_api_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    llm_model: Mapped[str] = mapped_column(String(100), default="qwen2.5:7b")
    llm_base_url: Mapped[str] = mapped_column(
        String(500), default="http://ollama:11434"
    )

    # Music generation provider (default: MusicGen local)
    music_provider: Mapped[str] = mapped_column(String(50), default="musicgen_local")
    music_api_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    music_model: Mapped[str] = mapped_column(
        String(200), default="facebook/musicgen-small"
    )

    # Web search provider (disabled by default)
    search_provider: Mapped[str | None] = mapped_column(String(50), nullable=True)
    search_api_key: Mapped[str | None] = mapped_column(Text, nullable=True)
