# Filepath: src/cut_fx/hardware/ffmpeg_caps.py
# Condensed Description: Probe local ffmpeg for available hardware encoders.
# Architecture Layer: Hardware
# Environment: Local
# Script Hierarchy: Leaf
# Dependencies: Internal: None / External: stdlib (subprocess)
# Exposes: ffmpeg_caps, select_encoder
# Configuration: N/A

from __future__ import annotations

import logging
import subprocess

_log = logging.getLogger(__name__)

_HW_KEYS = ("nvenc", "videotoolbox", "qsv", "amf")

_ENCODER_MAP: dict[str, dict[str, str]] = {
    "h264": {
        "nvenc": "h264_nvenc",
        "videotoolbox": "h264_videotoolbox",
        "qsv": "h264_qsv",
        "amf": "h264_amf",
        "fallback": "libx264",
    },
    "hevc": {
        "nvenc": "hevc_nvenc",
        "videotoolbox": "hevc_videotoolbox",
        "qsv": "hevc_qsv",
        "amf": "hevc_amf",
        "fallback": "libx265",
    },
}


def ffmpeg_caps() -> dict:
    """Probe for hardware encoders via ffmpeg -encoders."""
    result: dict[str, bool | list[str]] = {k: False for k in _HW_KEYS}
    result["available_encoders"] = []

    try:
        proc = subprocess.run(
            ["ffmpeg", "-hide_banner", "-encoders"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except FileNotFoundError:
        _log.debug("ffmpeg not found on PATH; hardware encoder detection skipped")
        return result
    except subprocess.TimeoutExpired:
        _log.debug("ffmpeg -encoders timed out; hardware encoder detection skipped")
        return result

    detected: dict[str, str] = {}
    for line in proc.stdout.splitlines():
        lower = line.lower()
        for key in _HW_KEYS:
            if key in lower and key not in detected:
                token = line.strip().split()[1] if len(line.strip().split()) > 1 else key
                detected[key] = token

    # Validate each detected encoder with a real test-encode probe.
    # Listing in -encoders does not guarantee the encoder can initialise
    # (e.g. h264_nvenc listed on CPU-only CI runners that have no GPU driver).
    matched: list[str] = []
    for key, token in detected.items():
        if _validate_encoder(token):
            result[key] = True
            matched.append(token)
        else:
            _log.debug("Encoder %s listed but failed test-encode probe; skipping", token)

    result["available_encoders"] = matched
    return result


def _validate_encoder(encoder_name: str) -> bool:
    """Return True only if encoder can actually initialise (real test-encode probe)."""
    try:
        r = subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-f", "lavfi",
                "-i", "color=size=16x16:duration=0.1:rate=1",
                "-c:v", encoder_name, "-f", "null", "-",
            ],
            capture_output=True,
            timeout=5,
            check=False,
        )
        return r.returncode == 0
    except Exception:
        return False


def select_encoder(caps: dict, target_codec: str = "h264") -> str:
    """Return best available encoder string for target_codec ('h264' or 'hevc')."""
    codec_map = _ENCODER_MAP.get(target_codec, _ENCODER_MAP["h264"])
    for key in _HW_KEYS:
        if caps.get(key):
            return codec_map[key]
    return codec_map["fallback"]
