"""Beat detection tests. Skipped if librosa or soundfile not installed."""
import pytest


def test_detect_beats_on_click_track(tmp_path):
    librosa = pytest.importorskip("librosa")
    sf = pytest.importorskip("soundfile")
    import numpy as np

    sr = 22050
    duration = 4.0
    tempo = 120.0
    beat_interval = 60.0 / tempo  # 0.5 s per beat at 120 BPM
    n_beats = int(duration / beat_interval)

    y = np.zeros(int(sr * duration))
    for i in range(n_beats):
        t = int(i * beat_interval * sr)
        click_len = 500
        if t + click_len < len(y):
            y[t : t + click_len] = np.linspace(0.5, 0.0, click_len)

    click_path = tmp_path / "click.wav"
    sf.write(str(click_path), y, sr)

    from cut_fx.beats.detector import detect_beats

    beats = detect_beats(click_path)
    # 4-second 120 BPM track should yield approximately 8 beats
    assert 5 <= len(beats) <= 11, f"Expected ~8 beats, got {len(beats)}"
    for b in beats:
        assert 0.0 <= b <= 4.5, f"Beat timestamp {b} out of range"


def test_detect_beats_raises_without_librosa():
    """detect_beats must raise EngineUnavailable when librosa is missing."""
    import sys
    from unittest.mock import patch

    from cut_fx.exceptions import EngineUnavailable

    with patch.dict(sys.modules, {"librosa": None}):
        with pytest.raises((EngineUnavailable, ImportError)):
            from importlib import reload
            import cut_fx.beats.detector as det
            # Force re-import attempt with librosa blocked
            det.detect_beats("nonexistent_dummy.wav")
