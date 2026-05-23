"""Test each overlay shape_mask base using catalog slugs. Skipped if web_overlay not installed."""
import pytest

# Catalog slugs mapping to each shape_mask overlay base
_SHAPE_MASK_SLUGS = [
    ("radial_mask", "3-way_split"),
    ("circle", "circle"),
    ("diamond", None),   # will look up dynamically
    ("blast_door", "blast_door"),
]


def _get_overlay_engine():
    from cut_fx.engines.overlay import OverlayEngine
    if not OverlayEngine.available():
        pytest.skip("web_overlay/playwright not installed")
    return OverlayEngine()


@pytest.mark.parametrize("base,slug", [
    ("radial_mask", "3-way_split"),
    ("circle", "circle"),
    ("blast_door", "blast_door"),
])
def test_overlay_shape_mask_base(base, slug, tiny_clip_red, tiny_clip_blue, tmp_path):
    engine = _get_overlay_engine()
    from cut_fx.config import TransitionConfig

    config = TransitionConfig(transition=slug, overlap_seconds=0.5)
    out = tmp_path / f"shape_mask_{base}.mp4"
    result = engine.render_transition(tiny_clip_red, tiny_clip_blue, config, out)
    assert out.exists(), f"Output missing for base={base}"
    assert out.stat().st_size > 0, f"Empty output for base={base}"
