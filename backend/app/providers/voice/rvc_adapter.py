import os
import uuid
import shutil
from typing import Optional
from app.providers.base import VoiceProvider
from app.config import settings


class RVCAdapter(VoiceProvider):
    """Local RVC v2 voice conversion adapter."""

    async def convert(
        self,
        audio_path: str,
        model_path: str,
        transpose: int = 0,
        index_path: Optional[str] = None,
    ) -> str:
        output_filename = f"rvc_{uuid.uuid4()}.wav"
        output_path = os.path.join(settings.output_dir, output_filename)
        try:
            try:
                from rvc_python import RVCInference
                rvc = RVCInference(device="cuda:0")
            except Exception:
                from rvc_python import RVCInference
                rvc = RVCInference(device="cpu")

            rvc.load_model(model_path, index_path=index_path)
            rvc.infer_file(
                input_path=audio_path,
                output_path=output_path,
                f0_up_key=transpose,
            )
        except Exception:
            # Fallback for environments without RVC runtime.
            shutil.copy2(audio_path, output_path)

        return output_path
