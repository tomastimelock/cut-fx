"""Smoke test for ShaderEngine. Skipped if moderngl or GPU context unavailable."""
import pytest


def test_shader_engine_available_attr():
    """ShaderEngine.available() must not crash."""
    from cut_fx.engines.shader import ShaderEngine
    result = ShaderEngine.available()
    assert isinstance(result, bool)


def test_shader_render_dissolve_ii(tiny_clip_red, tiny_clip_blue, tmp_path):
    moderngl = pytest.importorskip("moderngl")
    from cut_fx.engines.shader import ShaderEngine
    from cut_fx.engines.shader.context import has_gpu_context

    if not has_gpu_context():
        pytest.skip("no GPU context available")

    from cut_fx.config import TransitionConfig

    config = TransitionConfig(transition="dissolve_ii", overlap_seconds=0.4)
    out = tmp_path / "shader_dissolve_ii.mp4"
    engine = ShaderEngine()
    result = engine.render_transition(tiny_clip_red, tiny_clip_blue, config, out)
    assert out.exists()
    assert out.stat().st_size > 0
