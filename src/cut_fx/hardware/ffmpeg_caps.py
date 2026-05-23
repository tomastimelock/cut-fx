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

    matched: list[str] = []
    for line in proc.stdout.splitlines():
        lower = line.lower()
        for key in _HW_KEYS:
            if key in lower and not result[key]:
                result[key] = True
                token = line.strip().split()[1] if len(line.strip().split()) > 1 else key
                matched.append(token)

    result["available_encoders"] = matched
    return result


def select_encoder(caps: dict, target_codec: str = "h264") -> str:
    """Return best available encoder string for target_codec ('h264' or 'hevc')."""
    codec_map = _ENCODER_MAP.get(target_codec, _ENCODER_MAP["h264"])
    for key in _HW_KEYS:
        if caps.get(key):
            return codec_map[key]
    return codec_map["fallback"]
