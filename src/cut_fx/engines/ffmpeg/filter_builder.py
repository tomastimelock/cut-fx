# Filepath: src/cut_fx/engines/ffmpeg/filter_builder.py
# Condensed Description: Build ffmpeg filter_complex strings and full command lists for xfade transitions.
# Architecture Layer: Engine
# Environment: Local
# Script Hierarchy: Mid
# Dependencies: Internal: cut_fx.engines.ffmpeg.motion, rotation, optical_blur, grid_card / External: None
# Exposes: build_xfade_name, build_filter_complex, build_command
# Configuration: N/A

from __future__ import annotations

import logging
from pathlib import Path

_log = logging.getLogger(__name__)


def build_xfade_name(base: str, params: dict) -> str:
    """Map (base, params) to an ffmpeg xfade transition name."""
    match base:
        case "slide":
            from cut_fx.engines.ffmpeg.motion import slide

            return slide(params)
        case "push":
            from cut_fx.engines.ffmpeg.motion import push

            return push(params)
        case "pull":
            from cut_fx.engines.ffmpeg.motion import pull

            return pull(params)
        case "wipe":
            from cut_fx.engines.ffmpeg.motion import wipe

            return wipe(params)
        case "flip":
            from cut_fx.engines.ffmpeg.rotation import flip

            return flip(params)
        case "spin":
            from cut_fx.engines.ffmpeg.rotation import spin

            return spin(params)
        case "tumble":
            from cut_fx.engines.ffmpeg.rotation import tumble

            return tumble(params)
        case "zoom_blur":
            from cut_fx.engines.ffmpeg.optical_blur import zoom_blur

            return zoom_blur(params)
        case "directional_blur":
            from cut_fx.engines.ffmpeg.optical_blur import directional_blur

            return directional_blur(params)
        case "focus_blur":
            from cut_fx.engines.ffmpeg.optical_blur import focus_blur

            return focus_blur(params)
        case "grid_split":
            from cut_fx.engines.ffmpeg.grid_card import grid_split

            return grid_split(params)
        case "card_flip":
            from cut_fx.engines.ffmpeg.grid_card import card_flip

            return card_flip(params)
        case "cube_rotate":
            from cut_fx.engines.ffmpeg.grid_card import cube_rotate

            return cube_rotate(params)
        case "radial":
            return "radial"
        case "diagtl":
            return "diagtl"
        case "diagtr":
            return "diagtr"
        case "zoomin":
            return "zoomin"
        case "dissolve":
            return "dissolve"
        case "fade":
            return "fade"
        case _:
            _log.debug("Unknown base %r; falling back to 'fade'", base)
            return "fade"


def build_filter_complex(
    xfade_name: str,
    overlap: float,
    offset: float,
    has_audio: bool,
    audio_handling: str,
) -> str:
    """Build the complete filter_complex string for an xfade transition."""
    video = f"[0:v][1:v]xfade=transition={xfade_name}:duration={overlap:.6f}:offset={offset:.6f}[v]"

    if not has_audio:
        return video

    if audio_handling == "fade":
        audio = f"[0:a][1:a]acrossfade=d={overlap:.6f}[a]"
        return f"{video};{audio}"

    if audio_handling == "cut":
        audio = (
            f"[0:a]atrim=0:{offset:.6f},asetpts=PTS-STARTPTS[a0];"
            f"[1:a]atrim=0:{overlap:.6f},asetpts=PTS-STARTPTS[a1];"
            f"[a0][a1]concat=n=2:v=0:a=1[a]"
        )
        return f"{video};{audio}"

    return video


def build_command(
    clip_a: Path,
    clip_b: Path,
    output: Path,
    xfade_name: str,
    overlap: float,
    offset: float,
    total_duration: float,
    encoder: str,
    has_audio: bool,
    audio_handling: str,
    audio_codec: str,
) -> list[str]:
    """Assemble the full ffmpeg command list."""
    filter_complex = build_filter_complex(xfade_name, overlap, offset, has_audio, audio_handling)

    use_audio_map = has_audio and audio_handling in ("fade", "cut")
    use_preserve_map = has_audio and audio_handling == "preserve"

    cmd: list[str] = [
        "ffmpeg",
        "-y",
        "-i",
        str(clip_a),
        "-i",
        str(clip_b),
        "-filter_complex",
        filter_complex,
        "-map",
        "[v]",
    ]

    if use_audio_map:
        cmd += ["-map", "[a]"]
    elif use_preserve_map:
        cmd += ["-map", "0:a"]

    cmd += ["-c:v", encoder]

    if has_audio:
        cmd += ["-c:a", audio_codec]

    cmd += ["-t", f"{total_duration:.6f}", str(output)]
    return cmd
