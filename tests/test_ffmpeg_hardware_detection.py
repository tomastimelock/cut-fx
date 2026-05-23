"""Tests for ffmpeg hardware encoder detection."""
from cut_fx.hardware.ffmpeg_caps import ffmpeg_caps


def test_ffmpeg_caps_returns_dict():
    caps = ffmpeg_caps()
    assert isinstance(caps, dict)


def test_ffmpeg_caps_has_hw_keys():
    caps = ffmpeg_caps()
    for key in ("nvenc", "videotoolbox", "qsv", "amf"):
        assert key in caps, f"Expected key {key!r} in caps"
        assert isinstance(caps[key], bool), f"caps[{key!r}] must be bool"


def test_ffmpeg_caps_has_available_encoders_key():
    caps = ffmpeg_caps()
    assert "available_encoders" in caps
    assert isinstance(caps["available_encoders"], list)


def test_ffmpeg_caps_does_not_crash():
    """Must not raise even if no GPU is present."""
    caps = ffmpeg_caps()
    assert caps is not None
