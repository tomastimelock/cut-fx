"""Test that composite gracefully falls back when overlay engine is unavailable."""
import pytest
from unittest.mock import patch

from cut_fx.api import apply_transition
from cut_fx.engines.ffmpeg import FFmpegEngine


def test_composite_overlay_fallback(tiny_clip_red, tiny_clip_blue, tmp_path):
    """When overlay engine is unavailable, composer skips overlay components and still outputs."""
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    out = tmp_path / "atomic_fallback.mp4"
    # Patch OverlayEngine.available() to return False so composer skips overlay components
    with patch(
        "cut_fx.engines.overlay.OverlayEngine.available",
        return_value=False,
    ):
        result_path = apply_transition(
            tiny_clip_red, tiny_clip_blue, "atomic_teleport", out, overlap_seconds=0.5
        )
    assert result_path.exists()
    assert result_path.stat().st_size > 0


def test_composite_fallback_result_is_valid(tiny_clip_red, tiny_clip_blue, tmp_path):
    """Even with overlay skipped, the output file is a valid non-empty file."""
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    out = tmp_path / "fallback_valid.mp4"
    with patch(
        "cut_fx.engines.overlay.OverlayEngine.available",
        return_value=False,
    ):
        result_path = apply_transition(
            tiny_clip_red, tiny_clip_blue, "warp_twist", out, overlap_seconds=0.4
        )
    assert result_path.stat().st_size > 1000
