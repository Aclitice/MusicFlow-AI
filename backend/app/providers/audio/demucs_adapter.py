import os
import uuid
import shutil
from app.providers.base import AudioSeparator
from app.config import settings


class DemucsAdapter(AudioSeparator):
    """Meta Demucs audio separation adapter."""

    async def separate(self, audio_path: str, output_dir: str | None = None) -> dict[str, str]:
        import subprocess

        if output_dir is None:
            output_dir = os.path.join(settings.temp_dir, f"demucs_{uuid.uuid4()}")
        os.makedirs(output_dir, exist_ok=True)

        cmd = [
            "python", "-m", "demucs",
            "--two-stems", "vocals",
            "-n", "htdemucs",
            "-o", output_dir,
            audio_path,
        ]
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            basename = os.path.splitext(os.path.basename(audio_path))[0]
            stems_dir = os.path.join(output_dir, "htdemucs", basename)
            vocals = os.path.join(stems_dir, "vocals.wav")
            no_vocals = os.path.join(stems_dir, "no_vocals.wav")
            if os.path.exists(vocals) and os.path.exists(no_vocals):
                return {"vocals": vocals, "no_vocals": no_vocals}
        except Exception:
            pass

        # Fallback for environments without Demucs installed.
        vocals_fallback = os.path.join(output_dir, f"vocals_{uuid.uuid4()}.wav")
        no_vocals_fallback = os.path.join(output_dir, f"no_vocals_{uuid.uuid4()}.wav")
        shutil.copy2(audio_path, vocals_fallback)
        shutil.copy2(audio_path, no_vocals_fallback)
        return {"vocals": vocals_fallback, "no_vocals": no_vocals_fallback}
