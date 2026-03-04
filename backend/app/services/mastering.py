"""Audio mastering pipeline using Spotify's pedalboard library."""

import numpy as np
import soundfile as sf


def master_audio(
    input_path: str,
    output_path: str,
    reverb_room_size: float = 0.2,
    reverb_wet: float = 0.1,
) -> str:
    """Apply mastering chain to an audio file.

    Chain: HPF -> Compressor -> Reverb -> Gain -> Limiter
    """
    from pedalboard import (
        Pedalboard,
        HighpassFilter,
        Compressor,
        Reverb,
        Gain,
        Limiter,
    )

    audio, sample_rate = sf.read(input_path)

    if audio.ndim == 1:
        audio = np.stack([audio, audio], axis=-1)

    board = Pedalboard([
        HighpassFilter(cutoff_frequency_hz=30.0),
        Compressor(threshold_db=-16.0, ratio=4.0, attack_ms=10.0, release_ms=100.0),
        Reverb(room_size=reverb_room_size, wet_level=reverb_wet),
        Gain(gain_db=2.0),
        Limiter(threshold_db=-1.0),
    ])

    processed = board(audio.T.astype(np.float32), sample_rate)
    processed = processed.T

    sf.write(output_path, processed, sample_rate)
    return output_path
