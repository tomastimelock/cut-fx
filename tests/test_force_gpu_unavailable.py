"""Test that gpu='force' raises EngineUnavailable when no hardware encoder exists."""
import pytest
from unittest.mock import patch

from cut_fx.config import TransitionConfig
from cut_fx.exceptions import EngineUnavailable
from cut_fx.resolver import resolve_and_render


def test_force_gpu_raises_when_no_hardware_encoder(tiny_clip_red, tiny_clip_blue, tmp_path):
    """gpu='force' must raise EngineUnavailable if no HW encoder is found."""
    no_hw = {
        "nvenc": False,
        "videotoolbox": False,
        "qsv": False,
        "amf": False,
        "available_encoders": [],
    }
    out = tmp_path / "force_gpu.mp4"
    config = TransitionConfig(transition="180_wipe", gpu="force", overlap_seconds=0.4)
    # runner does a lazy `from cut_fx.hardware import ffmpeg_caps` — patch the module attribute
    with patch("cut_fx.hardware.ffmpeg_caps", return_value=no_hw):
        with pytest.raises(EngineUnavailable):
            resolve_and_render("180_wipe", tiny_clip_red, tiny_clip_blue, config, out)


def test_force_gpu_config_accepts_force_value():
    """TransitionConfig must accept gpu='force'."""
    config = TransitionConfig(transition="180_wipe", gpu="force")
    assert config.gpu == "force"
