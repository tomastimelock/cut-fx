# Filepath: src/cut_fx/__init__.py
# Condensed Description: Package entry point; re-exports public API and version.
# Architecture Layer: Package
# Environment: Local
# Script Hierarchy: Top
# Dependencies: Internal: cut_fx.api / External: None
# Exposes: __version__, apply_transition, apply_sequence, list_transitions, list_categories, get_transition_info, TransitionConfig
# Configuration: N/A

from __future__ import annotations

__version__ = "0.1.1"

from cut_fx.api import (
    apply_sequence,
    apply_transition,
    get_transition_info,
    list_categories,
    list_transitions,
)

__all__ = [
    "__version__",
    "apply_transition",
    "apply_sequence",
    "list_transitions",
    "list_categories",
    "get_transition_info",
    "TransitionConfig",
]


def __getattr__(name: str) -> object:
    """Lazy-load optional names to avoid ImportError at package import."""
    if name == "TransitionConfig":
        from cut_fx.config import TransitionConfig  # noqa: PLC0415

        return TransitionConfig
    raise AttributeError(f"module 'cut_fx' has no attribute {name!r}")
