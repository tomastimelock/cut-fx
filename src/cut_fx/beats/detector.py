# Filepath: src/cut_fx/beats/detector.py
# Condensed Description: Detect beat timestamps in an audio file using librosa.
# Architecture Layer: Beats
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.exceptions / External: librosa (optional)
# Exposes: detect_beats
# Configuration: N/A

from __future__ import annotations

import logging
from pathlib import Path

from cut_fx.exceptions import EngineUnavailable

_log = logging.getLogger(__name__)


def detect_beats(audio_path: str | Path) -> list[float]:
    """Detect beat timestamps in seconds from an audio file.

    Args:
        audio_path: Path to any audio file supported by librosa/soundfile.

    Returns:
        Sorted list of beat timestamps in seconds.

    Raises:
        EngineUnavailable: When librosa is not installed.
    """
    try:
        import librosa  # noqa: PLC0415
    except ImportError as exc:
        raise EngineUnavailable(
            "beats",
            "librosa is not installed",
            "pip install cut-fx[beats]",
        ) from exc

    audio_path = Path(audio_path)
    _log.debug(f"Loading audio for beat detection: {audio_path}")

    y, sr = librosa.load(str(audio_path), sr=None)
    _tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    beat_times: list[float] = sorted(float(t) for t in librosa.frames_to_time(beat_frames, sr=sr))

    _log.debug(f"Detected {len(beat_times)} beats, tempo={float(_tempo):.1f} BPM")
    return beat_times
