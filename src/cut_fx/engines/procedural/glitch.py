# Filepath: src/cut_fx/engines/procedural/glitch.py
# Condensed Description: Four digital-glitch frame transition bases operating on numpy BGR arrays.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.engines.procedural.compositor / External: cv2, numpy
# Exposes: pixel_sort, rgb_split, scan_lines, block_corrupt, GLITCH_BASES
# Configuration: N/A

from __future__ import annotations

import cv2
import numpy as np

from cut_fx.engines.procedural.compositor import alpha_composite


def pixel_sort(
    frame_a: np.ndarray,
    frame_b: np.ndarray,
    progress: float,
    params: dict,
) -> np.ndarray:
    """Sort luminance rows in frame_a in a growing band, then blend toward frame_b."""
    direction: str = params.get("direction", "horizontal")
    threshold: float = float(params.get("threshold", 0.5))

    src = frame_a.copy()
    h, w = src.shape[:2]
    band = int(h * progress) if direction == "horizontal" else int(w * progress)

    if direction == "horizontal":
        for row in range(min(band, h)):
            luma = src[row, :, :].mean(axis=1)
            mask = luma > (threshold * 255)
            indices = np.argsort(luma[mask])
            row_pixels = src[row, mask]
            src[row][np.where(mask)[0]] = row_pixels[indices]
    else:
        src_t = src.transpose(1, 0, 2).copy()
        for col in range(min(band, w)):
            luma = src_t[col, :, :].mean(axis=1)
            mask = luma > (threshold * 255)
            indices = np.argsort(luma[mask])
            col_pixels = src_t[col, mask]
            src_t[col][np.where(mask)[0]] = col_pixels[indices]
        src = src_t.transpose(1, 0, 2).copy()

    return alpha_composite(src, frame_b, progress)


def rgb_split(
    frame_a: np.ndarray,
    frame_b: np.ndarray,
    progress: float,
    params: dict,
) -> np.ndarray:
    """Blend frames and apply horizontal RGB channel shift for a glitch look."""
    blended = alpha_composite(frame_a, frame_b, progress)
    offset = int(params.get("offset", 8) * progress * 2)
    if offset == 0:
        return blended
    r, g, b = cv2.split(blended)
    r = np.roll(r, offset, axis=1)
    b = np.roll(b, -offset, axis=1)
    return cv2.merge([r, g, b])


def scan_lines(
    frame_a: np.ndarray,
    frame_b: np.ndarray,
    progress: float,
    params: dict,
) -> np.ndarray:
    """Blend frames and overlay scrolling darkened horizontal scan lines."""
    blended = alpha_composite(frame_a, frame_b, progress).astype(np.float32)
    h = blended.shape[0]
    frequency: int = int(params.get("frequency", 6))
    scroll_offset = int(progress * frequency * 4) % frequency
    for row in range(h):
        if (row + scroll_offset) % frequency == 0:
            blended[row] *= 0.7
    return np.clip(blended, 0, 255).astype(np.uint8)


def block_corrupt(
    frame_a: np.ndarray,
    frame_b: np.ndarray,
    progress: float,
    params: dict,
) -> np.ndarray:
    """Replace 16x16 blocks with frame_a or frame_b by probability, with color noise at peak."""
    intensity: float = float(params.get("intensity", 0.5))
    prob_b = progress * intensity
    seed = int(progress * 10000)
    rng = np.random.default_rng(seed)

    result = frame_a.copy()
    h, w = frame_a.shape[:2]
    block = 16

    for y in range(0, h, block):
        for x in range(0, w, block):
            r_val = rng.random()
            y2, x2 = min(y + block, h), min(x + block, w)
            if r_val < prob_b:
                if rng.random() < 0.10 * progress:
                    color = rng.integers(0, 256, size=3, dtype=np.uint8)
                    result[y:y2, x:x2] = color
                else:
                    result[y:y2, x:x2] = frame_b[y:y2, x:x2]

    return result


GLITCH_BASES = ["pixel_sort", "rgb_split", "scan_lines", "block_corrupt"]
