# Filepath: src/cut_fx/schema/parser.py
# Condensed Description: Extract and validate JSON from LLM text into a TransitionConfig.
# Architecture Layer: Schema
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.config, cut_fx.exceptions / External: pydantic
# Exposes: parse_llm_response
# Configuration: N/A

from __future__ import annotations

import json
import logging
import re

from pydantic import ValidationError

from cut_fx.config import TransitionConfig
from cut_fx.exceptions import InvalidConfig

_log = logging.getLogger(__name__)

_JSON_RE = re.compile(r"\{.*\}", re.DOTALL)


def parse_llm_response(text: str) -> TransitionConfig:
    """Extract JSON from LLM text and parse into a TransitionConfig.

    Handles markdown fenced blocks, leading prose, and minimal trailing-comma
    stripping. Raises InvalidConfig if no valid JSON object is found or if the
    data fails Pydantic validation.

    Args:
        text: Raw text output from an LLM, potentially containing a JSON object.

    Returns:
        A validated TransitionConfig.

    Raises:
        InvalidConfig: When no JSON can be extracted or validation fails.
    """
    # Strip markdown fences so we can find the raw JSON object
    cleaned = re.sub(r"```(?:json)?", "", text).strip()

    match = _JSON_RE.search(cleaned)
    if not match:
        raise InvalidConfig("cannot parse LLM response: no JSON object found in text")

    raw_json = match.group(0)

    # Remove trailing commas before } or ] — common LLM mistake
    raw_json = re.sub(r",\s*([}\]])", r"\1", raw_json)

    try:
        data = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise InvalidConfig(f"cannot parse LLM response: {exc}") from exc

    _log.debug(f"Parsed LLM JSON with keys: {list(data.keys())}")

    try:
        return TransitionConfig(**data)
    except (ValidationError, TypeError) as exc:
        raise InvalidConfig(f"cannot parse LLM response: {exc}") from exc
