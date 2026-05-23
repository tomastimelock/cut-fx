import pytest

from cut_fx.catalog.loader import load_catalog
from cut_fx.schema.generator import transition_spec_schema


def test_schema_is_dict_with_required_keys():
    schema = transition_spec_schema()
    assert isinstance(schema, dict)
    assert schema.get("type") == "object"
    assert "properties" in schema
    assert "transition" in schema["properties"]


def test_schema_enum_has_all_slugs():
    schema = transition_spec_schema()
    slugs = {t["slug"] for t in load_catalog()["transitions"]}
    schema_slugs = set(schema["properties"]["transition"]["enum"])
    assert slugs == schema_slugs


def test_schema_transition_enum_count():
    schema = transition_spec_schema()
    assert len(schema["properties"]["transition"]["enum"]) == 559


def test_schema_valid_json_schema():
    jsonschema = pytest.importorskip("jsonschema")
    schema = transition_spec_schema()
    # Should not raise for a valid schema
    jsonschema.Draft202012Validator.check_schema(schema)
