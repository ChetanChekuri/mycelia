"""Resume a stopped run by replaying its events.jsonl.

`mycelia --resume <run-dir>` (or `--resume latest`) rebuilds the board from the
append-only log, then keeps appending to the same log and refreshing the same
report.md / report.html. Design choices:

Replayed (exactly, from events)
  goal; questions with status, origin and close reason; artifacts with
  provenance, verdict, reason and score; claim fingerprints (recomputed from
  the artifacts, so a repeated lookup is still skipped); the distinct-results
  set and repeat counter; the no-new-data stall counter (from the last
  cycle_end); cycle number; job counters; induced skills and the inducer's
  counters; cumulative token usage (from the last budget snapshot, so
  --budget stays honest across resumes); steering (constraints, focus, and
  one-shot directives that were queued but never applied); active time.

Not replayed (and why)
  - In-flight jobs and claimed questions. The log has no job_start, and the
    work was cancelled by the stop. Every question that is not closed comes
    back open, and the planner re-plans. Artifacts that were produced but never
    reviewed stay "pending" and are left out of the claim fingerprints, so the
    same lookup can be repeated and reviewed.
  - A cycle interrupted before cycle_end keeps its number (cycle_start was
    logged); the next cycle is numbered after it.
  - Question priorities and the planner's decay: not logged. Priorities restart
    at 1.0; an active focus is re-applied on the first cycle.
  - Job history (transcripts) used by skill induction: new jobs only.
  - Model calls made after the last logged budget snapshot (the last job_end,
    cycle_end or run_stop) in a killed cycle are not counted.
  - Unanswered /ask directives: dropped.

Safety rules
  - Different or missing log schema: refuse. Logs written before schema 1 have
    no run_start schema field and are not resumable.
  - A demo log resumes only in demo mode (offline registry, mock provider,
    forced from the log). A non-demo log refuses --demo.
  - A truncated last line (forced kill) is ignored with a warning, copied to
    events.jsonl.truncated and cut from the log so appends stay valid JSONL.
    A malformed line elsewhere means corruption: refuse.
  - One writer per log (flock, POSIX): refuse if another process holds it.
  - --cycles is a total, so it must exceed the cycle already reached. Spend
    carries over; --budget is a fresh ceiling for the whole run, not per session.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

from .blackboard import LOG_SCHEMA, Artifact, Blackboard, Provenance, Question, claim_key


class ResumeError(Exception):
    """The run cannot be resumed. The message says why."""


@dataclass
class ReplayState:
    run_dir: Path
    goal: str = ""
    schema: object = None
    demo: bool = False
    sample: bool = False
    provider: str = ""
    cycle: int = 0
    last_cycle_end: int = 0
    stalled: int = 0
    repeats: int = 0
    jobs_done: int = 0
    jobs_failed: int = 0
    jobs_cancelled: int = 0
    budget: dict = field(default_factory=dict)
    questions: dict = field(default_factory=dict)       # id -> Question
    artifacts: dict = field(default_factory=dict)       # id -> Artifact
    skills: list = field(default_factory=list)
    skills_rejected: int = 0
    adjudications: list = field(default_factory=list)
    directives: dict = field(default_factory=dict)      # id -> dict
    applied: set = field(default_factory=set)
    dropped: set = field(default_factory=set)
    focus: int | None = None
    resumes: int = 0
    active_s: float = 0.0
    last_stop: str = ""
    conclusion: dict | None = None
    brief: dict | None = None
    evidence: dict = field(default_factory=dict)
    max_id: int = 0
    max_job_id: int = 0
    warnings: list = field(default_factory=list)
    tail_offset: int | None = None                      # cut here to drop a partial last line
    tail_text: str = ""
    needs_newline: bool = False                         # last line is valid but unterminated

    @property
    def interrupted(self) -> bool:
        return self.cycle > self.last_cycle_end

    @property
    def pending_artifacts(self) -> list[str]:
        return [a.id for a in self.artifacts.values() if a.verdict == "pending"]


def find_latest(run_root: Path) -> Path:
    root = Path(run_root)
    logs = [p for p in root.glob("*/events.jsonl") if p.is_file()] if root.is_dir() else []
    if not logs:
        raise ResumeError(f"no runs with an events.jsonl under {root}")
    return max(logs, key=lambda p: (p.stat().st_mtime, p.parent.name)).parent


def resolve(target: str, run_root: Path) -> Path:
    path = find_latest(run_root) if target == "latest" else Path(target)
    if not (path / "events.jsonl").is_file():
        raise ResumeError(f"{path} has no events.jsonl")
    return path


def _num(text) -> int:
    try:
        return int(str(text).rsplit("-", 1)[1])
    except (IndexError, ValueError):
        return 0


def _read(run_dir: Path, state: ReplayState) -> list[dict]:
    raw = (run_dir / "events.jsonl").read_bytes()
    events: list[dict] = []
    offset = 0
    lines = raw.split(b"\n")
    for i, line in enumerate(lines):
        end = offset + len(line) + 1
        last = i == len(lines) - 1 or (i == len(lines) - 2 and lines[-1] == b"")
        if line.strip():
            try:
                rec = json.loads(line.decode("utf-8"))
                if not isinstance(rec, dict) or "kind" not in rec:
                    raise ValueError("not an event")
                events.append(rec)
            except (ValueError, UnicodeDecodeError):
                if not last:
                    raise ResumeError(f"{run_dir / 'events.jsonl'} is corrupt at line {i + 1}; "
                                      "only a truncated final line can be skipped")
                state.tail_offset = offset
                state.tail_text = line.decode("utf-8", "replace")
                state.warnings.append(
                    f"ignored a truncated final line ({len(line)} bytes) in events.jsonl; "
                    "a copy is kept in events.jsonl.truncated")
        offset = end
    if raw and not raw.endswith(b"\n") and state.tail_offset is None:
        state.needs_newline = True
    return events


def load(run_dir: Path) -> ReplayState:
    """Read-only replay. Raises ResumeError if the log is not resumable."""
    run_dir = Path(run_dir)
    state = ReplayState(run_dir=run_dir)
    events = _read(run_dir, state)
    if not events or events[0]["kind"] != "run_start":
        raise ResumeError(f"{run_dir / 'events.jsonl'} does not begin with a run_start event")
    first = events[0]
    state.schema = first.get("schema")
    if state.schema != LOG_SCHEMA:
        found = "none (written by an older Mycelia)" if state.schema is None else repr(state.schema)
        raise ResumeError(f"log schema {found}; this version resumes schema {LOG_SCHEMA} only")
    state.goal = str(first.get("goal", ""))
    seg_start = None
    last_at = 0.0

    def close_segment(until):
        nonlocal seg_start
        if seg_start is not None and until >= seg_start:
            state.active_s += until - seg_start
        seg_start = None

    for ev in events:
        kind, at = ev["kind"], float(ev.get("at") or 0.0)
        if kind in ("run_start", "resumed"):
            close_segment(last_at)
            seg_start = at
        if kind == "resumed":
            state.resumes += 1
        elif kind == "configuration":
            state.sample = bool(ev.get("sample"))
            state.demo = bool(ev.get("demo"))
            state.provider = str(ev.get("provider", ""))
        elif kind == "question_open":
            q = Question(text=str(ev.get("text", "")), origin=str(ev.get("origin", "seed")),
                         id=str(ev["id"]), opened=at)
            state.questions[q.id] = q
            state.max_id = max(state.max_id, _num(q.id))
        elif kind == "question_close":
            q = state.questions.get(ev.get("id"))
            if q:
                q.status, q.closed_reason = "closed", str(ev.get("reason", ""))
        elif kind == "artifact":
            prov = {k: v for k, v in dict(ev.get("provenance") or {}).items() if k != "grounded"}
            art = Artifact(kind=str(ev.get("artifact_kind", "finding")), title=str(ev.get("title", "")),
                           data=dict(ev.get("data") or {}), provenance=Provenance(**prov),
                           id=str(ev["id"]), score=float(ev.get("score") or 0.0),
                           verdict=str(ev.get("verdict", "pending")),
                           verdict_reason=str(ev.get("verdict_reason", "")),
                           job_id=str(ev.get("job_id", "")))
            state.artifacts[art.id] = art
            state.max_id = max(state.max_id, _num(art.id))
        elif kind == "verdict":
            art = state.artifacts.get(ev.get("id"))
            if art:
                art.verdict = str(ev.get("verdict", "pending"))
                art.verdict_reason = str(ev.get("reason", ""))
                art.score = float(ev.get("score") or 0.0)
        elif kind == "artifact_repeat":
            state.repeats += 1
        elif kind == "skill_admit":
            state.skills.append({k: v for k, v in ev.items() if k not in ("at", "kind")})
        elif kind == "skill_rejected":
            state.skills_rejected += 1
        elif kind == "adjudication":
            adj = {k: v for k, v in ev.items() if k not in ("at", "kind")}
            adj["at"] = ev.get("at")
            state.adjudications.append(adj)
            state.max_id = max(state.max_id, _num(adj.get("id", "")))
        elif kind == "cycle_start":
            state.cycle = max(state.cycle, int(ev.get("cycle", 0)))
        elif kind == "cycle_end":
            state.last_cycle_end = max(state.last_cycle_end, int(ev.get("cycle", 0)))
            state.stalled = int((ev.get("board") or {}).get("stalled_cycles", 0))
            state.budget = ev.get("budget") or state.budget
        elif kind == "job_end":
            status = ev.get("status")
            if status == "cancelled":
                state.jobs_cancelled += 1
            elif status == "failed":
                state.jobs_failed += 1
            else:
                state.jobs_done += 1
            state.max_job_id = max(state.max_job_id, _num(ev.get("id", "")))
            state.budget = ev.get("budget") or state.budget
        elif kind == "evidence_record":
            from .evidence import EvidenceRecord
            rec = EvidenceRecord.from_dict(ev)
            state.evidence[rec.id] = rec
        elif kind == "brief":
            state.brief = {k: v for k, v in ev.items() if k not in ("kind", "t", "at")}
        elif kind == "conclusion":
            state.conclusion = {k: v for k, v in ev.items() if k != "kind"}
        elif kind == "run_stop":
            state.budget = ev.get("budget") or state.budget
            state.last_stop = str(ev.get("reason", ""))
            close_segment(at)
        elif kind == "directive":
            state.directives[ev["id"]] = ev
            if ev.get("directive_kind") == "focus":
                state.focus = ev["id"]
        elif kind == "directive_applied":
            state.applied.update(ev.get("ids") or [])
        elif kind == "constraint_drop":
            state.dropped.add(ev.get("id"))
        elif kind == "focus_clear":
            state.focus = None
        last_at = max(last_at, at)
    close_segment(last_at)
    return state


def check_compatible(state: ReplayState, cfg) -> None:
    if state.sample != cfg.sample:
        raise ResumeError("Study 17 samples must stay in sample mode when resumed")
    if state.demo and not cfg.demo:
        raise ResumeError("this is a demo run; resume it in demo mode (the offline registry)")
    if cfg.demo and not state.demo:
        raise ResumeError("this run used real tools; --demo cannot resume it")
    if cfg.max_cycles and cfg.max_cycles <= state.cycle:
        raise ResumeError(f"--cycles {cfg.max_cycles} is a total and the run is already at "
                          f"cycle {state.cycle}; ask for more")


def restore_board(bb: Blackboard, state: ReplayState) -> None:
    """Fill a freshly opened board from a replay. Writes nothing to the log."""
    from .blackboard import advance_ids
    pending = set(state.pending_artifacts)
    with bb._lock:
        bb.goal = state.goal
        bb.frontier = {q.id: q for q in state.questions.values()}   # unclosed => open
        bb.artifacts = dict(state.artifacts)
        for art in state.artifacts.values():
            if art.id not in pending:
                key = claim_key(art)
                if key is not None:
                    bb._claims[key] = art.id
            bb._note_observation(art)
        bb.repeats = state.repeats
        bb.stalled_cycles = state.stalled
        bb.skills = list(state.skills)
        bb.adjudications = [dict(a) for a in state.adjudications]
        bb.cycle = state.cycle
        bb.jobs_done, bb.jobs_failed = state.jobs_done, state.jobs_failed
        bb.jobs_cancelled = state.jobs_cancelled
        bb.resumes = state.resumes + 1
        bb.conclusion = dict(state.conclusion) if state.conclusion else None
        bb.brief = dict(state.brief) if state.brief else None
        bb.evidence = dict(state.evidence)
        bb.started = __import__("time").time() - state.active_s
    advance_ids(state.max_id)


def restore_steering(queue, state: ReplayState) -> int:
    """Constraints and focus come back; one-shot steers never applied are re-queued."""
    from .steering import Directive
    dirs, pending, constraints = [], set(), []
    for did, ev in state.directives.items():
        kind = ev.get("directive_kind")
        d = Directive(kind=kind, text=str(ev.get("text", "")), id=did,
                      at=float(ev.get("directive_at") or ev.get("at") or 0.0))
        d.consumed = did in state.applied
        dirs.append(d)
        if kind == "constrain" and did not in state.dropped:
            constraints.append(did)
        elif kind == "steer" and did not in state.applied:
            pending.add(did)
    queue.restore(dirs, pending=pending, focus=state.focus, constraints=constraints)
    return len(pending)


def keep_tail(bb: Blackboard, state: ReplayState) -> None:
    """Move a truncated last line to a sidecar and cut it from the log."""
    if state.needs_newline:
        bb._log.write("\n")
        bb._log.flush()
    if state.tail_offset is None:
        return
    side = state.run_dir / "events.jsonl.truncated"
    with side.open("a", encoding="utf-8") as fh:
        fh.write(state.tail_text + "\n")
    bb.truncate_log(state.tail_offset)
