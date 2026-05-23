from cut_fx.catalog.loader import get_transition_info


def test_slug_resolves():
    info = get_transition_info("atomic_teleport")
    assert info["slug"] == "atomic_teleport"


def test_slug_180_wipe_resolves():
    info = get_transition_info("180_wipe")
    assert info["slug"] == "180_wipe"
    assert "name" in info
    assert "categories" in info
