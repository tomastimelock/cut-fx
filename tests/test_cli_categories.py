from cut_fx.cli import main


def test_categories(capsys):
    main(["categories"])
    captured = capsys.readouterr()
    lines = [l for l in captured.out.splitlines() if l.strip()]
    assert len(lines) == 11


def test_categories_known_names(capsys):
    main(["categories"])
    captured = capsys.readouterr()
    lines = [l.strip() for l in captured.out.splitlines() if l.strip()]
    expected = {
        "motion", "rotation", "shape_mask", "optical_blur", "light_fx",
        "particle_nature", "graphic_stylized", "digital_glitch",
        "grid_card_layout", "film_retro", "general_fx",
    }
    assert set(lines) == expected
