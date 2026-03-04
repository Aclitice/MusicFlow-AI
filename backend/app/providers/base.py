from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str


class LLMProvider(ABC):
    """Abstract interface for LLM providers (lyrics, analysis, arrangement)."""

    @abstractmethod
    async def chat(
        self,
        system_prompt: str,
        user_message: str,
        temperature: float = 0.7,
    ) -> str:
        ...

    @abstractmethod
    async def health_check(self) -> bool:
        ...


class MusicGenProvider(ABC):
    """Abstract interface for music generation providers."""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        duration_sec: int = 15,
        reference_audio: Optional[bytes] = None,
    ) -> bytes:
        ...

    @abstractmethod
    async def health_check(self) -> bool:
        ...


class VoiceProvider(ABC):
    """Abstract interface for voice conversion."""

    @abstractmethod
    async def convert(
        self,
        audio_path: str,
        model_path: str,
        transpose: int = 0,
        index_path: Optional[str] = None,
    ) -> str:
        """Returns path to converted audio file."""
        ...


class AudioSeparator(ABC):
    """Abstract interface for stem separation."""

    @abstractmethod
    async def separate(self, audio_path: str, output_dir: str) -> dict[str, str]:
        """Returns dict mapping stem names to file paths."""
        ...


class SearchProvider(ABC):
    """Abstract interface for web search."""

    @abstractmethod
    async def search(self, query: str, num_results: int = 5) -> list[SearchResult]:
        ...
