import os
import shutil
import uuid
from pathlib import Path
from fastapi import UploadFile

from app.config import settings


async def save_upload(file: UploadFile, subdir: str = "") -> str:
    """Save an uploaded file and return its path relative to upload_dir."""
    ext = Path(file.filename or "audio.wav").suffix
    filename = f"{uuid.uuid4()}{ext}"
    dest_dir = os.path.join(settings.upload_dir, subdir)
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = os.path.join(dest_dir, filename)

    with open(dest_path, "wb") as f:
        content = await file.read()
        f.write(content)

    return dest_path


def get_output_path(filename: str) -> str:
    """Get full path for an output file."""
    return os.path.join(settings.output_dir, filename)


def resolve_audio_path(path_or_filename: str) -> str:
    """Resolve an audio path from absolute path or known data directories."""
    if os.path.isabs(path_or_filename):
        return path_or_filename

    candidates = [
        os.path.join(settings.output_dir, path_or_filename),
        os.path.join(settings.upload_dir, path_or_filename),
        os.path.join(settings.temp_dir, path_or_filename),
        os.path.join("./data", path_or_filename),
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return candidates[0]


def expose_temp_file(file_path: str, prefix: str) -> str:
    """Copy internal file to output dir and return public filename."""
    ext = Path(file_path).suffix or ".wav"
    filename = f"{prefix}_{uuid.uuid4()}{ext}"
    out_path = os.path.join(settings.output_dir, filename)
    os.makedirs(settings.output_dir, exist_ok=True)
    shutil.copy2(file_path, out_path)
    return filename


def cleanup_temp() -> None:
    """Remove all files in temp directory."""
    temp = Path(settings.temp_dir)
    if temp.exists():
        shutil.rmtree(temp)
        temp.mkdir(parents=True, exist_ok=True)
