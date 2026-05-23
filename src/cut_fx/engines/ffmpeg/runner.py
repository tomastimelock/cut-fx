# Filepath: src/cut_fx/engines/ffmpeg/runner.py
# Condensed Description: Subprocess wrappers for ffprobe and ffmpeg; hardware encoder selection.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: cut_fx.hardware, cut_fx.exceptions / External: stdlib (subprocess)
# Exposes: probe_duration, has_audio_stream, run_ffmpeg, select_hw_encoder
# Configuration: N/A

from __future__ import annotations

import logging
import subprocess
from pathlib import Path

from cut_fx.exceptions import EngineUnavailable

_log = logging.getLogger(__name__)

_SW_FALLBACK: dict[str, str] = {"h264": "libx264", "hevc": "libx265"}


def probe_duration(path: Path) -> float:
    """Return video duration in seconds via ffprobe."""
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError as exc:
        raise EngineUnavailable(
            "ffmpeg",
            "ffprobe not found on PATH",
            install_hint="install ffmpeg and ensure it is on your PATH",
        ) from exc
    return float(result.stdout.strip())


def has_audio_stream(path: Path) -> bool:
    """Return True if the file contains at least one audio stream."""
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-select_streams",
                "a",
                "-of",
                "default=noprint_wrappers=1",
                str(path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError as exc:
        raise EngineUnavailable(
            "ffmpeg",
            "ffprobe not found on PATH",
            install_hint="install ffmpeg and ensure it is on your PATH",
        ) from exc
    return bool(result.stdout.strip())


def run_ffmpeg(cmd: list[str]) -> None:
    """Execute ffmpeg command list; raise EngineUnavailable on failure."""
    _log.debug("ffmpeg cmd: %s", " ".join(cmd))
    try:
        result = subprocess.run(cmd, capture_output=True, check=False)
    except FileNotFoundError as exc:
        raise EngineUnavailable(
            "ffmpeg",
            "ffmpeg not found on PATH",
            install_hint="install ffmpeg and ensure it is on your PATH",
        ) from exc
    if result.returncode != 0:
        tail = result.stderr.decode(errors="replace")[-500:]
        raise EngineUnavailable("ffmpeg", f"ffmpeg exited {result.returncode}: {tail}")


def select_hw_encoder(codec: str = "h264", gpu_policy: str = "auto") -> str:
    """Return the best available encoder name given codec and gpu_policy."""
    from cut_fx.hardware import ffmpeg_caps, select_encoder

    fallback = _SW_FALLBACK.get(codec, "libx264")

    if gpu_policy == "off":
        return fallback

    caps = ffmpeg_caps()

    if gpu_policy == "force":
        encoder = select_encoder(caps, codec)
        if encoder == fallback:
            raise EngineUnavailable(
                "ffmpeg",
                f"gpu='force' requested but no hardware encoder found for {codec!r}",
                install_hint="use gpu='auto' to fall back to software encoding",
            )
        return encoder

    return select_encoder(caps, codec)
