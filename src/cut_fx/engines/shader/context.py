# Filepath: src/cut_fx/engines/shader/context.py
# Condensed Description: Manage moderngl standalone context lifecycle and GLSL shader path registry.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: cut_fx.exceptions / External: moderngl (optional)
# Exposes: create_context, has_gpu_context, require_gpu_context, SHADERS, BASE_TO_SHADER

from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

_ctx = None  # module-level moderngl context cache


def create_context():
    """Create or return cached moderngl standalone context. Returns None if unavailable."""
    global _ctx
    if _ctx is not None:
        return _ctx
    try:
        import moderngl

        _ctx = moderngl.create_standalone_context()
        logger.debug("moderngl standalone context created")
        return _ctx
    except ImportError:
        logger.debug("moderngl not installed; GPU context unavailable")
        return None
    except Exception as exc:
        logger.debug(f"moderngl context creation failed: {exc}")
        return None


def has_gpu_context() -> bool:
    """Return True if a moderngl context can be created."""
    return create_context() is not None


def require_gpu_context():
    """Return moderngl context or raise EngineUnavailable."""
    ctx = create_context()
    if ctx is None:
        from cut_fx.exceptions import EngineUnavailable

        raise EngineUnavailable(
            "shader",
            "moderngl GPU context unavailable",
            "pip install cut-fx[shader] and ensure a GPU is present",
        )
    return ctx


_GLSL_DIR = Path(__file__).parent / "glsl"

SHADERS: dict[str, Path] = {
    "refraction": _GLSL_DIR / "refraction.glsl",
    "lens_flare": _GLSL_DIR / "lens_flare.glsl",
    "dissolve": _GLSL_DIR / "dissolve.glsl",
    "warp": _GLSL_DIR / "warp.glsl",
}

BASE_TO_SHADER: dict[str, str] = {
    "refraction": "refraction",
    "lens_flare": "lens_flare",
    "dissolve": "dissolve",
    "warp": "warp",
    "zoom_blur": "warp",
    "spin": "warp",
    "burst": "lens_flare",
    "radial_mask": "dissolve",
}
