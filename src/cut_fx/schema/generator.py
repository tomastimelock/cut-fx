# Filepath: src/cut_fx/schema/generator.py
# Condensed Description: Build a JSON Schema for valid LLM transition application requests.
# Architecture Layer: Schema
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.catalog.loader / External: None
# Exposes: transition_spec_schema
# Configuration: N/A

from __future__ import annotations

import logging

_log = logging.getLogger(__name__)


def transition_spec_schema() -> dict:
    """Build JSON Schema constraining LLM output to a valid transition request.

    Returns:
        A JSON Schema dict with all 559 catalog slugs enumerated on the
        ``transition`` property.
    """
    from cut_fx.catalog.loader import load_catalog

    catalog = load_catalog()
    slugs = [entry["slug"] for entry in catalog["transitions"]]
    _log.debug(f"Building transition_spec_schema with {len(slugs)} slugs")

    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "TransitionSpec",
        "type": "object",
        "required": ["transition"],
        "additionalProperties": False,
        "properties": {
            "transition": {
                "type": "string",
                "enum": slugs,
                "description": "Slug of the named transition to apply.",
            },
            "overlap_seconds": {
                "type": "number",
                "minimum": 0.01,
                "default": 0.6,
                "description": "Duration in seconds of the overlap between clips.",
            },
            "easing": {
                "type": "string",
                "enum": [
                    "linear",
                    "ease-in",
                    "ease-out",
                    "ease-in-out",
                    "cubic-bezier",
                    "elastic",
                    "bounce",
                    "back",
                ],
                "default": "ease-in-out",
                "description": "Easing function applied to the transition animation.",
            },
            "intensity": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 2.0,
                "default": 1.0,
                "description": "Intensity multiplier (0=subtle, 1=normal, 2=extreme).",
            },
            "direction": {
                "type": "string",
                "enum": ["left", "right", "up", "down", "center", "out"],
                "nullable": True,
                "description": "Motion direction hint for directional transitions.",
            },
            "color": {
                "type": "string",
                "nullable": True,
                "description": "Accent color as a CSS color string (e.g. '#FFD700').",
            },
            "seed": {
                "type": "integer",
                "nullable": True,
                "description": "RNG seed for reproducible procedural renders.",
            },
            "prefer_engine": {
                "type": "string",
                "enum": ["auto", "ffmpeg", "procedural", "overlay", "shader"],
                "default": "auto",
                "description": "Override automatic engine selection.",
            },
            "gpu": {
                "type": "string",
                "enum": ["auto", "force", "off"],
                "default": "auto",
                "description": "Hardware-acceleration policy.",
            },
        },
    }
