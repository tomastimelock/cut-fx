import subprocess
from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def tiny_clip_red(tmp_path_factory):
    """2-second 320x180 solid red clip (video only)."""
    out = tmp_path_factory.mktemp("clips") / "red.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "color=red:s=320x180:d=2",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            str(out),
        ],
        check=True,
        capture_output=True,
    )
    return out


@pytest.fixture(scope="session")
def tiny_clip_blue(tmp_path_factory):
    """2-second 320x180 solid blue clip (video only)."""
    out = tmp_path_factory.mktemp("clips") / "blue.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "color=blue:s=320x180:d=2",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            str(out),
        ],
        check=True,
        capture_output=True,
    )
    return out
