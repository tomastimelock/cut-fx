# Filepath: src/cut_fx/engines/overlay/shape_mask.py
# Condensed Description: Build overlay spec dicts for shape-mask transition bases.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: stdlib (pathlib)
# Exposes: SHAPE_MASK_BASES, circle, diamond, radial_mask, blast_door
# Configuration: N/A

from __future__ import annotations

from pathlib import Path

_TEMPLATES = Path(__file__).parent / "templates"

SHAPE_MASK_BASES: list[str] = ["circle", "diamond", "radial_mask", "blast_door"]


def circle(params: dict[str, object]) -> dict[str, object]:
    """Circle mask overlay spec."""
    return {
        "template": _TEMPLATES / "shape_circle.html",
        "css_vars": {
            "feather": params.get("feather", 0.2),
        },
    }


def diamond(params: dict[str, object]) -> dict[str, object]:
    """Diamond mask overlay spec (reuses circle template with polygon clip-path)."""
    return {
        "template": _TEMPLATES / "shape_circle.html",
        "css_vars": {
            "feather": params.get("feather", 0.2),
            "shape": "diamond",
        },
    }


def radial_mask(params: dict[str, object]) -> dict[str, object]:
    """Radial mask overlay spec."""
    return {
        "template": _TEMPLATES / "shape_circle.html",
        "css_vars": {
            "feather": params.get("feather", 0.3),
            "shape": "radial",
        },
    }


def blast_door(params: dict[str, object]) -> dict[str, object]:
    """Blast-door horizontal wipe overlay spec."""
    return {
        "template": _TEMPLATES / "flash.html",
        "css_vars": {
            "color": "#000000",
            "intensity": 0.8,
            "direction": params.get("direction", "horizontal"),
        },
    }
