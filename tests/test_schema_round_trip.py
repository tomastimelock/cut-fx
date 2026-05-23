import pytest

from cut_fx.schema.parser import parse_llm_response


def test_round_trip_plain_json():
    text = '{"transition": "180_wipe", "overlap_seconds": 0.5}'
    config = parse_llm_response(text)
    assert config.transition == "180_wipe"
    assert config.overlap_seconds == pytest.approx(0.5)


def test_round_trip_from_llm_noise():
    """Simulates LLM wrapping JSON in prose."""
    text = 'Here is the config: {"transition": "atomic_teleport"} — apply it now.'
    config = parse_llm_response(text)
    assert config.transition == "atomic_teleport"


def test_round_trip_markdown_fence():
    """JSON inside a markdown code fence."""
    text = "```json\n{\"transition\": \"cut_and_flash\", \"intensity\": 1.2}\n```"
    config = parse_llm_response(text)
    assert config.transition == "cut_and_flash"
    assert config.intensity == pytest.approx(1.2)


def test_round_trip_invalid_raises():
    from cut_fx.exceptions import InvalidConfig

    with pytest.raises(InvalidConfig):
        parse_llm_response("no json here at all")
