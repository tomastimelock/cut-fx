# Filepath: src/cut_fx/resolver.py
# Condensed Description: Resolve transition names to engines and dispatch rendering with fallback.
# Architecture Layer: Resolver
# Environment: Local
# Script Hierarchy: High
# Dependencies: Internal: cut_fx.catalog, cut_fx.composite, cut_fx.config, cut_fx.exceptions, cut_fx.engines.base / External: stdlib (logging, warnings)
# Exposes: resolve_and_render, list_available_engines
# Configuration: N/A

from __future__ import annotations

import logging
import warnings
from pathlib import Path

from cut_fx.engines.base import RenderResult

_log = logging.getLogger(__name__)

# Ordered fallback chains per engine name.
_ENGINE_FALLBACK: dict[str, list[str]] = {
    "shader": ["overlay", "procedural", "ffmpeg"],
    "overlay": ["procedural", "ffmpeg"],
    "procedural": ["ffmpeg"],
    "ffmpeg": ["procedural"],
    "composite": [],  # composite handles its own internal fallback
}


def _get_engine(name: str):
    """Return an Engine instance by name using lazy imports."""
    match name:
        case "ffmpeg":
            from cut_fx.engines.ffmpeg import FFmpegEngine

            return FFmpegEngine()
        case "procedural":
            from cut_fx.engines.procedural import ProceduralEngine

            return ProceduralEngine()
        case "overlay":
            from cut_fx.engines.overlay import OverlayEngine

            return OverlayEngine()
        case "shader":
            from cut_fx.engines.shader import ShaderEngine

            return ShaderEngine()
        case _:
            from cut_fx.engines.ffmpeg import FFmpegEngine

            return FFmpegEngine()


def _try_engine(
    engine_name: str,
    clip_a: Path,
    clip_b: Path,
    config: object,
    output: Path,
) -> RenderResult | None:
    """Attempt to render with engine_name; return None if unavailable."""
    engine = _get_engine(engine_name)
    if not engine.available():
        return None
    return engine.render_transition(clip_a, clip_b, config, output)


def resolve_and_render(
    transition: str,
    clip_a: Path | str,
    clip_b: Path | str,
    config: object | None,
    output: Path | str,
) -> RenderResult:
    """Resolve transition name, select engine, render; apply fallback chain on unavailability."""
    from cut_fx.catalog.loader import get_transition_info
    from cut_fx.catalog.mapping import get_render_plan
    from cut_fx.config import TransitionConfig
    from cut_fx.exceptions import EngineUnavailable, TransitionNotFound

    clip_a = Path(clip_a)
    clip_b = Path(clip_b)
    output = Path(output)

    if config is None:
        config = TransitionConfig(transition=transition)

    # Resolve display name or slug to a catalog entry.
    try:
        entry = get_transition_info(transition)
    except TransitionNotFound:
        raise

    slug: str = entry["slug"]

    # Keep transition slug in sync.
    if isinstance(config, TransitionConfig):
        config = config.model_copy(update={"transition": slug})

    plan = get_render_plan(slug)
    plan_engine: str = plan.get("engine", "ffmpeg")

    # Composite plans are always dispatched to the Composer regardless of prefer_engine.
    if plan_engine == "composite":
        from cut_fx.composite import Composer

        components: list[dict] = plan.get("components", [])
        _log.debug(f"Dispatching {slug!r} to Composer with {len(components)} component(s)")
        return Composer().render(components, clip_a, clip_b, config, output)

    # Determine the desired engine.
    prefer = getattr(config, "prefer_engine", "auto")
    target_engine = plan_engine if prefer == "auto" else prefer
    gpu_policy = getattr(config, "gpu", "auto")

    _log.debug(f"Rendering {slug!r}: target_engine={target_engine!r} gpu={gpu_policy!r}")

    # Try target engine first.
    try:
        result = _try_engine(target_engine, clip_a, clip_b, config, output)
        if result is not None:
            return result
    except EngineUnavailable:
        if gpu_policy == "force":
            raise
        _log.warning(f"Engine {target_engine!r} raised EngineUnavailable; checking fallbacks")

    if gpu_policy == "force":
        raise EngineUnavailable(
            target_engine,
            "gpu='force' set but engine is unavailable",
            install_hint=f"ensure the {target_engine} engine is installed and a GPU is present",
        )

    # Walk fallback chain.
    fallback_chain = _ENGINE_FALLBACK.get(target_engine, ["ffmpeg"])
    for fb_engine in fallback_chain:
        if fb_engine == target_engine:
            continue
        _log.warning(f"Falling back from {target_engine!r} to {fb_engine!r} for {slug!r}")
        warnings.warn(
            f"Engine {target_engine!r} unavailable for {slug!r}; using {fb_engine!r} fallback",
            stacklevel=2,
        )
        try:
            result = _try_engine(fb_engine, clip_a, clip_b, config, output)
            if result is not None:
                result.fallback_used = True
                return result
        except EngineUnavailable:
            _log.warning(f"Fallback engine {fb_engine!r} also unavailable")

    raise EngineUnavailable(
        target_engine,
        "all fallback engines unavailable",
        install_hint="install cut-fx[ffmpeg] and ensure ffmpeg is on your PATH",
    )


def list_available_engines() -> list[str]:
    """Return names of currently available engines."""
    candidates = ["ffmpeg", "procedural", "overlay", "shader"]
    available: list[str] = []
    for name in candidates:
        try:
            engine = _get_engine(name)
            if engine.available():
                available.append(name)
        except Exception:
            pass
    return available
