"""The steering queue.

Operators can add directions without restarting a run. The loop drains the
queue at cycle boundaries. Directions still queued at shutdown remain unapplied.

Four kinds:

  steer      soft priority change, consumed once by the next planning turn
  constrain  a hard rule appended to every future prompt until removed
  focus      pin the frontier to a subject; other work is deprioritised
  ask        a question answered from the blackboard, out of band, without
             perturbing the loop
"""

from __future__ import annotations

import itertools
import threading
import time
from dataclasses import dataclass, field

KINDS = ("steer", "constrain", "focus", "ask")

_ids = itertools.count(1)


@dataclass
class Directive:
    kind: str
    text: str
    id: int = field(default_factory=lambda: next(_ids))
    at: float = field(default_factory=time.time)
    consumed: bool = False

    def render(self) -> str:
        return f"[{self.kind}] {self.text}"


class SteeringQueue:
    """Thread-safe. Producer is the UI thread, consumer is the loop thread."""

    def __init__(self, listener=None) -> None:
        # listener(event_kind, payload) is how directives reach the run log,
        # so a resumed run can rebuild the queue.
        self._listener = listener
        self._lock = threading.RLock()
        self._pending: list[Directive] = []
        self._constraints: list[Directive] = []
        self._focus: Directive | None = None
        self._asks: list[Directive] = []
        self._history: list[Directive] = []

    # ---------------------------------------------------------------- write

    def push(self, kind: str, text: str) -> Directive:
        kind = kind.lower().strip()
        if kind not in KINDS:
            raise ValueError(f"kind must be one of {KINDS}, got {kind!r}")
        d = Directive(kind=kind, text=text.strip())
        with self._lock:
            self._history.append(d)
            if kind == "constrain":
                self._constraints.append(d)
            elif kind == "focus":
                self._focus = d
            elif kind == "ask":
                self._asks.append(d)
            else:
                self._pending.append(d)
        self._notify("directive", {"id": d.id, "directive_kind": d.kind, "text": d.text,
                                   "directive_at": d.at})
        return d

    def _notify(self, kind: str, payload: dict) -> None:
        if self._listener:
            try:
                self._listener(kind, payload)
            except Exception:
                pass

    def restore(self, directives: list[Directive], *, pending: set[int],
                focus: int | None, constraints: list[int]) -> None:
        """Rebuild the queue from a replayed log. Does not notify the listener."""
        global _ids
        with self._lock:
            for d in directives:
                self._history.append(d)
                if d.id in constraints:
                    self._constraints.append(d)
                elif d.id == focus:
                    self._focus = d
                elif d.id in pending:
                    self._pending.append(d)
            top = max((d.id for d in directives), default=0)
            _ids = itertools.count(max(next(_ids), top + 1))

    def drop_constraint(self, cid: int) -> bool:
        with self._lock:
            before = len(self._constraints)
            self._constraints = [c for c in self._constraints if c.id != cid]
            dropped = len(self._constraints) != before
        if dropped:
            self._notify("constraint_drop", {"id": cid})
        return dropped

    def clear_focus(self) -> None:
        with self._lock:
            self._focus = None
        self._notify("focus_clear", {})

    # ---------------------------------------------------------------- read

    def drain_pending(self) -> list[Directive]:
        """Take one-shot directives. Called once per planning turn."""
        with self._lock:
            out, self._pending = self._pending, []
        for d in out:
            d.consumed = True
        if out:
            self._notify("directive_applied", {"ids": [d.id for d in out]})
        return out

    def drain_asks(self) -> list[Directive]:
        with self._lock:
            out, self._asks = self._asks, []
        if out:
            self._notify("directive_applied", {"ids": [d.id for d in out]})
        return out

    def constraints(self) -> list[Directive]:
        with self._lock:
            return list(self._constraints)

    def focus(self) -> Directive | None:
        with self._lock:
            return self._focus

    def has_pending(self) -> bool:
        with self._lock:
            return bool(self._pending or self._asks)

    # ---------------------------------------------------- prompt rendering

    def prompt_block(self, pending: list[Directive] | None = None) -> str:
        """The text injected into the orchestrator's context."""
        lines: list[str] = []
        focus = self.focus()
        if focus:
            lines.append(f"ACTIVE FOCUS (overrides breadth): {focus.text}")
        cons = self.constraints()
        if cons:
            lines.append("STANDING CONSTRAINTS (always obey):")
            lines += [f"  - [c{c.id}] {c.text}" for c in cons]
        if pending:
            lines.append("NEW OPERATOR DIRECTIVES (this turn, highest priority):")
            lines += [f"  - {d.text}" for d in pending]
        return "\n".join(lines)

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "focus": self._focus.text if self._focus else None,
                "constraints": [
                    {"id": c.id, "text": c.text} for c in self._constraints
                ],
                "pending": len(self._pending),
                "asks": len(self._asks),
                "history": len(self._history),
            }
