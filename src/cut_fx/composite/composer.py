# Filepath: src/cut_fx/composite/composer.py
# Condensed Description: Render general_fx composite transitions by stacking engine components.
# Architecture Layer: Composite
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.engines.base, cut_fx.catalog.mapping, cut_fx.config, cut_fx.exceptions / External: stdlib (contextlib, logging, subprocess, tempfile)
# Exposes: Composer
# Configuration: N/A

from __future__ import annotations

import contextlib
import logging
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from cut_fx.engines.base import RenderResult

if TYPE_CHECKING:
    from cut_fx.config import TransitionConfig

_log = logging.getLogger(__name__)


@contextlib.contextmanager
def _temporary_plan(slug: str, plan: dict):
    """Override the cached mapping for one slug within the block."""
    from cut_fx.catalog import mapping as _mapping_mod

    if _mapping_mod._MAPPING is None:
        _mapping_mod.load_engine_mapping()

    previous = _mapping_mod._MAPPING.get(slug)
    _mapping_mod._MAPPING[slug] = plan
    try:
        yield
    finally:
        if previous is None:
            _mapping_mod._MAPPING.pop(slug, None)
        else:
            _mapping_mod._MAPPING[slug] = previous


def _render_component(
    component: dict,
    clip_a: Path,
    clip_b: Path,
    config: TransitionConfig,
    output: Path,
) -> RenderResult | None:
    """Render one component using its declared engine; return None if unavailable."""
    engine_name = component["engine"]
    base = component.get("base", "slide")
    params = component.get("params", {})

    synthetic_plan = {
        "engine": engine_name,
        "base": base,
        "params": params,
        "duration_default": config.overlap_seconds,
    }

    if engine_name == "ffmpeg":
        from cut_fx.engines.ffmpeg import FFmpegEngine

        engine = FFmpegEngine()
    elif engine_name == "procedural":
        from cut_fx.engines.procedural import ProceduralEngine

        engine = ProceduralEngine()
    elif engine_name == "overlay":
        from cut_fx.engines.overlay import OverlayEngine

        engine = OverlayEngine()
        if not engine.available():
            return None
    elif engine_name == "shader":
        from cut_fx.engines.shader import ShaderEngine

        engine = ShaderEngine()
        if not engine.available():
            return None
    else:
        from cut_fx.engines.ffmpeg import FFmpegEngine

        engine = FFmpegEngine()

    with _temporary_plan(config.transition, synthetic_plan):
        return engine.render_transition(clip_a, clip_b, config, output)


def _stack_with_ffmpeg(base_path: Path, overlay_paths: list[Path], output: Path) -> None:
    """Alpha-composite overlay clips over the base clip using ffmpeg."""
    inputs: list[str] = ["-i", str(base_path)]
    for p in overlay_paths:
        inputs += ["-i", str(p)]

    if not overlay_paths:
        import shutil

        shutil.copy2(base_path, output)
        return

    # Build overlay chain: [0][1]overlay...[prev][n]overlay
    filter_parts: list[str] = []
    prev_label = "0:v"
    for idx in range(len(overlay_paths)):
        in_label = f"{idx + 1}:v"
        out_label = f"ov{idx}"
        filter_parts.append(f"[{prev_label}][{in_label}]overlay=0:0[{out_label}]")
        prev_label = out_label

    filter_complex = ";".join(filter_parts)
    final_label = f"[{prev_label}]"

    cmd = [
        "ffmpeg",
        "-y",
        *inputs,
        "-filter_complex",
        filter_complex,
        "-map",
        final_label,
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        str(output),
    ]
    result = subprocess.run(cmd, capture_output=True, check=False)
    if result.returncode != 0:
        tail = result.stderr.decode(errors="replace")[-500:]
        raise RuntimeError(f"ffmpeg stacking failed: {tail}")


class Composer:
    """Render a composite transition by sequencing multiple engine components."""

    def render(
        self,
        components: list[dict],
        clip_a: Path,
        clip_b: Path,
        config: TransitionConfig,
        output: Path,
    ) -> RenderResult:
        """Render composite transition from component list."""
        clip_a = Path(clip_a)
        clip_b = Path(clip_b)
        output = Path(output)

        # Identify the base component: first ffmpeg or procedural entry.
        base_component: dict | None = None
        base_index = 0
        for i, comp in enumerate(components):
            if comp.get("engine") in ("ffmpeg", "procedural"):
                base_component = comp
                base_index = i
                break
        if base_component is None:
            base_component = components[0]
            base_index = 0

        overlay_components = [
            c
            for i, c in enumerate(components)
            if i != base_index and c.get("engine") in ("overlay", "shader", "procedural")
        ]

        fallback_used = False

        with tempfile.TemporaryDirectory() as tmpdir:
            td = Path(tmpdir)

            base_out = td / "base.mp4"
            _log.debug(f"Rendering base component engine={base_component['engine']!r}")
            base_result = _render_component(base_component, clip_a, clip_b, config, base_out)
            if base_result is None:
                # Base component is always mandatory; fall back to ffmpeg fade.
                _log.warning("Base component unavailable; using FFmpegEngine fallback")
                from cut_fx.engines.ffmpeg import FFmpegEngine

                fallback_plan = {
                    "engine": "ffmpeg",
                    "base": "fade",
                    "params": {},
                    "duration_default": config.overlap_seconds,
                }
                with _temporary_plan(config.transition, fallback_plan):
                    base_result = FFmpegEngine().render_transition(clip_a, clip_b, config, base_out)
                fallback_used = True

            rendered_overlays: list[Path] = []
            for idx, comp in enumerate(overlay_components):
                ov_out = td / f"overlay_{idx}.webm"
                _log.debug(f"Rendering overlay component {idx} engine={comp['engine']!r}")
                ov_result = _render_component(comp, clip_a, clip_b, config, ov_out)
                if ov_result is None:
                    _log.warning(f"overlay component {idx} skipped — install cut-fx[{comp.get('engine', 'overlay')}]")
                    fallback_used = True
                else:
                    rendered_overlays.append(ov_out)

            if rendered_overlays:
                _log.debug(f"Stacking {len(rendered_overlays)} overlay(s) over base")
                _stack_with_ffmpeg(base_out, rendered_overlays, output)
            else:
                import shutil

                shutil.copy2(base_out, output)

        return RenderResult(
            output_path=output,
            engine_used="composite",
            duration_seconds=base_result.duration_seconds,
            fallback_used=fallback_used,
        )


__all__ = ["Composer"]
