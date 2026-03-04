import httpx
from typing import Optional
from app.providers.base import MusicGenProvider


class SunoAdapter(MusicGenProvider):
    """Suno API adapter for cloud music generation.

    Note: Suno's API is not officially public. This adapter is a placeholder
    for when an official API becomes available or for unofficial API wrappers.
    """

    BASE_URL = "https://api.suno.ai"

    def __init__(self, api_key: str):
        self.api_key = api_key

    async def generate(
        self,
        prompt: str,
        duration_sec: int = 15,
        reference_audio: Optional[bytes] = None,
    ) -> bytes:
        async with httpx.AsyncClient(timeout=300) as client:
            resp = await client.post(
                f"{self.BASE_URL}/v1/generate",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "prompt": prompt,
                    "duration": duration_sec,
                    "make_instrumental": reference_audio is None,
                },
            )
            resp.raise_for_status()
            data = resp.json()

            audio_url = data.get("audio_url", "")
            audio_resp = await client.get(audio_url)
            return audio_resp.content

    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(
                    f"{self.BASE_URL}/v1/status",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                )
                return resp.status_code == 200
        except Exception:
            return False
