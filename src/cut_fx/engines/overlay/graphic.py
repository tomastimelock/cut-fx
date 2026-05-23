# Filepath: src/cut_fx/engines/overlay/graphic.py
# Condensed Description: Build overlay spec dicts for graphic-stylized transition bases.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: stdlib (pathlib)
# Exposes: GRAPHIC_BASES, comic_cut, graffiti_slash
# Configuration: N/A

from __future__ import annotations

from pathlib import Path

_TEMPLATES = Path(__file__).parent / "templates"

GRAPHIC_BASES: list[str] = ["comic_cut", "graffiti_slash"]


def comic_cut(params: dict[str, object]) -> dict[str, object]:
    """Comic-book cut overlay spec."""
    return {
        "template": _TEMPLATES / "burst.html",
        "css_vars": {
            "color": "#000000",
            "style": params.get("style", "halftone"),
            "intensity": 1.0,
        },
    }


def graffiti_slash(params: dict[str, object]) -> dict[str, object]:
    """Graffiti slash streak overlay spec."""
    return {
        "template": _TEMPLATES / "streak.html",
        "css_vars": {
            "color": params.get("color", "#FF0000"),
            "count": 2,
            "width": 40,
        },
    }
