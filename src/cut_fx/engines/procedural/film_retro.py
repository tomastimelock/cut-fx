# Filepath: src/cut_fx/engines/procedural/film_retro.py
# Condensed Description: Three film-retro frame transition bases operating on numpy BGR arrays.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.engines.procedural.compositor / External: cv2, numpy
# Exposes: grain_fade, vhs_blur, sepia_push, FILM_RETRO_BASES
# Configuration: N/A

from __future__ import annotations

import math

import cv2
import numpy as np

from cut_fx.engines.procedural.compositor import alpha_composite

_SEPIA_MATRIX = np.array(
    [[0.131, 0.168, 0.189], [0.168, 0.686, 0.349], [0.189, 0.769, 0.393]],
    dtype=np.float32,
)


def grain_fade(
    frame_a: np.ndarray,
    frame_b: np.ndarray,
    progress: float,
    params: dict,
) -> np.ndarray:
    """Blend frames with film grain whose intensity peaks at mid-transition."""
    base = alpha_composite(frame_a, frame_b, progress).astype(np.float32)
    grain_amount: float = float(params.get("grain_amount", 0.3))
    envelope = 1.0 - abs(progress - 0.5) * 2.0
    sigma = grain_amount * 50.0 * envelope
    if sigma > 0:
        grain = np.random.normal(0, sigma, base.shape).astype(np.float32)
        base = base + grain
    return np.clip(base, 0, 255).astype(np.uint8)


def vhs_blur(
    frame_a: np.ndarray,
    frame_b: np.ndarray,
    progress: float,
    params: dict,
) -> np.ndarray:
    """Blend frames with horizontal motion blur, chromatic shift and brightness flicker."""
    blended = alpha_composite(frame_a, frame_b, progress).astype(np.float32)
    intensity: float = float(params.get("intensity", 1.0))
    kernel_w = max(1, int(15 * intensity)) | 1
    kernel = np.zeros((1, kernel_w), dtype=np.float32)
    kernel[0, :] = 1.0 / kernel_w
    blurred = cv2.filter2D(blended, -1, kernel)

    b, g, r = cv2.split(blurred.astype(np.uint8))
    r = np.roll(r, 2, axis=1)
    b = np.roll(b, -2, axis=1)
    result = cv2.merge([b, g, r]).astype(np.float32)

    flicker = 0.95 + 0.10 * (math.sin(progress * math.pi * 4) * 0.5 + 0.5)
    result = result * flicker
    return np.clip(result, 0, 255).astype(np.uint8)


def sepia_push(
    frame_a: np.ndarray,
    frame_b: np.ndarray,
    progress: float,
    params: dict,
) -> np.ndarray:
    """Blend frames and apply a sepia tone that peaks at mid-transition."""
    blended = alpha_composite(frame_a, frame_b, progress).astype(np.float32) / 255.0
    strength: float = float(params.get("strength", 0.7))

    b, g, r = cv2.split(blended)
    r_out = np.clip(r * 0.393 + g * 0.769 + b * 0.189, 0, 1)
    g_out = np.clip(r * 0.349 + g * 0.686 + b * 0.168, 0, 1)
    b_out = np.clip(r * 0.272 + g * 0.534 + b * 0.131, 0, 1)
    sepia = cv2.merge([b_out, g_out, r_out])

    envelope = math.sin(progress * math.pi) * strength
    result = blended + envelope * (sepia - blended)
    return np.clip(result * 255.0, 0, 255).astype(np.uint8)


FILM_RETRO_BASES = ["grain_fade", "vhs_blur", "sepia_push"]
