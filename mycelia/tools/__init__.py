"""Tool layer. `build_registry()` is the only thing the loop needs."""

from __future__ import annotations

from pathlib import Path

from . import bio, chem, compute, http, stubs, translational
from .registry import (
    ROLES,
    Tool,
    ToolRegistry,
    ToolResult,
    ToolUnavailable,
    validate,
)

__all__ = [
    "ROLES",
    "Tool",
    "ToolRegistry",
    "ToolResult",
    "ToolUnavailable",
    "build_registry",
    "validate",
]


def build_registry(
    *,
    allow_code_exec: bool = False,
    http_cache: bool = True,
    workdir: Path | None = None,
) -> ToolRegistry:
    http.configure(cache=http_cache)
    reg = ToolRegistry()
    bio.register(reg)
    chem.register(reg)
    translational.register(reg)
    stubs.register(reg)
    compute.register(reg, enabled=allow_code_exec, workdir=workdir)
    return reg
