# Filepath: src/cut_fx/engines/ffmpeg/rotation.py
# Condensed Description: Map the three rotation bases to ffmpeg xfade transition names.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: None
# Exposes: ROTATION_BASES, flip, spin, tumble
# Configuration: N/A

from __future__ import annotations

ROTATION_BASES: list[str] = ["flip", "spin", "tumble"]


def flip(params: dict) -> str:
    """Return squeezev for horizontal axis, squeezeh for vertical."""
    axis = params.get("axis", "horizontal")
    return "squeezeh" if axis == "vertical" else "squeezev"


def spin(params: dict) -> str:  # noqa: ARG001
    """Return 'radial'."""
    return "radial"


def tumble(params: dict) -> str:  # noqa: ARG001
    """Return 'diagtl'."""
    return "diagtl"
