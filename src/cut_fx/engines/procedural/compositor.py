# Filepath: src/cut_fx/engines/procedural/compositor.py
# Condensed Description: Blend two BGR numpy frames by alpha or spatial mask.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: numpy
# Exposes: alpha_composite, composite_with_mask
# Configuration: N/A

from __future__ import annotations

import numpy as np


def alpha_composite(frame_a: np.ndarray, frame_b: np.ndarray, alpha: float) -> np.ndarray:
    """Blend two BGR frames: result = alpha*B + (1-alpha)*A."""
    a = frame_a.astype(np.float32)
    b = frame_b.astype(np.float32)
    return np.clip(a + alpha * (b - a), 0, 255).astype(np.uint8)


def composite_with_mask(frame_a: np.ndarray, frame_b: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Composite B over A using a float mask (0=A, 1=B) of same spatial size."""
    a = frame_a.astype(np.float32)
    b = frame_b.astype(np.float32)
    m = mask[:, :, np.newaxis]
    return np.clip(a + m * (b - a), 0, 255).astype(np.uint8)
