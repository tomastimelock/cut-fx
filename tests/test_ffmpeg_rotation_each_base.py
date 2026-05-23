"""Test each ffmpeg rotation base (flip, spin, tumble) using catalog slugs."""
import pytest

from cut_fx.engines.ffmpeg import FFmpegEngine

# Catalog slugs mapping to rotation bases
_ROTATION_SLUGS = [
    ("flip", "3-flap_turn"),
    ("spin", "clone_spin"),
    ("tumble", "3d_rotation"),
]


@pytest.mark.parametrize("base,slug", _ROTATION_SLUGS)
def test_ffmpeg_rotation_base(base, slug, tiny_clip_red, tiny_clip_blue, tmp_path):
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    from cut_fx.config import TransitionConfig

    config = TransitionConfig(transition=slug, overlap_seconds=0.5)
    out = tmp_path / f"rotation_{base}.mp4"
    engine = FFmpegEngine()
    result = engine.render_transition(tiny_clip_red, tiny_clip_blue, config, out)
    assert out.exists(), f"Output missing for base={base}"
    assert out.stat().st_size > 0, f"Empty output for base={base}"
    assert result.engine_used == "ffmpeg"
