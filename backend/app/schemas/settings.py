from pydantic import BaseModel


class SettingsResponse(BaseModel):
    llm_provider: str
    llm_api_key: str | None
    llm_model: str
    llm_base_url: str
    music_provider: str
    music_api_key: str | None
    music_model: str
    search_provider: str | None
    search_api_key: str | None

    model_config = {"from_attributes": True}


class SettingsUpdate(BaseModel):
    llm_provider: str | None = None
    llm_api_key: str | None = None
    llm_model: str | None = None
    llm_base_url: str | None = None
    music_provider: str | None = None
    music_api_key: str | None = None
    music_model: str | None = None
    search_provider: str | None = None
    search_api_key: str | None = None
