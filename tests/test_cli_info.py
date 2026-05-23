import json

from cut_fx.cli import main


def test_info_valid_json(capsys):
    main(["info", "atomic_teleport"])
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert data["slug"] == "atomic_teleport"


def test_info_has_name_and_categories(capsys):
    main(["info", "180_wipe"])
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert "name" in data
    assert "categories" in data
    assert data["slug"] == "180_wipe"
