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


_BOOL_TRUE = ("true", "1", "yes")
_BOOL_FALSE = ("false", "0", "no")


def _type_label(val: object) -> str:
    return type(val).__name__


def _show(val: object, limit: int = 60) -> str:
    """Short, safe rendering of a bad value for an error message."""
    try:
        text = repr(val)
    except Exception:  # noqa: BLE001
        text = f"<{_type_label(val)}>"
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _meta_types(typ) -> list[str]:
    if isinstance(typ, list):
        return [t for t in typ if isinstance(t, str)] or ["string"]
    return [typ if isinstance(typ, str) else "string"]


def _type_desc(typ) -> str:
    if isinstance(typ, list):
        return " or ".join(str(t) for t in typ)
    return str(typ)


def _matches_type(val, typ: str) -> bool:
    if typ == "string":
        return isinstance(val, str)
    if typ == "integer":
        return isinstance(val, int) and not isinstance(val, bool)
    if typ == "number":
        return (isinstance(val, (int, float)) and not isinstance(val, bool)
                and math.isfinite(val))
    if typ == "boolean":
        return isinstance(val, bool)
    if typ == "array":
        return isinstance(val, list)
    if typ == "object":
        return isinstance(val, dict)
    if typ == "null":
        return val is None
    return False


def _coerce_scalar(typ: str, val):
    """Try one type. Returns (ok, coerced, error)."""
    if typ == "string":
        if isinstance(val, str):
            return True, val, ""
        # Models often send a PMID or a compound id as a bare number.
        if isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val):
            return True, str(int(val) if val == int(val) else val), ""
        return False, None, f"must be string, got {_type_label(val)}"
    if typ == "integer":
        if isinstance(val, bool):
            return False, None, "must be an integer, got bool"
        if isinstance(val, int):
            return True, val, ""
        if isinstance(val, float) and val.is_integer():     # 10.0 is an integer in JSON Schema
            return True, int(val), ""
        if isinstance(val, str):
            text = val.strip()
            if not text:
                return False, None, f"must be an integer, got {_show(val)}"
            try:
                return True, int(text), ""
            except (TypeError, ValueError, OverflowError):
                return False, None, f"must be an integer, got {_show(val)}"
        return False, None, f"must be an integer, got {_type_label(val)}"
    if typ == "number":
        if isinstance(val, bool):
            return False, None, "must be a finite number"
        if isinstance(val, (int, float)):
            if not math.isfinite(val):
                return False, None, "must be a finite number"
            return True, val, ""
        if isinstance(val, str):
            try:
                num = float(val.strip())
            except (TypeError, ValueError, OverflowError):
                return False, None, f"must be a number, got {_show(val)}"
            if not math.isfinite(num):
                return False, None, "must be a finite number"
            return True, num, ""
        return False, None, f"must be a number, got {_type_label(val)}"
    if typ == "boolean":
        if isinstance(val, bool):
            return True, val, ""
        if isinstance(val, str):
            low = val.strip().lower()
            if low in _BOOL_TRUE:
                return True, True, ""
            if low in _BOOL_FALSE:
                return True, False, ""
            return False, None, f"must be a boolean, got {_show(val)}"
        return False, None, f"must be a boolean, got {_type_label(val)}"
    if typ == "array":
        if isinstance(val, list):
            return True, val, ""
        if val is not None and not isinstance(val, dict):
            return True, [val], ""
        return False, None, f"must be an array, got {_type_label(val)}"
    if typ == "object":
        if isinstance(val, dict):
            return True, val, ""
        return False, None, f"must be an object, got {_type_label(val)}"
    if typ == "null":
        if val is None:
            return True, None, ""
        return False, None, f"must be null, got {_type_label(val)}"
    return False, None, f"has unsupported schema type {typ!r}"


def _check_value(key: str, val, meta: dict, problems: list[str], notes: list[str] | None = None):
    """Validate/coerce one value. Returns (ok, value).

    An out-of-range number is clamped. That is reported in `notes` when given
    (the call can go ahead with the clamped value), else in `problems`."""
    notes = problems if notes is None else notes
    if not isinstance(meta, dict):
        meta = {}
    raw_type = meta.get("type", "string")
    types = _meta_types(raw_type)
    ok, clean, err = False, None, ""
    # An exact type match wins over a coercion: 3 stays 3 for ["string", "integer"].
    for typ in sorted(types, key=lambda t: not _matches_type(val, t)):
        ok, clean, err = _coerce_scalar(typ, val)
        if ok:
            break
    if not ok:
        problems.append(f"{key!r} {err or ('must be ' + _type_desc(raw_type))}")
        return False, None

    # Reject booleans masquerading as numbers (also covered above).
    numeric = any(t in ("integer", "number") for t in types)
    if numeric:
        if isinstance(clean, bool) or (isinstance(clean, float) and not math.isfinite(clean)):
            problems.append(f"{key!r} must be a finite {_type_desc(raw_type)}")
            return False, None
        lo, hi = meta.get("minimum"), meta.get("maximum")
        try:
            if lo is not None and clean < lo:
                notes.append(f"{key!r} must be >= {lo}, got {_show(clean)}; used {lo}")
                clean = lo
            if hi is not None and clean > hi:
                notes.append(f"{key!r} must be <= {hi}, got {_show(clean)}; used {hi}")
                clean = hi
        except TypeError:
            problems.append(f"{key!r} has invalid bounds in its schema")
            return False, None

    enum = meta.get("enum")
    if enum:
        try:
            allowed = clean in enum
        except Exception:  # noqa: BLE001
            allowed = False
        if not allowed:
            problems.append(f"{key!r} must be one of {enum}, got {_show(clean)}")
            return False, None

    if "array" in types and isinstance(clean, list):
        items = meta.get("items")
        if isinstance(items, dict):
            out = []
            for i, item in enumerate(clean):
                good, coerced = _check_value(f"{key}[{i}]", item, items, problems, notes)
                if good:
                    out.append(coerced)
            clean = out
    if "object" in types and isinstance(clean, dict):
        sub_props = meta.get("properties")
        if isinstance(sub_props, dict):
            sub_required = meta.get("required") or []
            out = {}
            for sub_key, sub_val in clean.items():
                if sub_key not in sub_props:
                    problems.append(f"{key}.{sub_key} is an unknown parameter")
                    continue
                good, coerced = _check_value(f"{key}.{sub_key}", sub_val, sub_props[sub_key] or {}, problems, notes)
                if good:
                    out[sub_key] = coerced
            for sub_key in sub_required:
                if sub_key not in out:
                    problems.append(f"missing required parameter {key}.{sub_key}")
            clean = out
    return True, clean


