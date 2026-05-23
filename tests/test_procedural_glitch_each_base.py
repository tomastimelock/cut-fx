"""Test each procedural glitch base using catalog slugs."""
import pytest

from cut_fx.engines.procedural import ProceduralEngine

# Catalog slugs mapping to each glitch procedural base
_GLITCH_SLUGS = [
    ("pixel_sort", "cyber_beehive"),
    ("rgb_split", "rgb_impact"),
    ("scan_lines", "console_buzz"),
    ("block_corrupt", "capture_glitch_2"),
]


@pytest.mark.parametrize("base,slug", _GLITCH_SLUGS)
def test_procedural_glitch_base(base, slug, tiny_clip_red, tiny_clip_blue, tmp_path):
    if not ProceduralEngine.available():
        pytest.skip("cv2/numpy not installed")
    from cut_fx.config import TransitionConfig

    config = TransitionConfig(transition=slug, overlap_seconds=0.5)
    out = tmp_path / f"glitch_{base}.mp4"
    engine = ProceduralEngine()
    result = engine.render_transition(tiny_clip_red, tiny_clip_blue, config, out)
    assert out.exists(), f"Output missing for base={base}"
    assert out.stat().st_size > 0, f"Empty output for base={base}"
    assert result.engine_used == "procedural"
