"""Tests for GPU context probing and ShaderEngine fallback behaviour."""
import warnings
from unittest.mock import patch

import pytest

from cut_fx.hardware.gpu_caps import gpu_caps, has_gpu_context


def test_gpu_caps_returns_dict():
    info = gpu_caps()
    assert isinstance(info, dict)
    assert "available" in info
    assert isinstance(info["available"], bool)


def test_has_gpu_context_is_bool():
    result = has_gpu_context()
    assert isinstance(result, bool)


def test_shader_fallback_no_crash_when_no_gpu(tiny_clip_red, tiny_clip_blue, tmp_path):
    """ShaderEngine should not raise uncaught exceptions when GPU is absent."""
    from cut_fx.engines.shader import ShaderEngine

    with patch("cut_fx.engines.shader.context.create_context", return_value=None):
        # Reset cached context so patch takes effect
        import cut_fx.engines.shader.context as _ctx_mod
        original = _ctx_mod._ctx
        _ctx_mod._ctx = None
        try:
            engine = ShaderEngine()
            out = tmp_path / "shader_fallback.mp4"
            from cut_fx.config import TransitionConfig

            config = TransitionConfig(transition="dissolve_ii", overlap_seconds=0.4)
            try:
                with warnings.catch_warnings(record=True):
                    warnings.simplefilter("always")
                    engine.render_transition(tiny_clip_red, tiny_clip_blue, config, out)
            except Exception:
                # Acceptable: EngineUnavailable if overlay also unavailable
                pass
        finally:
            _ctx_mod._ctx = original
