# cut_fx/data

Two JSON files ship with the wheel:

## transitions_catalog.json

559 named transitions across 11 taxonomy buckets. Schema:

```json
{
  "schema_version": "1.0",
  "transition_count": 559,
  "categories": ["motion", "rotation", "shape_mask", "optical_blur", "light_fx",
                  "particle_nature", "graphic_stylized", "digital_glitch",
                  "grid_card_layout", "film_retro", "general_fx"],
  "transitions": [
    {"name": "180 Wipe", "slug": "180_wipe", "categories": ["motion"], "description": "..."},
    ...
  ]
}
```

## engine_mapping.json

Maps each slug to a render plan. Two shapes:

Simple (one engine):

```json
{"engine": "ffmpeg", "base": "slide", "params": {"direction": "right"}, "primary_category": "motion", "duration_default": 0.5}
```

Composite (general_fx):

```json
{"engine": "composite", "components": [...], "primary_category": "general_fx", "duration_default": 0.6}
```

## Adding a new named transition

1. Add an entry to `transitions_catalog.json` with a unique slug, display name, category, and description.
2. Add a corresponding entry to `engine_mapping.json` with the engine, base, params, and duration_default.
3. Run `pytest tests/test_engine_mapping_complete.py` to verify.
4. Bump the version and release.
