# Filepath: src/cut_fx/catalog/mapping.py
# Condensed Description: Load engine_mapping.json and serve per-slug render plans.
# Architecture Layer: Catalog
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: cut_fx.exceptions / External: stdlib (json, pathlib)
# Exposes: load_engine_mapping, get_render_plan
# Configuration: N/A

from __future__ import annotations

import json
import logging
from pathlib import Path

from cut_fx.exceptions import TransitionNotFound

_log = logging.getLogger(__name__)

_DATA_PATH = Path(__file__).parent.parent / "data" / "engine_mapping.json"

_MAPPING: dict | None = None


def load_engine_mapping() -> dict:
    """Load and cache engine_mapping.json."""
    global _MAPPING
    if _MAPPING is None:
        with _DATA_PATH.open("r", encoding="utf-8") as f:
            _MAPPING = json.load(f)
        _log.debug(f"Loaded engine mapping with {len(_MAPPING)} entries from {_DATA_PATH}")
    return _MAPPING


def get_render_plan(slug: str) -> dict:
    """Return render plan for slug. Raises TransitionNotFound if missing."""
    mapping = load_engine_mapping()
    plan = mapping.get(slug)
    if plan is None:
        raise TransitionNotFound(slug)
    return plan
