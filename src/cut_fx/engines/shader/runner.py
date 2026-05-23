# Filepath: src/cut_fx/engines/shader/runner.py
# Condensed Description: Offscreen GLSL shader rendering for transition overlap frames.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.engines.shader.context / External: moderngl, numpy, cv2
# Exposes: offscreen_render, frame_to_texture, render_frame

from __future__ import annotations

import logging
import struct
from pathlib import Path

import numpy as np

logger = logging.getLogger(__name__)

_VERT_SRC = """
#version 330 core
in vec2 in_vert;
out vec2 vTexCoord;
void main() {
    vTexCoord = in_vert * 0.5 + 0.5;
    gl_Position = vec4(in_vert, 0.0, 1.0);
}
"""


def _load_frag_src(glsl_path: Path) -> str:
    """Read and return GLSL fragment shader source."""
    return glsl_path.read_text(encoding="utf-8")


def frame_to_texture(ctx, frame: np.ndarray):
    """Upload a numpy BGR uint8 frame to a moderngl texture."""
    import cv2

    h, w = frame.shape[:2]
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    tex = ctx.texture((w, h), 3, rgb.tobytes())
    tex.filter = (ctx.LINEAR, ctx.LINEAR)
    return tex


def render_frame(
    ctx,
    prog,
    fbo,
    tex_a,
    tex_b,
    progress: float,
    width: int,
    height: int,
) -> np.ndarray:
    """Render one transition frame at given progress [0, 1]. Returns BGR uint8 array."""
    import cv2

    tex_a.use(location=0)
    tex_b.use(location=1)
    prog["uTextureA"] = 0
    prog["uTextureB"] = 1
    prog["uProgress"] = progress
    prog["uResolution"] = (float(width), float(height))

    fbo.use()
    ctx.clear(0.0, 0.0, 0.0)

    quad = ctx.buffer(struct.pack("8f", -1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0))
    vao = ctx.vertex_array(prog, quad, "in_vert")
    vao.render(ctx.TRIANGLE_STRIP)
    vao.release()
    quad.release()

    raw = fbo.read(components=3)
    arr = np.frombuffer(raw, dtype=np.uint8).reshape(height, width, 3)
    return cv2.cvtColor(np.flipud(arr), cv2.COLOR_RGB2BGR)


def offscreen_render(
    glsl_path: Path,
    frames_a: list[np.ndarray],
    frames_b: list[np.ndarray],
    n_overlap: int,
) -> list[np.ndarray]:
    """Render transition frames for the overlap region using the given GLSL shader.

    Returns a list of n_overlap BGR uint8 numpy arrays.
    """
    from cut_fx.engines.shader.context import require_gpu_context

    ctx = require_gpu_context()
    frag_src = _load_frag_src(glsl_path)
    prog = ctx.program(vertex_shader=_VERT_SRC, fragment_shader=frag_src)

    a_trans = frames_a[-n_overlap:]
    b_trans = frames_b[:n_overlap]
    h, w = a_trans[0].shape[:2]
    fbo = ctx.simple_framebuffer((w, h))

    out_frames: list[np.ndarray] = []
    for i, (fa, fb) in enumerate(zip(a_trans, b_trans)):
        progress = i / max(n_overlap - 1, 1)
        ta = frame_to_texture(ctx, fa)
        tb = frame_to_texture(ctx, fb)
        frame = render_frame(ctx, prog, fbo, ta, tb, progress, w, h)
        out_frames.append(frame)
        ta.release()
        tb.release()

    fbo.release()
    prog.release()
    logger.debug(f"offscreen_render: produced {len(out_frames)} transition frames")
    return out_frames
