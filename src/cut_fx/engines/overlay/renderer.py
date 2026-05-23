# Filepath: src/cut_fx/engines/overlay/renderer.py
# Condensed Description: Extract video frames, render HTML templates via Playwright, alpha-composite output.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.exceptions / External: playwright, subprocess, numpy (stdlib: json, pathlib, tempfile)
# Exposes: render_overlay_frames, composite_overlay_on_video, extract_video_frames
# Configuration: N/A

from __future__ import annotations

import json
import logging
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)

_WEB_OVERLAY_AVAILABLE: bool | None = None


def _check_web_overlay() -> None:
    """Raise EngineUnavailable if web-overlay extra is not installed."""
    global _WEB_OVERLAY_AVAILABLE
    if _WEB_OVERLAY_AVAILABLE is None:
        try:
            import web_overlay  # noqa: F401

            _WEB_OVERLAY_AVAILABLE = True
        except ImportError:
            _WEB_OVERLAY_AVAILABLE = False
    if not _WEB_OVERLAY_AVAILABLE:
        from cut_fx.exceptions import EngineUnavailable

        raise EngineUnavailable(
            "overlay",
            "web-overlay package not installed",
            "pip install cut-fx[overlay]",
        )


def render_overlay_frames(
    template_path: Path,
    width: int,
    height: int,
    fps: float,
    duration: float,
    css_vars: dict[str, object],
    output_dir: Path,
) -> list[Path]:
    """Render HTML template to PNG frames using Playwright. Returns sorted list of PNG paths."""
    from playwright.sync_api import sync_playwright

    _check_web_overlay()

    n_frames = max(1, int(duration * fps))
    frames: list[Path] = []

    try:
        with sync_playwright() as pw:
            try:
                browser = pw.chromium.launch(headless=True)
            except Exception as exc:
                if "Executable doesn't exist" in str(exc) or "executable" in str(exc).lower():
                    from cut_fx.exceptions import EngineUnavailable
                    raise EngineUnavailable(
                        "overlay",
                        "Playwright Chromium not installed — run: playwright install chromium",
                        "playwright install chromium",
                    ) from exc
                raise
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(f"file:///{template_path.as_posix()}")
            for i in range(n_frames):
                progress = i / max(n_frames - 1, 1)
                css = "; ".join(f"--{k}: {v}" for k, v in css_vars.items())
                page.evaluate(f"document.documentElement.style.cssText = '{css}; --progress: {progress:.4f}'")
                out = output_dir / f"frame_{i:05d}.png"
                page.screenshot(path=str(out), full_page=False)
                frames.append(out)
            browser.close()
    except Exception:
        raise

    return frames


def composite_overlay_on_video(
    video_frames_dir: Path,
    overlay_frames: list[Path],
    output: Path,
    fps: float,
) -> None:
    """Alpha-composite overlay PNGs over video frames and encode to MP4."""
    cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(fps),
        "-i",
        str(video_frames_dir / "frame_%05d.png"),
        "-framerate",
        str(fps),
        "-i",
        str(overlay_frames[0].parent / "frame_%05d.png"),
        "-filter_complex",
        "[1:v]format=rgba[ov];[0:v][ov]overlay=0:0[out]",
        "-map",
        "[out]",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        str(output),
    ]
    result = subprocess.run(cmd, capture_output=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg composite failed: {result.stderr.decode(errors='replace')[-400:]}")


def extract_video_frames(
    path: Path,
    output_dir: Path,
    fps: float | None = None,
) -> tuple[float, float]:
    """Extract video frames to PNG files. Returns (actual_fps, duration)."""
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=r_frame_rate,duration",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    info: dict = json.loads(probe.stdout) if probe.stdout.strip() else {}
    stream: dict = (info.get("streams") or [{}])[0]

    rfr = stream.get("r_frame_rate", "30/1")
    num, den = rfr.split("/")
    actual_fps = float(num) / float(den)
    duration = float(stream.get("duration", 0))

    extract_fps = fps or actual_fps
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(path),
        "-vf",
        f"fps={extract_fps}",
        str(output_dir / "frame_%05d.png"),
    ]
    subprocess.run(cmd, capture_output=True, check=True)

    return actual_fps, duration
