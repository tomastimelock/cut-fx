# Filepath: src/cut_fx/engines/__init__.py
# Condensed Description: Re-export Engine ABC and RenderResult; sub-engine imports are lazy.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.engines.base / External: None
# Exposes: Engine, RenderResult
# Configuration: N/A

from __future__ import annotations

from cut_fx.engines.base import Engine, RenderResult

__all__ = ["Engine", "RenderResult"]
