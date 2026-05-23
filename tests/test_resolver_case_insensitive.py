from cut_fx.catalog.loader import get_transition_info


def test_case_insensitive():
    a = get_transition_info("atomic_teleport")
    b = get_transition_info("ATOMIC_TELEPORT")
    assert a["slug"] == b["slug"]


def test_mixed_case_slug():
    a = get_transition_info("180_wipe")
    b = get_transition_info("180_WIPE")
    assert a["slug"] == b["slug"]
