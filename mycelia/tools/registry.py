"""Tool registry with role scoping and hard parameter validation.

Two findings from the published post-mortems drive this file:

  * Tool-selection accuracy falls as the registry grows. So a worker is never
    shown the whole registry — only the tools for its role.
  * Parameter hallucination (invented arguments, wrong types, misspelled keys)
    is a top failure mode. So every call is validated against a JSON schema
    before dispatch, and a validation failure is returned to the model as
    data it can correct, not raised as an exception that kills the job.
"""

from __future__ import annotations

import hashlib
import json
import math
import time
import traceback
from dataclasses import dataclass, field
from typing import Callable

ROLES = ("literature", "target", "structure", "chem", "clinical", "compute", "redteam")


class ToolUnavailable(RuntimeError):
    """Raised by tools that need a GPU, a license, or an unshipped dependency."""


@dataclass
class ToolResult:
    ok: bool
    summary: str = ""
    data: dict = field(default_factory=dict)
    source: str = ""
    error: str = ""
    elapsed: float = 0.0
    tool: str = ""
    params: dict = field(default_factory=dict)
    #: The call succeeded but matched nothing. This is NOT an error — "no
    #: trials exist for this condition" is a real answer — but it is also not
    #: evidence for a positive claim. The critic's deterministic gates use
    #: this to stop an empty search being laundered into a finding, which is
    #: a failure no amount of model quality fixes.
    empty: bool = False

    def fingerprint(self) -> str:
        """Identify the returned content independently of query wording and runtime."""
        if not self.ok or self.empty or not (self.summary.strip() or self.data):
            return ""
        payload = (self.tool, self.source, self.summary.strip(), self.data)
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
        return hashlib.sha256(raw.encode()).hexdigest()

    def for_model(self) -> str:
        """What the worker sees. Deliberately terse."""
        if not self.ok:
            return f"ERROR from {self.tool}: {self.error}"
        out = self.summary or "(no summary)"
        if self.empty:
            out += "\nNOTE: this search matched nothing. Do not report it as a finding."
        if self.source:
            out += f"\nsource: {self.source}"
        return out


@dataclass
class Tool:
    name: str
    category: str
    roles: tuple[str, ...]
    description: str
    parameters: dict
    fn: Callable[..., ToolResult]
    available: bool = True
    requires: str = ""          # human-readable install/licence note

    def spec(self) -> dict:
        desc = self.description
        if not self.available:
            desc += f"  [UNAVAILABLE in this deployment: {self.requires}]"
        return {
            "name": self.name,
            "description": desc,
            "parameters": self.parameters,
        }


# --------------------------------------------------------------------------
# validation
# --------------------------------------------------------------------------

_TYPES = {
    "string": str,
    "integer": int,
    "number": (int, float),
    "boolean": bool,
    "array": list,
    "object": dict,
}


def validate(schema: dict, args: dict) -> tuple[dict, list[str]]:
    """Coerce and check. Returns (clean_args, problems).

    Lenient where it is safe (int-like strings, scalar promoted to array) and
    strict where it is not (unknown keys dropped and reported, missing required
    keys reported).
    """
    props: dict = (schema or {}).get("properties") or {}
    required: list = (schema or {}).get("required") or []
    clean: dict = {}
    problems: list[str] = []

    if not isinstance(args, dict):
        return {}, [f"arguments must be an object, got {type(args).__name__}"]

    for key, val in args.items():
        if key not in props:
            problems.append(f"unknown parameter {key!r} (ignored)")
            continue
        meta = props[key] or {}
        typ = meta.get("type", "string")
        want = _TYPES.get(typ, str)

        if typ == "array" and not isinstance(val, list):
            val = [val]
        elif typ == "integer" and isinstance(val, str):
            try:
                val = int(val.strip())
            except Exception:
                problems.append(f"{key!r} must be an integer, got {val!r}")
                continue
        elif typ == "number" and isinstance(val, str):
            try:
                val = float(val.strip())
            except Exception:
                problems.append(f"{key!r} must be a number, got {val!r}")
                continue
        elif typ == "boolean" and isinstance(val, str):
            val = val.strip().lower() in ("true", "1", "yes")
        elif typ == "string" and not isinstance(val, str):
            val = str(val)

        if not isinstance(val, want):
            problems.append(f"{key!r} must be {typ}, got {type(val).__name__}")
            continue

        enum = meta.get("enum")
        if enum and val not in enum:
            problems.append(f"{key!r} must be one of {enum}, got {val!r}")
            continue

        if typ == "integer" or typ == "number":
            if isinstance(val, bool) or (isinstance(val, float) and not math.isfinite(val)):
                problems.append(f"{key!r} must be a finite {typ}")
                continue
            lo, hi = meta.get("minimum"), meta.get("maximum")
            if lo is not None and val < lo:
                val = lo
            if hi is not None and val > hi:
                val = hi

        clean[key] = val

    for key in required:
        if key not in clean:
            problems.append(f"missing required parameter {key!r}")

    for key, meta in props.items():
        if key not in clean and "default" in (meta or {}):
            clean[key] = meta["default"]

    return clean, problems


