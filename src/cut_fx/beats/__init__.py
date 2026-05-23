# Filepath: src/cut_fx/beats/__init__.py
# Condensed Description: Re-export beat detection and beat-aligned placement utilities.
# Architecture Layer: Beats
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.beats.detector, cut_fx.beats.placer / External: None
# Exposes: detect_beats, transitions_on_beats
# Configuration: N/A

from __future__ import annotations

from cut_fx.beats.detector import detect_beats
from cut_fx.beats.placer import transitions_on_beats

__all__ = ["detect_beats", "transitions_on_beats"]
