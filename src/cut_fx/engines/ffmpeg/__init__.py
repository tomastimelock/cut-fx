# Filepath: src/cut_fx/engines/ffmpeg/__init__.py
# Condensed Description: FFmpegEngine — render transitions via ffmpeg xfade filter.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.engines.base, cut_fx.catalog.mapping, cut_fx.engines.ffmpeg.runner, filter_builder / External: stdlib (subprocess, warnings)
# Exposes: FFmpegEngine
# Configuration: N/A

from __future__ import annotations

import logging
import subprocess
import warnings
from pathlib import Path

from cut_fx.engines.base import Engine, RenderResult

_log = logging.getLogger(__name__)


class FFmpegEngine(Engine):
    """Render transitions using ffmpeg's native xfade filter."""

    name = "ffmpeg"

    @classmethod
    def available(cls) -> bool:
        """Return True if ffmpeg is on PATH."""
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                check=False,
            )
            return result.returncode == 0
        except FileNotFoundError:
            return False

    def render_transition(
        self,
        clip_a: Path | str,
        clip_b: Path | str,
        config: object,
        output: Path | str,
    ) -> RenderResult:
        """Render transition using ffmpeg xfade filter."""
        from cut_fx.catalog.mapping import get_render_plan
        from cut_fx.engines.ffmpeg.filter_builder import build_command, build_xfade_name
        from cut_fx.engines.ffmpeg.runner import (
            has_audio_stream,
            probe_duration,
            run_ffmpeg,
            select_hw_encoder,
        )

        clip_a = Path(clip_a)
        clip_b = Path(clip_b)
        output = Path(output)

        plan = get_render_plan(config.transition)
        base = plan.get("base", "slide")
        params = dict(plan.get("params", {}))

        if config.direction:
            params["direction"] = config.direction

        dur_a = probe_duration(clip_a)
        dur_b = probe_duration(clip_b)
        overlap = config.overlap_seconds
        max_overlap = min(dur_a, dur_b) * 0.9

        if overlap > max_overlap:
            warnings.warn(
                f"overlap_seconds={overlap} exceeds clip length; clamping to {max_overlap:.2f}s",
                stacklevel=3,
            )
            overlap = max_overlap

        offset = dur_a - overlap
        total = dur_a + dur_b - overlap
        xfade_name = build_xfade_name(base, params)
        encoder = select_hw_encoder("h264", config.gpu)
        has_audio = has_audio_stream(clip_a) and has_audio_stream(clip_b)

        cmd = build_command(
            clip_a,
            clip_b,
            output,
            xfade_name,
            overlap,
            offset,
            total,
            encoder,
            has_audio,
            config.audio_handling,
            config.audio_codec,
        )

        _log.debug("Rendering %r with xfade=%r encoder=%r", config.transition, xfade_name, encoder)
        run_ffmpeg(cmd)
        return RenderResult(
            output_path=output,
            engine_used="ffmpeg",
            duration_seconds=total,
        )


__all__ = ["FFmpegEngine"]
