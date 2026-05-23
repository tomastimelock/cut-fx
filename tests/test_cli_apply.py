import pytest

from cut_fx.cli import main
from cut_fx.engines.ffmpeg import FFmpegEngine


def test_cli_apply(tiny_clip_red, tiny_clip_blue, tmp_path, capsys):
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    out = tmp_path / "cli_apply_out.mp4"
    rc = main([
        "apply",
        "--in1", str(tiny_clip_red),
        "--in2", str(tiny_clip_blue),
        "--transition", "180_wipe",
        "--out", str(out),
    ])
    assert rc == 0
    assert out.exists()
    assert out.stat().st_size > 0


def test_cli_apply_prints_output_path(tiny_clip_red, tiny_clip_blue, tmp_path, capsys):
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    out = tmp_path / "cli_apply_path.mp4"
    main([
        "apply",
        "--in1", str(tiny_clip_red),
        "--in2", str(tiny_clip_blue),
        "--transition", "180_wipe",
        "--out", str(out),
    ])
    captured = capsys.readouterr()
    assert str(out) in captured.out.strip()
