import subprocess
import os
from pathlib import Path
from app.config import settings


def normalize_audio(input_path: str, output_path: str | None = None) -> str:
    """Convert any audio to WAV 44100Hz 16-bit stereo via ffmpeg."""
    if output_path is None:
        stem = Path(input_path).stem
        output_path = os.path.join(settings.temp_dir, f"{stem}_normalized.wav")

    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-ar", "44100", "-ac", "2", "-sample_fmt", "s16",
        output_path,
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    return output_path


def get_audio_duration(file_path: str) -> float:
    """Get duration in seconds using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        file_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(result.stdout.strip())


def mix_audio_files(file_paths: list[str], output_path: str, crossfade_sec: float = 0.5) -> str:
    """Concatenate audio files with crossfade using ffmpeg."""
    if len(file_paths) == 1:
        cmd = ["ffmpeg", "-y", "-i", file_paths[0], "-c", "copy", output_path]
        subprocess.run(cmd, capture_output=True, check=True)
        return output_path

    filter_parts = []
    inputs = []
    for i, fp in enumerate(file_paths):
        inputs.extend(["-i", fp])

    n = len(file_paths)
    if n == 2:
        filter_str = f"[0][1]acrossfade=d={crossfade_sec}:c1=tri:c2=tri[out]"
    else:
        filter_str = f"[0][1]acrossfade=d={crossfade_sec}:c1=tri:c2=tri[a01];"
        for i in range(2, n - 1):
            prev = f"a{str(i-2).zfill(2)}{str(i-1).zfill(2)}"
            curr = f"a{str(i-1).zfill(2)}{str(i).zfill(2)}"
            filter_str += f"[{prev}][{i}]acrossfade=d={crossfade_sec}:c1=tri:c2=tri[{curr}];"
        prev = f"a{str(n-3).zfill(2)}{str(n-2).zfill(2)}"
        filter_str += f"[{prev}][{n-1}]acrossfade=d={crossfade_sec}:c1=tri:c2=tri[out]"

    cmd = ["ffmpeg", "-y"] + inputs + ["-filter_complex", filter_str, "-map", "[out]", output_path]
    subprocess.run(cmd, capture_output=True, check=True)
    return output_path
