# Filepath: src/cut_fx/engines/ffmpeg/grid_card.py
# Condensed Description: Map the three grid/card bases to ffmpeg xfade transition names.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: None
# Exposes: GRID_CARD_BASES, grid_split, card_flip, cube_rotate
# Configuration: N/A

from __future__ import annotations

GRID_CARD_BASES: list[str] = ["grid_split", "card_flip", "cube_rotate"]

_DIRECTION_CUBE: dict[str, str] = {
    "left": "diagtl",
    "right": "diagtr",
    "up": "diagtl",
    "down": "diagbr",
}


def grid_split(params: dict) -> str:  # noqa: ARG001
    """Return 'pixelize'."""
    return "pixelize"


def card_flip(params: dict) -> str:  # noqa: ARG001
    """Return 'squeezev'."""
    return "squeezev"


def cube_rotate(params: dict) -> str:
    """Return diagtl or diagtr based on params['direction']."""
    direction = params.get("direction", "right")
    return _DIRECTION_CUBE.get(direction, "diagtr")
