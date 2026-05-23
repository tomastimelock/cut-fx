# Filepath: src/cut_fx/engines/ffmpeg/motion.py
# Condensed Description: Map the four motion bases to ffmpeg xfade transition names.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: None
# Exposes: MOTION_BASES, slide, push, pull, wipe
# Configuration: N/A

from __future__ import annotations

MOTION_BASES: list[str] = ["slide", "push", "pull", "wipe"]

_DIRECTION_SLIDE: dict[str, str] = {
    "left": "slideleft",
    "right": "slideright",
    "up": "slideup",
    "down": "slidedown",
}

_DIRECTION_PUSH: dict[str, str] = {
    "left": "coverleft",
    "right": "coverright",
    "up": "coverup",
    "down": "coverdown",
}

_DIRECTION_PULL: dict[str, str] = {
    "left": "revealleft",
    "right": "revealright",
    "up": "revealup",
    "down": "revealdown",
}

_ANGLE_WIPE: dict[int, str] = {
    0: "wiperight",
    90: "wipeup",
    180: "wipeleft",
    270: "wipedown",
}


def slide(params: dict) -> str:
    """Return xfade name for slide base."""
    direction = params.get("direction", "right")
    return _DIRECTION_SLIDE.get(direction, "slideright")


def push(params: dict) -> str:
    """Return xfade name for push base."""
    direction = params.get("direction", "right")
    return _DIRECTION_PUSH.get(direction, "coverright")


def pull(params: dict) -> str:
    """Return xfade name for pull base."""
    direction = params.get("direction", "right")
    return _DIRECTION_PULL.get(direction, "revealright")


def wipe(params: dict) -> str:
    """Return xfade name for wipe base using params['angle']."""
    angle = int(params.get("angle", 0)) % 360
    cardinals = list(_ANGLE_WIPE.keys())
    nearest = min(cardinals, key=lambda c: min(abs(angle - c), 360 - abs(angle - c)))
    return _ANGLE_WIPE[nearest]
