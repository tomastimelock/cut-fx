# Filepath: src/cut_fx/config.py
# Condensed Description: Define TransitionConfig and global render defaults.
# Architecture Layer: Core
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: cut_fx.exceptions / External: pydantic
# Exposes: TransitionConfig, DEFAULT_OVERLAP, DEFAULT_EASING, DEFAULT_INTENSITY
# Configuration: N/A

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator

from cut_fx.exceptions import InvalidConfig

DEFAULT_OVERLAP: float = 0.6
DEFAULT_EASING: str = "ease-in-out"
DEFAULT_INTENSITY: float = 1.0


class TransitionConfig(BaseModel):
    """Override catalog defaults for a single transition application.

    Note: prefer_engine='composite' is not a valid user value; it is selected
    automatically when the catalog entry's primary category is general_fx.
    """

    model_config = ConfigDict(extra="forbid")

    transition: str
    overlap_seconds: float = DEFAULT_OVERLAP
    easing: Literal[
        "linear",
        "ease-in",
        "ease-out",
        "ease-in-out",
        "cubic-bezier",
        "elastic",
        "bounce",
        "back",
    ] = DEFAULT_EASING
    cubic_bezier: tuple[float, float, float, float] | None = None
    intensity: float = DEFAULT_INTENSITY
    direction: Literal["left", "right", "up", "down", "center", "out"] | None = None
    color: str | None = None
    seed: int | None = None
    prefer_engine: Literal["auto", "ffmpeg", "procedural", "overlay", "shader"] = "auto"
    gpu: Literal["auto", "force", "off"] = "auto"
    width: int | None = None
    height: int | None = None
    fps: int | None = None
    video_codec: str = "libx264"
    audio_codec: str = "aac"
    audio_handling: Literal["fade", "cut", "preserve"] = "fade"

    @field_validator("overlap_seconds")
    @classmethod
    def _validate_overlap(cls, v: float) -> float:
        """Require overlap_seconds > 0."""
        if v <= 0:
            raise InvalidConfig("overlap_seconds must be > 0")
        return v

    @field_validator("intensity")
    @classmethod
    def _validate_intensity(cls, v: float) -> float:
        """Require intensity >= 0."""
        if v < 0:
            raise InvalidConfig("intensity must be >= 0")
        return v
