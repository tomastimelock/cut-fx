# Filepath: src/cut_fx/engines/ffmpeg/optical_blur.py
# Condensed Description: Map the three optical-blur bases to ffmpeg xfade transition names.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: None
# Exposes: OPTICAL_BLUR_BASES, zoom_blur, directional_blur, focus_blur
# Configuration: N/A

from __future__ import annotations

OPTICAL_BLUR_BASES: list[str] = ["zoom_blur", "directional_blur", "focus_blur"]

_DIRECTION_SMOOTH: dict[str, str] = {
    "left": "smoothleft",
    "right": "smoothright",
    "up": "smoothup",
    "down": "smoothdown",
}


def zoom_blur(params: dict) -> str:  # noqa: ARG001
    """Return 'zoomin'."""
    return "zoomin"


def directional_blur(params: dict) -> str:
    """Return smooth* xfade name based on params['direction']."""
    direction = params.get("direction", "right")
    return _DIRECTION_SMOOTH.get(direction, "smoothright")


def focus_blur(params: dict) -> str:  # noqa: ARG001
    """Return 'hblur'."""
    return "hblur"
