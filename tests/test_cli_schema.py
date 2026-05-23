import json

from cut_fx.cli import main


def test_schema_valid_json(capsys):
    rc = main(["schema"])
    assert rc == 0
    captured = capsys.readouterr()
    schema = json.loads(captured.out)
    assert isinstance(schema, dict)
    assert schema.get("type") == "object"
    assert "transition" in schema["properties"]


def test_schema_pretty_flag(capsys):
    rc = main(["schema", "--pretty"])
    assert rc == 0
    captured = capsys.readouterr()
    # Pretty-printed output must still be valid JSON
    schema = json.loads(captured.out)
    assert "properties" in schema
