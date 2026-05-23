import pytest

from cut_fx.cli import main


def test_list_all(capsys):
    main(["list"])
    captured = capsys.readouterr()
    lines = [l for l in captured.out.splitlines() if l.strip()]
    assert len(lines) == 559


def test_list_returns_zero_exit_code(capsys):
    rc = main(["list"])
    assert rc == 0
