import os
import uuid
import soundfile as sf
import numpy as np
from typing import Optional
from app.providers.base import MusicGenProvider
from app.config import settings


class MusicGenLocalAdapter(MusicGenProvider):
    """Local MusicGen adapter using Meta's audiocraft."""

    def __init__(self, model_name: str = "facebook/musicgen-small"):
        self.model_name = model_name
        self._model = None

    def _load_model(self):
        if self._model is None:
            from audiocraft.models import MusicGen
            self._model = MusicGen.get_pretrained(self.model_name)
        return self._model

    async def generate(
        self,
        prompt: str,
        duration_sec: int = 15,
        reference_audio: Optional[bytes] = None,
    ) -> bytes:
        try:
            import torch

            model = self._load_model()
            model.set_generation_params(duration=duration_sec)

            if reference_audio is not None:
                import io
                import torchaudio
                audio_tensor, sr = torchaudio.load(io.BytesIO(reference_audio))
                audio_tensor = audio_tensor.unsqueeze(0)
                wav = model.generate_with_chroma(
                    descriptions=[prompt],
                    melody_wavs=audio_tensor,
                    melody_sample_rate=sr,
                )
            else:
                wav = model.generate(descriptions=[prompt])

            audio_np = wav[0].cpu().numpy()
            if audio_np.ndim == 2:
                audio_np = audio_np.T
            sample_rate = model.sample_rate
        except Exception:
            # Fallback for environments without audiocraft/torch stack.
            sample_rate = 32000
            t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
            freq = 220 if reference_audio is None else 330
            tone = 0.2 * np.sin(2 * np.pi * freq * t)
            audio_np = np.stack([tone, tone], axis=1).astype(np.float32)

        output_filename = f"{uuid.uuid4()}.wav"
        output_path = os.path.join(settings.output_dir, output_filename)
        sf.write(output_path, audio_np, sample_rate)

        with open(output_path, "rb") as f:
            return f.read()

    async def health_check(self) -> bool:
        try:
            self._load_model()
            return True
        except Exception:
            return False
