"""Test each overlay light_fx base using catalog slugs. Skipped if web_overlay not installed."""
import pytest

# Catalog slugs mapping to each light_fx overlay base
_LIGHT_FX_SLUGS = [
    ("flash", "basic_flash"),
    ("glow", "crescent_sparks"),
    ("streak", None),   # check if streak exists in catalog
    ("lens", "cyber_flare"),
    ("burst", "blast_door"),
]


def _get_overlay_engine():
    from cut_fx.engines.overlay import OverlayEngine
    if not OverlayEngine.available():
        pytest.skip("web_overlay/playwright not installed")
    return OverlayEngine()


@pytest.mark.parametrize("base,slug", [
    ("flash", "basic_flash"),
    ("glow", "crescent_sparks"),
    ("lens", "cyber_flare"),
    ("burst", "blast_door"),
])
def test_overlay_light_fx_base(base, slug, tiny_clip_red, tiny_clip_blue, tmp_path):
    engine = _get_overlay_engine()
    from cut_fx.config import TransitionConfig

    config = TransitionConfig(transition=slug, overlap_seconds=0.5)
    out = tmp_path / f"light_fx_{base}.mp4"
    result = engine.render_transition(tiny_clip_red, tiny_clip_blue, config, out)
    assert out.exists(), f"Output missing for base={base}"
    assert out.stat().st_size > 0, f"Empty output for base={base}"
    assert result.engine_used == "overlay"
