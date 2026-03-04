from app.models import UserSettings
from app.providers.base import LLMProvider, MusicGenProvider, VoiceProvider, AudioSeparator, SearchProvider
from app.utils.crypto import decrypt_key


class ProviderRouter:
    """Routes to the correct provider based on user settings."""

    def get_llm(self, settings: UserSettings) -> LLMProvider:
        match settings.llm_provider:
            case "ollama":
                from app.providers.llm.ollama_adapter import OllamaAdapter
                return OllamaAdapter(settings.llm_base_url, settings.llm_model)
            case "openai":
                from app.providers.llm.openai_adapter import OpenAIAdapter
                key = decrypt_key(settings.llm_api_key) if settings.llm_api_key else ""
                return OpenAIAdapter(key, settings.llm_model)
            case "claude":
                from app.providers.llm.claude_adapter import ClaudeAdapter
                key = decrypt_key(settings.llm_api_key) if settings.llm_api_key else ""
                return ClaudeAdapter(key, settings.llm_model)
            case "deepseek":
                from app.providers.llm.deepseek_adapter import DeepSeekAdapter
                key = decrypt_key(settings.llm_api_key) if settings.llm_api_key else ""
                return DeepSeekAdapter(key, settings.llm_model)
            case _:
                from app.providers.llm.ollama_adapter import OllamaAdapter
                return OllamaAdapter()

    def get_music(self, settings: UserSettings) -> MusicGenProvider:
        match settings.music_provider:
            case "musicgen_local":
                from app.providers.music.musicgen_adapter import MusicGenLocalAdapter
                return MusicGenLocalAdapter(settings.music_model)
            case "suno":
                from app.providers.music.suno_adapter import SunoAdapter
                key = decrypt_key(settings.music_api_key) if settings.music_api_key else ""
                return SunoAdapter(key)
            case _:
                from app.providers.music.musicgen_adapter import MusicGenLocalAdapter
                return MusicGenLocalAdapter()

    def get_voice(self) -> VoiceProvider:
        from app.providers.voice.rvc_adapter import RVCAdapter
        return RVCAdapter()

    def get_separator(self) -> AudioSeparator:
        from app.providers.audio.demucs_adapter import DemucsAdapter
        return DemucsAdapter()

    def get_search(self, settings: UserSettings) -> SearchProvider | None:
        if not settings.search_provider:
            return None

        match settings.search_provider:
            case "serper":
                from app.providers.search.serper_adapter import SerperAdapter
                key = decrypt_key(settings.search_api_key) if settings.search_api_key else ""
                return SerperAdapter(key)
            case _:
                return None


provider_router = ProviderRouter()
