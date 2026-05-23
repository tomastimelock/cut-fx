from cut_fx.catalog.loader import load_catalog


def test_unique_slugs():
    slugs = [t["slug"] for t in load_catalog()["transitions"]]
    assert len(slugs) == len(set(slugs))
