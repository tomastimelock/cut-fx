# Filepath: src/cut_fx/catalog/loader.py
# Condensed Description: Load, cache, and query the transitions catalog JSON.
# Architecture Layer: Catalog
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: cut_fx.exceptions / External: stdlib (json, difflib, pathlib)
# Exposes: load_catalog, list_transitions, list_categories, get_transition_info
# Configuration: N/A

from __future__ import annotations

import difflib
import json
import logging
from pathlib import Path

from cut_fx.exceptions import TransitionNotFound

_log = logging.getLogger(__name__)

_DATA_PATH = Path(__file__).parent.parent / "data" / "transitions_catalog.json"

_CATALOG: dict | None = None


def load_catalog() -> dict:
    """Load and cache transitions_catalog.json."""
    global _CATALOG
    if _CATALOG is None:
        with _DATA_PATH.open("r", encoding="utf-8") as f:
            _CATALOG = json.load(f)
        _log.debug(f"Loaded catalog with {len(_CATALOG['transitions'])} entries from {_DATA_PATH}")
    return _CATALOG


def list_transitions(category: str | None = None) -> list[str]:
    """Return display names of all transitions; optionally filter by category slug."""
    catalog = load_catalog()
    transitions = catalog["transitions"]
    if category is not None:
        transitions = [t for t in transitions if category in t.get("categories", [])]
    return [t["name"] for t in transitions]


def list_categories() -> list[str]:
    """Return the 11 category names from catalog['categories']."""
    return load_catalog()["categories"]


def get_transition_info(transition: str) -> dict:
    """Look up transition by slug or display name (case-insensitive). Raises TransitionNotFound."""
    entry = _resolve_name(transition)
    if entry is not None:
        return entry

    all_slugs = [t["slug"] for t in load_catalog()["transitions"]]
    matches = difflib.get_close_matches(transition.lower(), all_slugs, n=1, cutoff=0.5)
    suggestion = matches[0] if matches else None
    raise TransitionNotFound(transition, suggestion=suggestion)


def _resolve_name(name: str) -> dict | None:
    """Try exact slug, case-folded slug, exact name, case-folded name, slug-from-name."""
    transitions = load_catalog()["transitions"]
    folded = name.lower()
    slug_form = folded.replace(" ", "_").replace("-", "_")

    for entry in transitions:
        if (
            entry["slug"] == name
            or entry["slug"] == folded
            or entry["name"] == name
            or entry["name"].lower() == folded
            or entry["slug"] == slug_form
        ):
            return entry
    return None
