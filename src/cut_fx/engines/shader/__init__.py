# Filepath: src/cut_fx/engines/shader/__init__.py
# Condensed Description: ShaderEngine: GLSL offscreen renderer with overlay fallback when no GPU.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.engines.base, cut_fx.engines.shader.context, cut_fx.engines.shader.runner, cut_fx.catalog.mapping, cut_fx.engines.procedural.frame_iterator / External: moderngl (optional), cv2, numpy
# Exposes: ShaderEngine

from __future__ import annotations

import logging
import warnings
from pathlib import Path
from typing import TYPE_CHECKING

from cut_fx.engines.base import Engine, RenderResult

if TYPE_CHECKING:
    from cut_fx.config import TransitionConfig

logger = logging.getLogger(__name__)


class ShaderEngine(Engine):
    """GLSL shader transition renderer with automatic overlay fallback when no GPU is present."""

    name = "shader"

    @classmethod
    def available(cls) -> bool:
        """Return True if a moderngl standalone context can be created."""
        from cut_fx.engines.shader.context import has_gpu_context

        return has_gpu_context()

    def render_transition(
        self,
        clip_a: Path | str,
        clip_b: Path | str,
        config: TransitionConfig,
        output: Path | str,
    ) -> RenderResult:
        """Render GLSL shader transition; falls back to overlay engine if no GPU."""
        from cut_fx.engines.shader.context import BASE_TO_SHADER, SHADERS, has_gpu_context

        if not has_gpu_context():
            warnings.warn(
                "ShaderEngine: no GPU context available — routing to overlay fallback",
                UserWarning,
                stacklevel=2,
            )
            from cut_fx.engines.overlay import OverlayEngine

            result = OverlayEngine().render_transition(clip_a, clip_b, config, output)
            result.fallback_used = True
            result.engine_used = "shader(overlay_fallback)"
            return result

        from cut_fx.catalog.mapping import get_render_plan
        from cut_fx.engines.procedural.frame_iterator import (
            get_fps,
            iter_frames,
            write_frames,
        )
        from cut_fx.engines.shader.runner import offscreen_render

        clip_a = Path(clip_a)
        clip_b = Path(clip_b)
        output = Path(output)

        plan = get_render_plan(config.transition)
        base_name: str = plan.get("base", "dissolve")
        shader_name = BASE_TO_SHADER.get(base_name, "dissolve")
        glsl_path = SHADERS[shader_name]

        fps = get_fps(clip_a)
        frames_a = iter_frames(clip_a)
        frames_b = iter_frames(clip_b)

        overlap = config.overlap_seconds
        n_overlap = max(1, int(overlap * fps))
        n_overlap = min(n_overlap, len(frames_a) - 1, len(frames_b) - 1)

        transition_frames = offscreen_render(glsl_path, frames_a, frames_b, n_overlap)

        out_frames = list(frames_a[:-n_overlap]) + transition_frames + list(frames_b[n_overlap:])
        write_frames(out_frames, output, fps)
        total = len(out_frames) / fps

        logger.debug(f"ShaderEngine rendered {total:.2f}s using shader={shader_name!r}")
        return RenderResult(
            output_path=output,
            engine_used="shader",
            duration_seconds=total,
        )
