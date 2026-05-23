import json

from cut_fx.cli import main


def test_gpu_returns_json(capsys):
    rc = main(["gpu"])
    assert rc == 0
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert isinstance(data, dict)


def test_gpu_has_ffmpeg_and_gpu_keys(capsys):
    main(["gpu"])
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert "ffmpeg" in data
    assert "gpu" in data
    assert "nvenc" in data["ffmpeg"]
    assert "available" in data["gpu"]
