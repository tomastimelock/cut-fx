"""Test each ffmpeg motion base (slide, push, pull, wipe) using catalog slugs."""
import pytest

from cut_fx.engines.ffmpeg import FFmpegEngine

# Catalog slugs that map to each motion base
_MOTION_SLUGS = [
    ("slide", "3-split_slide"),
    ("push", "push_away_2"),
    ("pull", "clap_and_pull"),
    ("wipe", "180_wipe"),
]


@pytest.mark.parametrize("base,slug", _MOTION_SLUGS)
def test_ffmpeg_motion_base(base, slug, tiny_clip_red, tiny_clip_blue, tmp_path):
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    from cut_fx.config import TransitionConfig

    config = TransitionConfig(transition=slug, overlap_seconds=0.5)
    out = tmp_path / f"motion_{base}.mp4"
    engine = FFmpegEngine()
    result = engine.render_transition(tiny_clip_red, tiny_clip_blue, config, out)
    assert out.exists(), f"Output missing for base={base}"
    assert out.stat().st_size > 0, f"Empty output for base={base}"
    assert result.engine_used == "ffmpeg"
