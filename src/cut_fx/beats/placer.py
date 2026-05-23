# Filepath: src/cut_fx/beats/placer.py
# Condensed Description: Place transitions at beat timestamps and concatenate clips to output.
# Architecture Layer: Beats
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.beats.detector, cut_fx.api / External: None
# Exposes: transitions_on_beats
# Configuration: N/A

from __future__ import annotations

import logging
import statistics
from pathlib import Path

_log = logging.getLogger(__name__)


def transitions_on_beats(
    clips: list[str | Path],
    audio: str | Path,
    transitions: list[str],
    output: str | Path,
    beats: list[float] | None = None,
) -> Path:
    """Place transitions at beat timestamps and concatenate clips to output.

    Detects beats automatically when ``beats`` is omitted. Cycles through the
    ``transitions`` list if it is shorter than the number of required cuts
    (``len(clips) - 1``).

    Args:
        clips: Ordered list of video clip paths.
        audio: Path to the audio file used for beat detection.
        transitions: One or more transition names (slugs or display names).
        output: Destination path for the concatenated result.
        beats: Pre-computed beat timestamps in seconds. Detected from ``audio``
            when None.

    Returns:
        Resolved Path to the written output file.

    Raises:
        ValueError: When fewer than 2 clips are provided.
        EngineUnavailable: When librosa is missing and beats must be detected.
    """
    if len(clips) < 2:
        raise ValueError("transitions_on_beats requires at least 2 clips")

    if beats is None:
        from cut_fx.beats.detector import detect_beats  # noqa: PLC0415

        beats = detect_beats(audio)
        _log.debug(f"Auto-detected {len(beats)} beats from {audio}")

    n_transitions = len(clips) - 1

    # Use median beat interval as the overlap duration for all transitions
    overlap_seconds: float = 0.5
    if len(beats) >= 2:
        intervals = [beats[i + 1] - beats[i] for i in range(len(beats) - 1)]
        overlap_seconds = round(min(statistics.median(intervals) * 0.5, 1.0), 3)
        _log.debug(f"Median beat interval={statistics.median(intervals):.3f}s, overlap={overlap_seconds}s")

    # Cycle transitions list to cover all required cuts
    resolved_transitions = [transitions[i % len(transitions)] for i in range(n_transitions)]

    # Lazy import to avoid circular dependency at module load time
    from cut_fx.api import apply_sequence  # noqa: PLC0415

    return apply_sequence(
        clips=list(clips),
        transitions=resolved_transitions,
        output=output,
        default_overlap=overlap_seconds,
    )
