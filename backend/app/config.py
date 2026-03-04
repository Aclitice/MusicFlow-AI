from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://musicflow:musicflow_dev@localhost:5432/musicflow"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_default_model: str = "qwen2.5:7b"

    # Local music model
    musicgen_model: str = "facebook/musicgen-small"

    # File storage
    upload_dir: str = "./data/uploads"
    output_dir: str = "./data/outputs"
    model_dir: str = "./data/models"
    temp_dir: str = "./data/temp"

    # Security
    encryption_key: str = "placeholder-generate-a-real-fernet-key"

    # Backend
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    cors_origins: list[str] = ["http://localhost:3000"]

    model_config = {"env_file": ".env", "extra": "ignore"}

    def ensure_dirs(self) -> None:
        for d in [self.upload_dir, self.output_dir, self.model_dir, self.temp_dir]:
            Path(d).mkdir(parents=True, exist_ok=True)


settings = Settings()
