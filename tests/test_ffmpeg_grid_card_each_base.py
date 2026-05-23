"""Test each ffmpeg grid/card base (grid_split, card_flip, cube_rotate) using catalog slugs."""
import pytest

from cut_fx.engines.ffmpeg import FFmpegEngine

# Catalog slugs mapping to grid/card bases
_GRID_CARD_SLUGS = [
    ("grid_split", "grid_pulse"),
    ("card_flip", "3-block_swing"),
    ("cube_rotate", "3d_card_2"),
]


@pytest.mark.parametrize("base,slug", _GRID_CARD_SLUGS)
def test_ffmpeg_grid_card_base(base, slug, tiny_clip_red, tiny_clip_blue, tmp_path):
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    from cut_fx.config import TransitionConfig

    config = TransitionConfig(transition=slug, overlap_seconds=0.5)
    out = tmp_path / f"grid_card_{base}.mp4"
    engine = FFmpegEngine()
    result = engine.render_transition(tiny_clip_red, tiny_clip_blue, config, out)
    assert out.exists(), f"Output missing for base={base}"
    assert out.stat().st_size > 0, f"Empty output for base={base}"
    assert result.engine_used == "ffmpeg"
