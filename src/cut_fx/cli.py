# Filepath: src/cut_fx/cli.py
# Condensed Description: Argparse CLI with subcommands for applying, listing, and inspecting transitions.
# Architecture Layer: CLI
# Environment: Local
# Script Hierarchy: Top
# Dependencies: Internal: cut_fx.api, cut_fx.schema, cut_fx.hardware, cut_fx.beats, cut_fx.resolver / External: stdlib
# Exposes: main
# Configuration: N/A

from __future__ import annotations

import argparse
import json
import logging
import subprocess
import sys
import tempfile
from pathlib import Path

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Sub-command handlers
# ---------------------------------------------------------------------------


def _cmd_apply(args: argparse.Namespace) -> int:
    from cut_fx.api import apply_transition  # noqa: PLC0415
    from cut_fx.config import TransitionConfig  # noqa: PLC0415

    cfg = TransitionConfig(
        transition=args.transition,
        overlap_seconds=args.overlap,
        prefer_engine=args.engine,
        gpu=args.gpu,
    )
    out = apply_transition(
        clip_a=args.in1,
        clip_b=args.in2,
        transition=args.transition,
        output=args.out,
        config=cfg,
    )
    print(str(out))
    return 0


def _cmd_list(args: argparse.Namespace) -> int:
    from cut_fx.api import list_transitions  # noqa: PLC0415

    names = list_transitions(category=args.category or None)
    for name in names:
        print(name)
    return 0


def _cmd_categories(_args: argparse.Namespace) -> int:
    from cut_fx.api import list_categories  # noqa: PLC0415

    for cat in list_categories():
        print(cat)
    return 0


def _cmd_info(args: argparse.Namespace) -> int:
    from cut_fx.api import get_transition_info  # noqa: PLC0415

    info = get_transition_info(args.transition)
    print(json.dumps(info, indent=2))
    return 0


def _cmd_engines(_args: argparse.Namespace) -> int:
    from cut_fx.resolver import list_available_engines  # noqa: PLC0415

    for engine in list_available_engines():
        print(engine)
    return 0


def _cmd_gpu(_args: argparse.Namespace) -> int:
    from cut_fx.hardware import ffmpeg_caps, gpu_caps  # noqa: PLC0415

    result = {
        "ffmpeg": ffmpeg_caps(),
        "gpu": gpu_caps(),
    }
    print(json.dumps(result, indent=2))
    return 0


def _cmd_schema(args: argparse.Namespace) -> int:
    from cut_fx.schema import transition_spec_schema  # noqa: PLC0415

    schema = transition_spec_schema()
    if args.pretty:
        print(json.dumps(schema, indent=2))
    else:
        print(json.dumps(schema))
    return 0


def _cmd_sequence(args: argparse.Namespace) -> int:
    try:
        import yaml  # noqa: PLC0415
    except ImportError:
        print("pyyaml is required for the sequence command: pip install pyyaml", file=sys.stderr)
        return 1

    from cut_fx.api import apply_sequence  # noqa: PLC0415

    with open(args.config, encoding="utf-8") as fh:
        cfg_data = yaml.safe_load(fh)

    clips = cfg_data.get("clips", [])
    transitions = cfg_data.get("transitions", [])
    default_overlap = float(cfg_data.get("default_overlap", 0.6))

    out = apply_sequence(
        clips=clips,
        transitions=transitions,
        output=args.out,
        default_overlap=default_overlap,
    )
    print(str(out))
    return 0


def _cmd_beats(args: argparse.Namespace) -> int:
    from cut_fx.beats import detect_beats  # noqa: PLC0415

    timestamps = detect_beats(args.audio)
    for t in timestamps:
        print(f"{t:.6f}")
    return 0


def _cmd_beat_cut(args: argparse.Namespace) -> int:
    from cut_fx.beats import transitions_on_beats  # noqa: PLC0415

    transitions = args.transitions or ["180_wipe"]
    out = transitions_on_beats(
        clips=args.clips,
        audio=args.audio,
        transitions=transitions,
        output=args.out,
    )
    print(str(out))
    return 0


def _cmd_preview(args: argparse.Namespace) -> int:
    from cut_fx.api import apply_transition  # noqa: PLC0415

    duration = args.duration if hasattr(args, "duration") and args.duration else 2.0

    with tempfile.TemporaryDirectory(prefix="cut_fx_preview_") as tmpdir:
        tmp = Path(tmpdir)
        clip_a = tmp / "preview_a.mp4"
        clip_b = tmp / "preview_b.mp4"

        def _gen(color: str, dest: Path) -> None:
            cmd = [
                "ffmpeg",
                "-y",
                "-f",
                "lavfi",
                "-i",
                f"color={color}:s=320x180:d={duration}",
                "-c:v",
                "libx264",
                str(dest),
            ]
            subprocess.run(cmd, check=True, capture_output=True)

        _gen("red", clip_a)
        _gen("blue", clip_b)
        _log.debug(f"Generated preview clips: {clip_a}, {clip_b}")

        out = apply_transition(
            clip_a=clip_a,
            clip_b=clip_b,
            transition=args.transition,
            output=args.out,
        )

    print(str(out))
    return 0


