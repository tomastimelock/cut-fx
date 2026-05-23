from cut_fx.catalog.loader import load_catalog
from cut_fx.catalog.mapping import load_engine_mapping


def test_all_slugs_mapped():
    slugs = {t["slug"] for t in load_catalog()["transitions"]}
    mapping = load_engine_mapping()
    missing = slugs - set(mapping.keys())
    assert not missing, f"Missing from engine_mapping: {missing}"


def test_mapping_has_required_keys():
    mapping = load_engine_mapping()
    for slug, plan in list(mapping.items())[:20]:
        assert "engine" in plan, f"{slug} missing 'engine' key"