# --------------------------------------------------------------------------
# registry
# --------------------------------------------------------------------------


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def add(
        self,
        name: str,
        category: str,
        roles: tuple[str, ...],
        description: str,
        parameters: dict,
        *,
        available: bool = True,
        requires: str = "",
    ):
        """Decorator form."""

        def deco(fn: Callable[..., ToolResult]) -> Callable[..., ToolResult]:
            self.register(
                Tool(
                    name=name,
                    category=category,
                    roles=roles,
                    description=description,
                    parameters=parameters,
                    fn=fn,
                    available=available,
                    requires=requires,
                )
            )
            return fn

        return deco

    # ------------------------------------------------------------------

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def all(self) -> list[Tool]:
        return list(self._tools.values())

    def for_role(self, role: str, include_unavailable: bool = False) -> list[Tool]:
        out = [
            t
            for t in self._tools.values()
            if role in t.roles or "*" in t.roles
        ]
        if not include_unavailable:
            out = [t for t in out if t.available]
        return sorted(out, key=lambda t: (t.category, t.name))

    def specs_for_role(self, role: str) -> list[dict]:
        return [t.spec() for t in self.for_role(role)]

    def names_for_role(self, role: str) -> list[str]:
        return [t.name for t in self.for_role(role)]

    # ------------------------------------------------------------------

    def call(self, name: str, args: dict) -> ToolResult:
        """Dispatch. Never raises: every failure comes back as a ToolResult."""
        t0 = time.time()
        observer = getattr(self, "observer", None)
        if observer is not None:
            try:
                observer(name)       # the run's budget counts every source call
            except Exception:  # noqa: BLE001
                pass
        tool = self._tools.get(name)
        if tool is None:
            near = [n for n in self._tools if name.lower() in n.lower() or n.lower() in name.lower()]
            hint = f" did you mean: {', '.join(near[:3])}?" if near else ""
            return ToolResult(
                ok=False,
                tool=name,
                params=args,
                error=f"no such tool {name!r}.{hint}",
                elapsed=time.time() - t0,
            )

        if not tool.available:
            return ToolResult(
                ok=False,
                tool=name,
                params=args,
                error=f"tool {name!r} is not available in this deployment. {tool.requires}",
                elapsed=time.time() - t0,
            )

        clean, problems = validate(tool.parameters, args)
        hard = [p for p in problems if "ignored" not in p]
        if hard:
            return ToolResult(
                ok=False,
                tool=name,
                params=args,
                error="invalid arguments: " + "; ".join(hard)
                + f". schema: {tool.parameters.get('properties')}",
                elapsed=time.time() - t0,
            )

        try:
            res = tool.fn(**clean)
        except ToolUnavailable as exc:
            res = ToolResult(ok=False, error=str(exc))
        except Exception as exc:  # noqa: BLE001 - deliberate: tools must not kill the loop
            res = ToolResult(
                ok=False,
                error=f"{type(exc).__name__}: {exc}",
                data={"traceback": traceback.format_exc(limit=3)},
            )

        res.tool = name
        res.params = clean
        res.elapsed = time.time() - t0
        if problems and res.ok:
            res.summary += "\n(note: " + "; ".join(problems) + ")"
        return res

    # ------------------------------------------------------------------

    def inventory(self) -> list[dict]:
        rows = []
        for t in sorted(self._tools.values(), key=lambda x: (x.category, x.name)):
            rows.append(
                {
                    "name": t.name,
                    "category": t.category,
                    "roles": ",".join(t.roles),
                    "available": t.available,
                    "requires": t.requires,
                }
            )
        return rows