# ---------------------------------------------------------------------------
# Parser construction
# ---------------------------------------------------------------------------


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cut-fx",
        description="Apply named video transitions to clips.",
    )
    parser.add_argument(
        "--log-level",
        default="WARNING",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Set logging verbosity.",
    )
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")
    sub.required = True

    # apply
    p_apply = sub.add_parser("apply", help="Apply a transition between two clips.")
    p_apply.add_argument("--in1", required=True, metavar="IN1", help="Path to the first clip.")
    p_apply.add_argument("--in2", required=True, metavar="IN2", help="Path to the second clip.")
    p_apply.add_argument("--transition", required=True, metavar="TRANS", help="Transition slug or display name.")
    p_apply.add_argument("--out", required=True, metavar="OUT", help="Output file path.")
    p_apply.add_argument(
        "--overlap", type=float, default=0.6, metavar="SECS", help="Overlap duration in seconds (default: 0.6)."
    )
    p_apply.add_argument(
        "--engine",
        default="auto",
        choices=["auto", "ffmpeg", "procedural", "overlay", "shader"],
        help="Override engine selection.",
    )
    p_apply.add_argument(
        "--gpu", default="auto", choices=["auto", "force", "off"], help="Hardware-acceleration policy."
    )
    p_apply.set_defaults(func=_cmd_apply)

    # list
    p_list = sub.add_parser("list", help="List available transitions.")
    p_list.add_argument("--category", metavar="CAT", default=None, help="Filter by category slug.")
    p_list.set_defaults(func=_cmd_list)

    # categories
    p_cats = sub.add_parser("categories", help="List all category names.")
    p_cats.set_defaults(func=_cmd_categories)

    # info
    p_info = sub.add_parser("info", help="Show details for a transition.")
    p_info.add_argument("transition", metavar="TRANSITION", help="Transition slug or display name.")
    p_info.set_defaults(func=_cmd_info)

    # engines
    p_eng = sub.add_parser("engines", help="List available render engines.")
    p_eng.set_defaults(func=_cmd_engines)

    # gpu
    p_gpu = sub.add_parser("gpu", help="Show hardware capability status.")
    p_gpu.set_defaults(func=_cmd_gpu)

    # schema
    p_schema = sub.add_parser("schema", help="Print the JSON Schema for transition requests.")
    p_schema.add_argument("--pretty", action="store_true", help="Pretty-print the JSON output.")
    p_schema.set_defaults(func=_cmd_schema)

    # sequence
    p_seq = sub.add_parser("sequence", help="Apply a sequence of transitions from a YAML config.")
    p_seq.add_argument("--config", required=True, metavar="CONFIG_YAML", help="Path to sequence YAML file.")
    p_seq.add_argument("--out", required=True, metavar="OUT", help="Output file path.")
    p_seq.set_defaults(func=_cmd_sequence)

    # beats
    p_beats = sub.add_parser("beats", help="Detect beat timestamps in an audio file.")
    p_beats.add_argument("--audio", required=True, metavar="AUDIO_FILE", help="Path to the audio file.")
    p_beats.set_defaults(func=_cmd_beats)

    # beat-cut
    p_bc = sub.add_parser("beat-cut", help="Apply transitions at beat timestamps across multiple clips.")
    p_bc.add_argument("--clips", required=True, nargs="+", metavar="CLIP", help="Ordered list of clip paths.")
    p_bc.add_argument("--audio", required=True, metavar="AUDIO", help="Audio file for beat detection.")
    p_bc.add_argument("--out", required=True, metavar="OUT", help="Output file path.")
    p_bc.add_argument(
        "--transitions",
        nargs="+",
        metavar="TRANS",
        default=None,
        help="Transition slugs to cycle through (default: 180_wipe).",
    )
    p_bc.set_defaults(func=_cmd_beat_cut)

    # preview
    p_prev = sub.add_parser("preview", help="Generate a preview of a transition using synthetic clips.")
    p_prev.add_argument("--transition", required=True, metavar="TRANS", help="Transition slug or display name.")
    p_prev.add_argument("--out", required=True, metavar="OUT", help="Output file path.")
    p_prev.add_argument(
        "--duration",
        type=float,
        default=2.0,
        metavar="SECS",
        help="Duration of each synthetic clip in seconds (default: 2.0).",
    )
    p_prev.set_defaults(func=_cmd_preview)

    return parser


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    """Parse arguments and dispatch to the selected subcommand.

    Args:
        argv: Argument list; uses sys.argv[1:] when None.

    Returns:
        Integer exit code.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )

    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        _log.debug("Unhandled exception", exc_info=True)
        return 1
