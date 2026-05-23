"""Test that composite transitions run end-to-end."""
import pytest

from cut_fx.api import apply_transition
from cut_fx.engines.ffmpeg import FFmpegEngine


def test_composite_ffmpeg_procedural_only(tiny_clip_red, tiny_clip_blue, tmp_path):
    """warp_twist uses only ffmpeg+procedural components — always runnable."""
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    out = tmp_path / "warp_twist.mp4"
    result_path = apply_transition(
        tiny_clip_red, tiny_clip_blue, "warp_twist", out, overlap_seconds=0.5
    )
    assert result_path.exists()
    assert result_path.stat().st_size > 0


def test_composite_liquid_rip(tiny_clip_red, tiny_clip_blue, tmp_path):
    """liquid_rip also uses only ffmpeg+procedural — cross-check composite path."""
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    out = tmp_path / "liquid_rip.mp4"
    result_path = apply_transition(
        tiny_clip_red, tiny_clip_blue, "liquid_rip", out, overlap_seconds=0.5
    )
    assert result_path.exists()
    assert result_path.stat().st_size > 0


def test_composite_returns_path(tiny_clip_red, tiny_clip_blue, tmp_path):
    from pathlib import Path

    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    out = tmp_path / "warp_twist_path.mp4"
    result = apply_transition(
        tiny_clip_red, tiny_clip_blue, "warp_twist", out, overlap_seconds=0.5
    )
    assert isinstance(result, Path)
