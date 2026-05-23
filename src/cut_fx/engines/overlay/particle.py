# Filepath: src/cut_fx/engines/overlay/particle.py
# Condensed Description: Build overlay spec dicts for particle-effect transition bases.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: stdlib (pathlib)
# Exposes: PARTICLE_BASES, sparks, dust, bubbles
# Configuration: N/A

from __future__ import annotations

from pathlib import Path

_TEMPLATES = Path(__file__).parent / "templates"

PARTICLE_BASES: list[str] = ["sparks", "dust", "bubbles"]


def sparks(params: dict[str, object]) -> dict[str, object]:
    """Spark particle overlay spec."""
    return {
        "template": _TEMPLATES / "particle_sparks.html",
        "css_vars": {
            "color": params.get("color", "#FFAA00"),
            "count": params.get("count", 30),
        },
    }


def dust(params: dict[str, object]) -> dict[str, object]:
    """Dust particle overlay spec."""
    return {
        "template": _TEMPLATES / "particle_sparks.html",
        "css_vars": {
            "color": params.get("color", "#C8A060"),
            "count": int(float(str(params.get("density", 0.4))) * 50),
            "size": 3,
        },
    }


def bubbles(params: dict[str, object]) -> dict[str, object]:
    """Bubble particle overlay spec."""
    return {
        "template": _TEMPLATES / "particle_sparks.html",
        "css_vars": {
            "color": params.get("color", "#88CCFF"),
            "count": params.get("count", 20),
            "shape": "circle",
        },
    }
