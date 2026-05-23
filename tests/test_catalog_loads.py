from cut_fx.catalog.loader import load_catalog


def test_catalog_loads():
    cat = load_catalog()
    assert cat["transition_count"] == 559
    assert len(cat["transitions"]) == 559
