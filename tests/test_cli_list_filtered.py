import pytest

from cut_fx.cli import main


def test_list_filtered_digital_glitch(capsys):
    main(["list", "--category", "digital_glitch"])
    captured = capsys.readouterr()
    lines = [l for l in captured.out.splitlines() if l.strip()]
    assert len(lines) >= 1, "digital_glitch should have at least one entry"
    assert len(lines) <= 60, f"digital_glitch has unexpectedly many entries: {len(lines)}"


def test_list_filtered_motion(capsys):
    main(["list", "--category", "motion"])
    captured = capsys.readouterr()
    lines = [l for l in captured.out.splitlines() if l.strip()]
    assert len(lines) >= 1


def test_list_filtered_nonexistent_category(capsys):
    main(["list", "--category", "nonexistent_category_xyz"])
    captured = capsys.readouterr()
    lines = [l for l in captured.out.splitlines() if l.strip()]
    assert len(lines) == 0
