"""Test each procedural film_retro base using catalog slugs."""
import pytest

from cut_fx.engines.procedural import ProceduralEngine

# Catalog slugs mapping to each film_retro procedural base
_FILM_RETRO_SLUGS = [
    ("grain_fade", "film_browse"),
    ("vhs_blur", None),   # find dynamically if needed
    ("sepia_push", "bandw_arrows"),
]


def _get_vhs_slug():
    """Find first slug with base==vhs_blur."""
    from cut_fx.catalog.mapping import load_engine_mapping
    m = load_engine_mapping()
    for slug, plan in m.items():
        if plan.get("engine") == "procedural" and plan.get("base") == "vhs_blur":
            return slug
    return None


@pytest.mark.parametrize("base,slug", [
    ("grain_fade", "film_browse"),
    ("sepia_push", "bandw_arrows"),
])
def test_procedural_film_retro_base(base, slug, tiny_clip_red, tiny_clip_blue, tmp_path):
    if not ProceduralEngine.available():
        pytest.skip("cv2/numpy not installed")
    from cut_fx.config import TransitionConfig

    config = TransitionConfig(transition=slug, overlap_seconds=0.5)
    out = tmp_path / f"film_retro_{base}.mp4"
    engine = ProceduralEngine()
    result = engine.render_transition(tiny_clip_red, tiny_clip_blue, config, out)
    assert out.exists(), f"Output missing for base={base}"
    assert out.stat().st_size > 0, f"Empty output for base={base}"
    assert result.engine_used == "procedural"


def test_procedural_vhs_blur_if_exists(tiny_clip_red, tiny_clip_blue, tmp_path):
    if not ProceduralEngine.available():
        pytest.skip("cv2/numpy not installed")
    slug = _get_vhs_slug()
    if slug is None:
        pytest.skip("No vhs_blur slug found in catalog")
    from cut_fx.config import TransitionConfig

    config = TransitionConfig(transition=slug, overlap_seconds=0.5)
    out = tmp_path / "film_retro_vhs_blur.mp4"
    engine = ProceduralEngine()
    result = engine.render_transition(tiny_clip_red, tiny_clip_blue, config, out)
    assert out.exists()
    assert out.stat().st_size > 0
