# Filepath: src/cut_fx/engines/procedural/__init__.py
# Condensed Description: ProceduralEngine: frame-by-frame numpy/OpenCV transition renderer.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.engines.base, cut_fx.catalog.mapping, cut_fx.engines.procedural.frame_iterator, cut_fx.engines.procedural.glitch, cut_fx.engines.procedural.film_retro / External: cv2, numpy
# Exposes: ProceduralEngine
# Configuration: N/A

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

from cut_fx.engines.base import Engine, RenderResult

if TYPE_CHECKING:
    from cut_fx.config import TransitionConfig

logger = logging.getLogger(__name__)


class ProceduralEngine(Engine):
    """Frame-by-frame transition renderer using numpy and OpenCV."""

    name = "procedural"

    @classmethod
    def available(cls) -> bool:
        """Return True if cv2 and numpy are importable."""
        try:
            import cv2  # noqa: F401
            import numpy  # noqa: F401

            return True
        except ImportError:
            return False

    def render_transition(
        self,
        clip_a: Path | str,
        clip_b: Path | str,
        config: TransitionConfig,
        output: Path | str,
    ) -> RenderResult:
        """Render frame-by-frame transition using numpy/OpenCV."""
        from cut_fx.catalog.mapping import get_render_plan
        from cut_fx.engines.procedural import film_retro, glitch
        from cut_fx.engines.procedural.frame_iterator import (
            get_fps,
            iter_frames,
            write_frames,
        )

        plan = get_render_plan(config.transition)
        base_name: str = plan.get("base", "grain_fade")
        params: dict = dict(plan.get("params", {}))

        clip_a = Path(clip_a)
        clip_b = Path(clip_b)
        output = Path(output)

        fps = get_fps(clip_a)
        frames_a = iter_frames(clip_a)
        frames_b = iter_frames(clip_b)

        overlap = config.overlap_seconds
        n_overlap = max(1, int(overlap * fps))
        n_overlap = min(n_overlap, len(frames_a) - 1, len(frames_b) - 1)

        EFFECTS = {
            "pixel_sort": glitch.pixel_sort,
            "rgb_split": glitch.rgb_split,
            "scan_lines": glitch.scan_lines,
            "block_corrupt": glitch.block_corrupt,
            "grain_fade": film_retro.grain_fade,
            "vhs_blur": film_retro.vhs_blur,
            "sepia_push": film_retro.sepia_push,
        }
        effect_fn = EFFECTS.get(base_name, film_retro.grain_fade)
        if base_name not in EFFECTS:
            logger.warning(f"Unknown procedural base {base_name!r}, falling back to grain_fade")

        out_frames = list(frames_a[:-n_overlap])
        a_trans = frames_a[-n_overlap:]
        b_trans = frames_b[:n_overlap]

        for i, (fa, fb) in enumerate(zip(a_trans, b_trans)):
            progress = i / max(n_overlap - 1, 1)
            out_frames.append(effect_fn(fa, fb, progress, params))

        out_frames.extend(frames_b[n_overlap:])

        write_frames(out_frames, output, fps)
        total = len(out_frames) / fps
        return RenderResult(
            output_path=output,
            engine_used="procedural",
            duration_seconds=total,
        )
