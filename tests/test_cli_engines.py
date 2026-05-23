from cut_fx.cli import main


def test_engines_output(capsys):
    rc = main(["engines"])
    assert rc == 0
    captured = capsys.readouterr()
    lines = [l.strip() for l in captured.out.splitlines() if l.strip()]
    known_engines = {"ffmpeg", "procedural", "overlay", "shader"}
    # At minimum one known engine should be listed
    assert any(e in known_engines for e in lines), (
        f"Expected at least one of {known_engines}, got {lines}"
    )
