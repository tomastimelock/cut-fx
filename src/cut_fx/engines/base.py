# Filepath: src/cut_fx/engines/base.py
# Condensed Description: Define Engine ABC and RenderResult dataclass for all render backends.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: stdlib (abc, dataclasses, pathlib)
# Exposes: Engine, RenderResult
# Configuration: N/A

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from cut_fx.config import TransitionConfig


@dataclass
class RenderResult:
    """Result returned by every engine's render_transition call."""

    output_path: Path
    engine_used: str
    duration_seconds: float
    fallback_used: bool = field(default=False)


class Engine(ABC):
    """Abstract base for cut-fx render engines."""

    name: str = "base"

    @abstractmethod
    def render_transition(
        self,
        clip_a: Path | str,
        clip_b: Path | str,
        config: TransitionConfig,
        output: Path | str,
    ) -> RenderResult:
        """Render the transition overlap segment and return a RenderResult."""

    @classmethod
    def available(cls) -> bool:
        """Return True if engine can operate in the current environment."""
        return True
