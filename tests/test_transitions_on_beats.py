"""transitions_on_beats integration test. Skipped if librosa or soundfile not installed."""
import pytest


def test_transitions_on_beats_basic(tiny_clip_red, tiny_clip_blue, tmp_path):
    pytest.importorskip("librosa")
    sf = pytest.importorskip("soundfile")
    import numpy as np

    from cut_fx.engines.ffmpeg import FFmpegEngine
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")

    # Build a synthetic click track
    sr = 22050
    duration = 4.0
    beat_interval = 0.5  # 120 BPM
    n_beats = int(duration / beat_interval)
    y = np.zeros(int(sr * duration))
    for i in range(n_beats):
        t = int(i * beat_interval * sr)
        if t + 500 < len(y):
            y[t : t + 500] = np.linspace(0.5, 0.0, 500)

    audio_path = tmp_path / "click.wav"
    sf.write(str(audio_path), y, sr)

    from cut_fx.beats.placer import transitions_on_beats

    out = tmp_path / "beat_sequence.mp4"
    result = transitions_on_beats(
        clips=[tiny_clip_red, tiny_clip_blue],
        audio=audio_path,
        transitions=["180_wipe"],
        output=out,
    )
    assert result.exists()
    assert result.stat().st_size > 0


def test_transitions_on_beats_requires_two_clips(tmp_path):
    from cut_fx.beats.placer import transitions_on_beats

    with pytest.raises(ValueError, match="2"):
        transitions_on_beats(
            clips=["only_one.mp4"],
            audio="dummy.wav",
            transitions=["180_wipe"],
            output=tmp_path / "out.mp4",
            beats=[0.5, 1.0],
        )


def test_transitions_on_beats_precomputed_beats(tiny_clip_red, tiny_clip_blue, tmp_path):
    """Should work when beats are supplied, bypassing librosa."""
    from cut_fx.engines.ffmpeg import FFmpegEngine
    if not FFmpegEngine.available():
        pytest.skip("ffmpeg not on PATH")

    from cut_fx.beats.placer import transitions_on_beats

    out = tmp_path / "precomputed_beats.mp4"
    result = transitions_on_beats(
        clips=[tiny_clip_red, tiny_clip_blue],
        audio="dummy_not_used.wav",
        transitions=["180_wipe"],
        output=out,
        beats=[0.5, 1.0, 1.5],
    )
    assert result.exists()
    assert result.stat().st_size > 0
