"""Verify detect_beats raises EngineUnavailable when librosa is unavailable."""
import sys
from unittest.mock import patch

import pytest

from cut_fx.exceptions import EngineUnavailable


def test_no_librosa_raises_engine_unavailable():
    """detect_beats must raise EngineUnavailable with a helpful message when librosa missing."""
    # Temporarily shadow librosa with None to simulate missing package
    original = sys.modules.get("librosa", _SENTINEL := object())
    sys.modules["librosa"] = None  # type: ignore[assignment]
    try:
        # Need to reload the detector module so the import guard fires
        import importlib
        import cut_fx.beats.detector as det
        importlib.reload(det)
        with pytest.raises(EngineUnavailable) as exc_info:
            det.detect_beats("dummy.wav")
        msg = str(exc_info.value).lower()
        assert "beats" in msg or "librosa" in msg
    finally:
        if original is _SENTINEL:
            del sys.modules["librosa"]
        else:
            sys.modules["librosa"] = original  # type: ignore[assignment]
        # Reload again to restore proper state
        import importlib
        import cut_fx.beats.detector
        importlib.reload(cut_fx.beats.detector)
