"""Test each ffmpeg optical blur base (directional_blur, focus_blur) using catalog slugs."""
import pytest

from cut_fx.engines.ffmpeg import FFmpegEngine

# Catalog slugs mapping to optical blur bases
_BLUR_SLUGS = [
    ("directional_blur", "motion_blur"),
    ("focus_blur", "auto_focus"),
]


@pytest.mark.parametrize("base,slug", _BLUR_SLUGS)
def test_ffmpeg_optical_blur_base(base, slug, tiny_clip_red, tiny_clip_blue, tmp_path):
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    from cut_fx.config import TransitionConfig

    config = TransitionConfig(transition=slug, overlap_seconds=0.5)
    out = tmp_path / f"optical_blur_{base}.mp4"
    engine = FFmpegEngine()
    result = engine.render_transition(tiny_clip_red, tiny_clip_blue, config, out)
    assert out.exists(), f"Output missing for base={base}"
    assert out.stat().st_size > 0, f"Empty output for base={base}"
    assert result.engine_used == "ffmpeg"
