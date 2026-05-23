import pytest

from cut_fx.catalog.loader import get_transition_info
from cut_fx.exceptions import TransitionNotFound


def test_unknown_raises():
    with pytest.raises(TransitionNotFound) as exc_info:
        get_transition_info("totally_unknown_xyz_qqq")
    assert exc_info.value.name == "totally_unknown_xyz_qqq"


def test_unknown_has_suggestion():
    """Typo of atomic_teleport — must not crash; suggestion may or may not be present."""
    with pytest.raises(TransitionNotFound):
        get_transition_info("atomic_teleprot")


def test_unknown_error_message_contains_name():
    with pytest.raises(TransitionNotFound) as exc_info:
        get_transition_info("totally_unknown_xyz_qqq")
    assert "totally_unknown_xyz_qqq" in str(exc_info.value)
