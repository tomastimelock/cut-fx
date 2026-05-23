# Filepath: src/cut_fx/api.py
# Condensed Description: Expose top-level public functions for applying and listing transitions.
# Architecture Layer: API
# Environment: Local
# Script Hierarchy: High
# Dependencies: Internal: cut_fx.resolver, cut_fx.config, cut_fx.catalog.loader, cut_fx.catalog.mapping / External: stdlib
# Exposes: apply_transition, apply_sequence, list_transitions, list_categories, get_transition_info
# Configuration: N/A

from __future__ import annotations

import logging
import subprocess
import tempfile
from pathlib import Path

from cut_fx.config import DEFAULT_OVERLAP, TransitionConfig

_log = logging.getLogger(__name__)


def apply_transition(
    clip_a: str | Path,
    clip_b: str | Path,
    transition: str,
    output: str | Path,
    overlap_seconds: float = DEFAULT_OVERLAP,
    config: TransitionConfig | None = None,
) -> Path:
    """Apply a named transition between two clips and write to output.

    Args:
        clip_a: Path to the first (outgoing) clip.
        clip_b: Path to the second (incoming) clip.
        transition: Transition slug or display name.
        output: Destination path for the rendered file.
        overlap_seconds: Duration of the transition overlap in seconds.
        config: Optional pre-built TransitionConfig; built from other args when None.

    Returns:
        Resolved Path to the written output file.
    """
    from cut_fx.resolver import resolve_and_render  # noqa: PLC0415

    if config is None:
        config = TransitionConfig(transition=transition, overlap_seconds=overlap_seconds)

    result = resolve_and_render(
        transition=transition,
        clip_a=Path(clip_a),
        clip_b=Path(clip_b),
        config=config,
        output=Path(output),
    )
    _log.debug(f"apply_transition: wrote {result.output_path} via {result.engine_used}")
    return result.output_path


def apply_sequence(
    clips: list[str | Path],
    transitions: list[str | TransitionConfig],
    output: str | Path,
    default_overlap: float = DEFAULT_OVERLAP,
) -> Path:
    """Apply transitions across N clips (N-1 transitions) and concatenate to output.

    Args:
        clips: Ordered list of clip paths; must have at least 2 entries.
        transitions: List of transition slugs/names or TransitionConfig objects.
            Length must equal ``len(clips) - 1``.
        output: Destination path for the concatenated result.
        default_overlap: Overlap seconds used when a transition entry is a plain string.

    Returns:
        Resolved Path to the written output file.

    Raises:
        ValueError: When the lengths of clips and transitions are inconsistent.
    """
    if len(clips) < 2:
        raise ValueError("apply_sequence requires at least 2 clips")
    if len(transitions) != len(clips) - 1:
        raise ValueError(f"Expected {len(clips) - 1} transitions for {len(clips)} clips, got {len(transitions)}")

    output = Path(output)
    segment_paths: list[Path] = []

    with tempfile.TemporaryDirectory(prefix="cut_fx_seq_") as tmpdir:
        tmp = Path(tmpdir)

        for i, (clip_a, clip_b, trans) in enumerate(zip(clips, clips[1:], transitions)):
            seg_out = tmp / f"seg_{i:04d}.mp4"

            if isinstance(trans, TransitionConfig):
                cfg = trans
                trans_name = cfg.transition
            else:
                trans_name = trans
                cfg = TransitionConfig(
                    transition=trans_name,
                    overlap_seconds=default_overlap,
                )

            apply_transition(
                clip_a=clip_a,
                clip_b=clip_b,
                transition=trans_name,
                output=seg_out,
                config=cfg,
            )
            segment_paths.append(seg_out)
            _log.debug(f"Rendered segment {i}: {seg_out}")

        concat_list = tmp / "concat.txt"
        concat_list.write_text(
            "\n".join(f"file '{p}'" for p in segment_paths),
            encoding="utf-8",
        )

        cmd = [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(output),
        ]
        _log.debug(f"Running ffmpeg concat: {' '.join(cmd)}")
        subprocess.run(cmd, check=True, capture_output=True)

    return output


def list_transitions(category: str | None = None) -> list[str]:
    """Return display names of all transitions; optionally filter by category.

    Args:
        category: Category slug to filter by, or None for all 559 transitions.

    Returns:
        List of transition display names.
    """
    from cut_fx.catalog.loader import list_transitions as _list  # noqa: PLC0415

    return _list(category)


def list_categories() -> list[str]:
    """Return the 11 category names in catalog order.

    Returns:
        List of category slug strings.
    """
    from cut_fx.catalog.loader import list_categories as _list  # noqa: PLC0415

    return _list()


def get_transition_info(transition: str) -> dict:
    """Return info dict for a transition, merging catalog and engine-mapping data.

    Args:
        transition: Transition slug or display name (case-insensitive).

    Returns:
        Dict with catalog fields plus engine, base, params, and duration_default
        where available.

    Raises:
        TransitionNotFound: When the transition cannot be resolved.
    """
    from cut_fx.catalog.loader import get_transition_info as _get  # noqa: PLC0415
    from cut_fx.catalog.mapping import get_render_plan  # noqa: PLC0415

    info = _get(transition)

    try:
        plan = get_render_plan(info["slug"])
        # Merge plan keys that are not already in info (avoid overwriting name/slug/categories)
        info = {**info, **{k: v for k, v in plan.items() if k not in info}}
    except Exception:
        pass

    return info
