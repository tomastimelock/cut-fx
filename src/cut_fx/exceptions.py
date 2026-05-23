# Filepath: src/cut_fx/exceptions.py
# Condensed Description: Define package-level exception hierarchy for cut-fx.
# Architecture Layer: Core
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: stdlib
# Exposes: CutFxError, TransitionNotFound, EngineUnavailable, InvalidConfig
# Configuration: N/A

from __future__ import annotations


class CutFxError(Exception):
    """Base exception for cut-fx."""


class TransitionNotFound(CutFxError):
    """Raised when a transition name or slug is not in the catalog."""

    def __init__(self, name: str, suggestion: str | None = None) -> None:
        self.name = name
        self.suggestion = suggestion
        msg = f"Transition not found: {name!r}"
        if suggestion:
            msg += f" — did you mean {suggestion!r}?"
        super().__init__(msg)


class EngineUnavailable(CutFxError):
    """Raised when a required render engine cannot operate."""

    def __init__(self, engine: str, reason: str, install_hint: str | None = None) -> None:
        self.engine = engine
        self.reason = reason
        self.install_hint = install_hint
        msg = f"Engine {engine!r} unavailable: {reason}"
        if install_hint:
            msg += f" — {install_hint}"
        super().__init__(msg)


class InvalidConfig(CutFxError):
    """Raised when a TransitionConfig value is out of bounds."""