def _validate(schema: dict, args: dict) -> tuple[dict, list[str], list[str]]:
    """Internal validation: (clean_args, hard_problems, unknown_key_warnings)."""
    if not isinstance(schema, dict):
        schema = {}
    props = schema.get("properties") or {}
    if not isinstance(props, dict):
        props = {}
    required = schema.get("required") or []
    if not isinstance(required, list):
        required = []
    clean: dict = {}
    problems: list[str] = []
    warnings: list[str] = []

    if not isinstance(args, dict):
        return {}, [f"arguments must be an object, got {_type_label(args)}"], []

    for key, val in args.items():
        if not isinstance(key, str) or key not in props:
            warnings.append(f"unknown parameter {key!r} (ignored)")
            continue
        meta = props[key] or {}
        if val is None and "null" not in _meta_types(meta.get("type", "string")):
            continue        # null means "not given": models fill unused optional arguments with it
        ok, coerced = _check_value(key, val, meta, problems, warnings)
        if ok:
            clean[key] = coerced

    for key in required:
        if isinstance(key, str) and key not in clean:
            if not any(f"missing required parameter {key!r}" in p for p in problems):
                problems.append(f"missing required parameter {key!r}")

    for key, meta in props.items():
        if not isinstance(key, str) or not isinstance(meta, dict):
            continue
        if key not in clean and args.get(key) is None and "default" in meta:
            default = meta["default"]
            # Validate defaults too, so a bad tool schema cannot smuggle a
            # wrong-typed value past the validator.
            sub_problems: list[str] = []
            ok, coerced = _check_value(key, default, meta, sub_problems)
            if ok and not sub_problems:
                clean[key] = coerced
            else:
                problems.append(f"invalid schema default for {key!r}")

    return clean, problems, warnings


def validate(schema: dict, args: dict) -> tuple[dict, list[str]]:
    """Coerce and check. Returns (clean_args, problems).

    Lenient where it is safe (int-like strings, numbers given for an id string,
    scalar promoted to array, null for an optional argument) and strict where
    it is not (booleans, lists and objects are not stringified, unknown keys
    dropped and reported, missing required keys reported). Out-of-range numbers
    are clamped and reported; ToolRegistry.call goes ahead with a note.
    """
    clean, problems, warnings = _validate(schema, args)
    return clean, problems + warnings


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

    def call(self, name: str, args: dict, *, role: str | None = None) -> ToolResult:
        """Dispatch. Never raises: every failure comes back as a ToolResult."""
        t0 = time.time()
        params = args if isinstance(args, dict) else {}

        def fail(error: str, tool_name: str = "") -> ToolResult:
            return ToolResult(ok=False, tool=tool_name, params=params, error=error,
                              elapsed=time.time() - t0)

        try:
            if not isinstance(name, str):
                return fail("no such tool: the tool name must be a string")
            tool = self._tools.get(name)
            if tool is None:
                near = [n for n in self._tools
                        if name and (name.lower() in n.lower() or n.lower() in name.lower())]
                hint = f" did you mean: {', '.join(near[:3])}?" if near else ""
                return fail(f"no such tool {name!r}.{hint}", name)

            if not tool.available:
                return fail(f"tool {name!r} is not available in this deployment. {tool.requires}", name)

            if role is not None and role not in tool.roles and "*" not in tool.roles:
                return fail(f"tool {name!r} is not available to role {role!r}", name)

            clean, problems, warnings = _validate(tool.parameters, args)
            if problems:
                schema_props = (tool.parameters or {}).get("properties") if isinstance(tool.parameters, dict) else None
                return fail("invalid arguments: " + "; ".join(problems)
                            + f". schema: {schema_props}", name)

            # Count only calls that actually reach the tool.
            observer = getattr(self, "observer", None)
            if observer is not None:
                try:
                    observer(name)       # the run's budget counts every dispatched source call
                except Exception:  # noqa: BLE001
                    pass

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

            if not isinstance(res, ToolResult):
                return fail(f"tool {name!r} returned an invalid result ({_type_label(res)})", name)

            res.tool = name
            res.params = clean
            res.elapsed = time.time() - t0
            if warnings and res.ok:
                res.summary += "\n(note: " + "; ".join(warnings) + ")"
            return res
        except Exception as exc:  # noqa: BLE001 - call() promises never to raise
            return fail(f"tool dispatch failed: {type(exc).__name__}: {exc}",
                        name if isinstance(name, str) else "")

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
