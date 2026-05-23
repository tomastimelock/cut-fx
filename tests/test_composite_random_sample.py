"""Random sample of transitions to catch rendering regressions."""
import random

import pytest

from cut_fx.api import apply_transition
from cut_fx.catalog.loader import get_transition_info, list_transitions
from cut_fx.catalog.mapping import load_engine_mapping
from cut_fx.engines.ffmpeg import FFmpegEngine
from cut_fx.engines.overlay import OverlayEngine


def _is_overlay_safe(slug: str) -> bool:
    """Return True if the transition can render without overlay engine."""
    m = load_engine_mapping()
    plan = m.get(slug, {})
    engine = plan.get("engine", "ffmpeg")
    if engine == "ffmpeg" or engine == "procedural":
        return True
    if engine == "composite":
        components = plan.get("components", [])
        return all(c.get("engine") in ("ffmpeg", "procedural") for c in components)
    # overlay/shader engine directly
    return OverlayEngine.available()


def test_random_ffmpeg_transitions(tiny_clip_red, tiny_clip_blue, tmp_path):
    """Sample 10 random ffmpeg-engine transitions."""
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    rng = random.Random(42)
    m = load_engine_mapping()
    ffmpeg_slugs = [slug for slug, plan in m.items() if plan.get("engine") == "ffmpeg"]
    sample = rng.sample(ffmpeg_slugs, min(10, len(ffmpeg_slugs)))
    for slug in sample:
        out = tmp_path / f"rnd_{slug}.mp4"
        apply_transition(tiny_clip_red, tiny_clip_blue, slug, out, overlap_seconds=0.4)
        assert out.exists(), f"No output for {slug}"
        assert out.stat().st_size > 0, f"Empty output for {slug}"


def test_random_general_fx_no_overlay(tiny_clip_red, tiny_clip_blue, tmp_path):
    """Sample general_fx composites that use only ffmpeg/procedural."""
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    rng = random.Random(42)
    general_fx = list_transitions(category="general_fx")
    safe_slugs = [
        get_transition_info(name)["slug"]
        for name in general_fx
        if _is_overlay_safe(get_transition_info(name)["slug"])
    ]
    if not safe_slugs:
        pytest.skip("No overlay-safe general_fx transitions found")
    sample = rng.sample(safe_slugs, min(5, len(safe_slugs)))
    for slug in sample:
        out = tmp_path / f"gfx_{slug}.mp4"
        apply_transition(tiny_clip_red, tiny_clip_blue, slug, out, overlap_seconds=0.4)
        assert out.exists(), f"No output for {slug}"
        assert out.stat().st_size > 0, f"Empty output for {slug}"
