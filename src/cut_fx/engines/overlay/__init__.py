# Filepath: src/cut_fx/engines/overlay/__init__.py
# Condensed Description: Re-export OverlayEngine; dispatch overlay transition rendering via Playwright HTML templates.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.engines.base, cut_fx.exceptions, cut_fx.catalog.mapping / External: playwright, web_overlay, subprocess (stdlib)
# Exposes: OverlayEngine
# Configuration: N/A

from __future__ import annotations

import collections.abc
import json
import logging
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from cut_fx.engines.base import Engine, RenderResult

if TYPE_CHECKING:
    from cut_fx.config import TransitionConfig

logger = logging.getLogger(__name__)

_BASE_BUILDERS: dict[str, object] = {}


def _chromium_installed() -> bool:
    """Return True if `playwright install chromium` has been run."""
    import os
    import sys
    from pathlib import Path

    browsers_env = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if browsers_env:
        base = Path(browsers_env)
    elif sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "ms-playwright"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Caches" / "ms-playwright"
    else:
        base = Path.home() / ".cache" / "ms-playwright"

    if not base.is_dir():
        return False
    return any(base.glob("chromium*"))


def _load_builders() -> None:
    """Populate _BASE_BUILDERS from all overlay sub-modules."""
    from cut_fx.engines.overlay import graphic, light_fx, particle, shape_mask

    _BASE_BUILDERS.update(
        {
            "flash": light_fx.flash,
            "glow": light_fx.glow,
            "streak": light_fx.streak,
            "lens": light_fx.lens,
            "burst": light_fx.burst,
            "circle": shape_mask.circle,
            "diamond": shape_mask.diamond,
            "radial_mask": shape_mask.radial_mask,
            "blast_door": shape_mask.blast_door,
            "sparks": particle.sparks,
            "dust": particle.dust,
            "bubbles": particle.bubbles,
            "comic_cut": graphic.comic_cut,
            "graffiti_slash": graphic.graffiti_slash,
        }
    )


def _probe_duration(path: Path) -> float:
    """Return video duration in seconds via ffprobe."""
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=duration",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or not result.stdout.strip():
        return 0.0
    info: dict = json.loads(result.stdout)
    streams = info.get("streams") or [{}]
    return float(streams[0].get("duration", 0))


def _run_ffmpeg(cmd: list[str]) -> None:
    """Run an ffmpeg command; raise RuntimeError on non-zero exit."""
    result = subprocess.run(cmd, capture_output=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {result.stderr.decode(errors='replace')[-600:]}")


class OverlayEngine(Engine):
    """Render overlay transitions by compositing Playwright-rendered HTML over video."""

    name = "overlay"

    @classmethod
    def available(cls) -> bool:
        """Return True if web_overlay, playwright, and the Chromium binary are all present."""
        try:
            import playwright  # noqa: F401
            import web_overlay  # noqa: F401
        except ImportError:
            return False
        return _chromium_installed()

    def render_transition(
        self,
        clip_a: Path | str,
        clip_b: Path | str,
        config: TransitionConfig,
        output: Path | str,
    ) -> RenderResult:
        """Render overlay transition using Playwright HTML templates."""
        from cut_fx.catalog.mapping import get_render_plan
        from cut_fx.engines.overlay.renderer import (
            _check_web_overlay,
            extract_video_frames,
            render_overlay_frames,
        )

        _check_web_overlay()

        if not _BASE_BUILDERS:
            _load_builders()

        plan = get_render_plan(config.transition)
        base_name = plan.get("base", "flash")
        params: dict[str, object] = dict(plan.get("params") or {})

        builder = _BASE_BUILDERS.get(base_name)
        if not isinstance(builder, collections.abc.Callable):
            builder = _BASE_BUILDERS["flash"]
        spec: dict[str, object] = builder(params)  # type: ignore[operator]

        clip_a_path = Path(clip_a)
        clip_b_path = Path(clip_b)
        output_path = Path(output)

        dur_a = _probe_duration(clip_a_path)
        dur_b = _probe_duration(clip_b_path)
        overlap = min(config.overlap_seconds, min(dur_a, dur_b) * 0.9)
        total = dur_a + dur_b - overlap

        width = config.width or 320
        height = config.height or 180

        with tempfile.TemporaryDirectory() as tmpdir:
            td = Path(tmpdir)
            frames_a_dir = td / "frames_a"
            frames_a_dir.mkdir()
            overlay_dir = td / "overlay"
            overlay_dir.mkdir()

            fps, _ = extract_video_frames(clip_a_path, frames_a_dir)

            overlay_frames = render_overlay_frames(
                Path(str(spec["template"])),
                width,
                height,
                fps,
                overlap,
                dict(spec["css_vars"]),  # type: ignore[arg-type]
                overlay_dir,
            )

            if not overlay_frames:
                raise RuntimeError("render_overlay_frames returned no frames")

            offset_a = dur_a - overlap

            cmd = [
                "ffmpeg",
                "-y",
                "-i",
                str(clip_a_path),
                "-i",
                str(clip_b_path),
                "-framerate",
                str(fps),
                "-i",
                str(overlay_dir / "frame_%05d.png"),
                "-filter_complex",
                (
                    f"[0:v]trim=end={dur_a}[va];"
                    f"[1:v]trim=start={overlap}[vb];"
                    f"[2:v]format=rgba[ov];"
                    f"[va][ov]overlay=0:0:enable='between(t,{offset_a},{dur_a})'[vm];"
                    f"[vm][vb]concat=n=2:v=1[out]"
                ),
                "-map",
                "[out]",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                str(output_path),
            ]
            _run_ffmpeg(cmd)

        return RenderResult(
            output_path=output_path,
            engine_used="overlay",
            duration_seconds=total,
        )


__all__ = ["OverlayEngine"]
