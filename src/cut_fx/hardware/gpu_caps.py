# Filepath: src/cut_fx/hardware/gpu_caps.py
# Condensed Description: Probe for a moderngl GPU context and report availability.
# Architecture Layer: Hardware
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: moderngl (optional)
# Exposes: gpu_caps, has_gpu_context
# Configuration: N/A

from __future__ import annotations

import logging

_log = logging.getLogger(__name__)


def gpu_caps() -> dict:
    """Probe for moderngl GPU context."""
    try:
        import moderngl
    except ImportError:
        _log.debug("moderngl not installed; GPU context unavailable")
        return {"available": False, "renderer": None, "backend": None}

    try:
        ctx = moderngl.create_standalone_context()
        renderer = ctx.info.get("GL_RENDERER", "unknown")
        ctx.release()
        return {"available": True, "renderer": renderer, "backend": "opengl"}
    except Exception as exc:
        _log.debug(f"GPU context creation failed: {exc}")
        return {"available": False, "renderer": None, "backend": None}


def has_gpu_context() -> bool:
    """Return True if a moderngl GPU context can be created."""
    return gpu_caps()["available"]
