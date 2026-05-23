# Filepath: src/cut_fx/engines/procedural/frame_iterator.py
# Condensed Description: Read and write video frames via OpenCV; re-encode output with ffmpeg.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: cut_fx.exceptions / External: cv2, numpy, subprocess (stdlib)
# Exposes: iter_frames, get_fps, write_frames
# Configuration: N/A

from __future__ import annotations

import logging
import os
import subprocess
from pathlib import Path

import cv2
import numpy as np

from cut_fx.exceptions import EngineUnavailable

logger = logging.getLogger(__name__)


def iter_frames(path: Path) -> list[np.ndarray]:
    """Read all frames from a video file as BGR uint8 numpy arrays."""
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise EngineUnavailable("procedural", f"opencv could not open file: {path}")
    frames: list[np.ndarray] = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frames.append(frame)
    cap.release()
    if not frames:
        raise EngineUnavailable("procedural", f"no frames decoded from: {path}")
    return frames


def get_fps(path: Path) -> float:
    """Return the frame rate of a video file."""
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    cap.release()
    return float(fps)


def write_frames(frames: list[np.ndarray], output: Path, fps: float) -> None:
    """Write BGR frames to an MP4, then re-encode to h264/yuv420p with ffmpeg."""
    h, w = frames[0].shape[:2]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    tmp_raw = Path(str(output) + ".raw.mp4")
    writer = cv2.VideoWriter(str(tmp_raw), fourcc, fps, (w, h))
    for frame in frames:
        writer.write(frame)
    writer.release()

    tmp_enc = Path(str(output) + ".enc.mp4")
    result = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(tmp_raw),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(tmp_enc),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        logger.warning(f"ffmpeg re-encode failed: {result.stderr.strip()}")
        tmp_raw.replace(output)
        return

    try:
        tmp_raw.unlink(missing_ok=True)
    except OSError:
        pass

    os.replace(str(tmp_enc), str(output))
