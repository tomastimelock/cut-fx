"""Regression tests for edge cases and previously reported bugs."""
import warnings

import pytest
from pydantic import ValidationError

from cut_fx.config import TransitionConfig
from cut_fx.exceptions import InvalidConfig


def test_special_char_slug_cut_and_flash():
    """'Cut & Flash' should be resolvable as cut_and_flash."""
    from cut_fx.catalog.loader import _resolve_name

    entry = _resolve_name("cut_and_flash")
    assert entry is not None, "cut_and_flash not in catalog or slug changed"
    assert entry["slug"] == "cut_and_flash"


def test_bandw_slug_resolves():
    """B&W Smear -> bandw_smear — ampersand slug conversion must work."""
    from cut_fx.catalog.loader import _resolve_name

    entry = _resolve_name("bandw_smear")
    assert entry is not None, "bandw_smear not found in catalog"
    assert entry["slug"] == "bandw_smear"


def test_none_direction_uses_default():
    """direction=None must not crash TransitionConfig construction."""
    config = TransitionConfig(transition="180_wipe", direction=None)
    assert config.direction is None


def test_zero_overlap_raises():
    with pytest.raises((InvalidConfig, ValidationError)):
        TransitionConfig(transition="180_wipe", overlap_seconds=0.0)


def test_negative_overlap_raises():
    with pytest.raises((InvalidConfig, ValidationError)):
        TransitionConfig(transition="180_wipe", overlap_seconds=-0.5)


def test_negative_intensity_raises():
    with pytest.raises((InvalidConfig, ValidationError)):
        TransitionConfig(transition="180_wipe", intensity=-0.1)


def test_intensity_zero_allowed():
    """intensity=0 is a valid edge case (zero effect)."""
    config = TransitionConfig(transition="180_wipe", intensity=0.0)
    assert config.intensity == pytest.approx(0.0)


def test_overlap_clamped_on_short_clip(tiny_clip_red, tiny_clip_blue, tmp_path):
    """overlap_seconds much larger than clip must warn and clamp, not crash."""
    from cut_fx.api import apply_transition
    from cut_fx.engines.ffmpeg import FFmpegEngine

    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")

    out = tmp_path / "clamped.mp4"
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        apply_transition(
            tiny_clip_red, tiny_clip_blue, "180_wipe", out, overlap_seconds=99.0
        )
    assert out.exists(), "Output must exist even when overlap is clamped"
    assert any(
        "clamp" in str(warning.message).lower()
        or "overlap" in str(warning.message).lower()
        for warning in w
    ), f"Expected a clamp/overlap warning; got: {[str(x.message) for x in w]}"


def test_extra_fields_in_config_raise():
    """TransitionConfig forbids extra fields."""
    with pytest.raises((ValidationError, TypeError)):
        TransitionConfig(transition="180_wipe", nonexistent_field="oops")


def test_apply_sequence_wrong_length(tiny_clip_red, tiny_clip_blue):
    """apply_sequence raises ValueError when transitions count mismatches clips."""
    from cut_fx.api import apply_sequence
    import tempfile, pathlib

    with pytest.raises(ValueError):
        apply_sequence(
            clips=[tiny_clip_red, tiny_clip_blue],
            transitions=[],  # should be 1 transition for 2 clips
            output=pathlib.Path(tempfile.mktemp(suffix=".mp4")),
        )
