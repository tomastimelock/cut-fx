from cut_fx.catalog.loader import load_catalog

KNOWN = {
    "motion",
    "rotation",
    "shape_mask",
    "optical_blur",
    "light_fx",
    "particle_nature",
    "graphic_stylized",
    "digital_glitch",
    "grid_card_layout",
    "film_retro",
    "general_fx",
}


def test_categories_known():
    for t in load_catalog()["transitions"]:
        for c in t.get("categories", []):
            assert c in KNOWN, f"{t['slug']} has unknown category {c!r}"


def test_categories_list_has_11():
    cats = load_catalog()["categories"]
    assert len(cats) == 11
    assert set(cats) == KNOWN
