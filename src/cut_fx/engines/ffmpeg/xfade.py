# Filepath: src/cut_fx/engines/ffmpeg/xfade.py
# Condensed Description: Enumerate known ffmpeg xfade transition names and provide lookup helpers.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: cut_fx.engines.ffmpeg.filter_builder / External: None
# Exposes: XFADE_TRANSITIONS, is_valid_xfade, xfade_for_base
# Configuration: N/A

from __future__ import annotations

XFADE_TRANSITIONS: list[str] = [
    "fade",
    "wipeleft",
    "wiperight",
    "wipeup",
    "wipedown",
    "slideleft",
    "slideright",
    "slideup",
    "slidedown",
    "circlecrop",
    "rectcrop",
    "distance",
    "fadeblack",
    "fadewhite",
    "fadegrays",
    "pixelize",
    "diagtl",
    "diagtr",
    "diagbl",
    "diagbr",
    "hlslice",
    "hrslice",
    "vuslice",
    "vdslice",
    "dissolve",
    "hblur",
    "squeezev",
    "squeezeh",
    "zoomin",
    "hlwind",
    "hrwind",
    "vuwind",
    "vdwind",
    "coverup",
    "coverleft",
    "coverright",
    "coverdown",
    "revealleft",
    "revealright",
    "revealup",
    "revealdown",
    "radial",
    "smoothleft",
    "smoothright",
    "smoothup",
    "smoothdown",
]

_XFADE_SET: frozenset[str] = frozenset(XFADE_TRANSITIONS)


def is_valid_xfade(name: str) -> bool:
    """Return True if name is a known xfade transition."""
    return name in _XFADE_SET


def xfade_for_base(base: str, params: dict) -> str:
    """Return the xfade name for a given base and params."""
    from cut_fx.engines.ffmpeg.filter_builder import build_xfade_name

    return build_xfade_name(base, params)
