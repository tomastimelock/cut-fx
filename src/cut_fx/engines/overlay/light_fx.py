# Filepath: src/cut_fx/engines/overlay/light_fx.py
# Condensed Description: Build overlay spec dicts for light-effect transition bases.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: stdlib (pathlib)
# Exposes: LIGHT_FX_BASES, flash, glow, streak, lens, burst
# Configuration: N/A

from __future__ import annotations

from pathlib import Path

_TEMPLATES = Path(__file__).parent / "templates"

LIGHT_FX_BASES: list[str] = ["flash", "glow", "streak", "lens", "burst"]


def flash(params: dict[str, object]) -> dict[str, object]:
    """White flash overlay spec."""
    return {
        "template": _TEMPLATES / "flash.html",
        "css_vars": {
            "color": params.get("color", "#FFFFFF"),
            "intensity": params.get("intensity", 1.0),
        },
    }


def glow(params: dict[str, object]) -> dict[str, object]:
    """Radial glow overlay spec."""
    return {
        "template": _TEMPLATES / "burst.html",
        "css_vars": {
            "color": params.get("color", "#FFFFFF"),
            "radius": params.get("radius", 20),
            "intensity": 0.7,
        },
    }


def streak(params: dict[str, object]) -> dict[str, object]:
    """Light streak overlay spec."""
    return {
        "template": _TEMPLATES / "streak.html",
        "css_vars": {
            "color": params.get("color", "#FFFFFF"),
            "count": params.get("count", 3),
        },
    }


def lens(params: dict[str, object]) -> dict[str, object]:
    """Lens flare overlay spec."""
    return {
        "template": _TEMPLATES / "burst.html",
        "css_vars": {
            "color": params.get("color", "#FFFFFF"),
            "intensity": 1.2,
            "flares": params.get("flares", 4),
        },
    }


def burst(params: dict[str, object]) -> dict[str, object]:
    """Radial burst overlay spec."""
    return {
        "template": _TEMPLATES / "burst.html",
        "css_vars": {
            "color": params.get("color", "#FFFFFF"),
            "intensity": params.get("intensity", 1.0),
        },
    }
