from cut_fx.catalog.loader import get_transition_info


def test_display_name_resolves():
    info = get_transition_info("Atomic Teleport")
    assert info["slug"] == "atomic_teleport"


def test_display_name_180_wipe():
    info = get_transition_info("180 Wipe")
    assert info["slug"] == "180_wipe"
