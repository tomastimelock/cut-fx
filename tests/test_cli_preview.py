import pytest

from cut_fx.cli import main
from cut_fx.engines.ffmpeg import FFmpegEngine


def test_cli_preview(tmp_path, capsys):
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    out = tmp_path / "preview.mp4"
    rc = main(["preview", "--transition", "180_wipe", "--out", str(out)])
    assert rc == 0
    assert out.exists()
    assert out.stat().st_size > 0


def test_cli_preview_prints_path(tmp_path, capsys):
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")
    out = tmp_path / "preview_path.mp4"
    main(["preview", "--transition", "180_wipe", "--out", str(out)])
    captured = capsys.readouterr()
    assert str(out) in captured.out.strip()
