"""Shared state.

Three jobs:

  1. Hold scientific objects (findings, candidates, structures) so that a
     perpetual run never depends on one ever-growing transcript.
  2. Attach provenance to every single one. A claim with no provenance record
     is a hallucination, and the critic rejects it on that basis alone.
  3. Maintain the frontier: the open questions that make the loop perpetual.
     Jobs do not end the run, they mutate the frontier.

Everything is append-only on disk (JSONL) so a run is fully reconstructible.
"""

from __future__ import annotations

import itertools
import json
import threading
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

_ids = itertools.count(1)


def _nid(prefix: str) -> str:
    return f"{prefix}-{next(_ids):04d}"


@dataclass
class Provenance:
    agent: str                 # which worker role produced this
    tool: str = ""             # which tool call produced it
    params: dict = field(default_factory=dict)
    source: str = ""           # URL / accession / DOI
    at: float = field(default_factory=time.time)
    note: str = ""

    @property
    def grounded(self) -> bool:
        """Did a real tool produce this, or did a model simply assert it?"""
        return bool(self.tool) and self.tool not in ("", "model_assertion")


@dataclass
class Artifact:
    kind: str                  # finding | candidate | structure | dataset | skill_note
    title: str
    data: dict
    provenance: Provenance
    id: str = ""
    score: float = 0.0
    verdict: str = "pending"   # pending | admit | defer | reject
    verdict_reason: str = ""
    job_id: str = ""

    def __post_init__(self) -> None:
        if not self.id:
            self.id = _nid(self.kind[:4])

    def to_json(self) -> dict:
        d = asdict(self)
        d["provenance"]["grounded"] = self.provenance.grounded
        return d

    def brief(self, width: int = 150) -> str:
        body = self.data.get("summary") or self.data.get("text") or json.dumps(
            self.data, default=str
        )
        body = " ".join(str(body).split())
        if len(body) > width:
            body = body[: width - 1] + "…"
        src = f" <{self.provenance.source}>" if self.provenance.source else ""
        return f"{self.id} [{self.verdict}] {self.title}: {body}{src}"


@dataclass
class Question:
    text: str
    priority: float = 1.0
    status: str = "open"       # open | claimed | closed
    origin: str = "seed"
    id: str = ""
    opened: float = field(default_factory=time.time)
    closed_reason: str = ""

    def __post_init__(self) -> None:
        if not self.id:
            self.id = _nid("q")


class Blackboard:
    def __init__(self, goal: str, run_dir: Path) -> None:
        self.goal = goal
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()

        self.artifacts: dict[str, Artifact] = {}
        self.frontier: dict[str, Question] = {}
        self.skills: list[dict] = []
        self.cycle = 0
        self.jobs_done = 0
        self.jobs_failed = 0
        self.started = time.time()
        self._summary = ""
        self._log = (self.run_dir / "events.jsonl").open("a", encoding="utf-8")

        self.write_event("run_start", {"goal": goal})

    # ------------------------------------------------------------- events

    def write_event(self, kind: str, payload: dict) -> None:
        rec = {"at": round(time.time(), 3), "kind": kind, **payload}
        with self._lock:
            self._log.write(json.dumps(rec, default=str) + "\n")
            self._log.flush()

    def close(self) -> None:
        with self._lock:
            try:
                self._log.close()
            except Exception:
                pass

    # ---------------------------------------------------------- frontier

    def seed_questions(self, texts: list[str], origin: str = "seed") -> list[Question]:
        made = []
        with self._lock:
            existing = {q.text.strip().lower() for q in self.frontier.values()}
            for t in texts:
                t = t.strip()
                if not t or t.lower() in existing:
                    continue
                q = Question(text=t, origin=origin)
                self.frontier[q.id] = q
                existing.add(t.lower())
                made.append(q)
        for q in made:
            self.write_event("question_open", {"id": q.id, "text": q.text, "origin": origin})
        return made

    def claim_questions(self, n: int) -> list[Question]:
        with self._lock:
            opens = [q for q in self.frontier.values() if q.status == "open"]
            opens.sort(key=lambda q: (-q.priority, q.opened))
            taken = opens[:n]
            for q in taken:
                q.status = "claimed"
            return taken

    def close_question(self, qid: str, reason: str = "answered") -> None:
        with self._lock:
            q = self.frontier.get(qid)
            if q:
                q.status = "closed"
                q.closed_reason = reason
        self.write_event("question_close", {"id": qid, "reason": reason})

    def release_question(self, qid: str) -> None:
        with self._lock:
            q = self.frontier.get(qid)
            if q and q.status == "claimed":
                q.status = "open"
                q.priority *= 0.6   # decay, so a repeatedly-failing question sinks

    def reprioritise(self, subject: str, boost: float = 2.0) -> int:
        """Used by /focus. Returns how many questions matched."""
        needle = subject.lower()
        hit = 0
        with self._lock:
            for q in self.frontier.values():
                if q.status == "open":
                    if needle in q.text.lower():
                        q.priority *= boost
                        hit += 1
                    else:
                        q.priority *= 0.75
        return hit

    def open_count(self) -> int:
        with self._lock:
            return sum(1 for q in self.frontier.values() if q.status == "open")

    # --------------------------------------------------------- artifacts

    def add(self, art: Artifact) -> Artifact:
        with self._lock:
            self.artifacts[art.id] = art
        self.write_event("artifact", art.to_json())
        return art

    def set_verdict(self, aid: str, verdict: str, reason: str, score: float = 0.0) -> None:
        with self._lock:
            art = self.artifacts.get(aid)
            if not art:
                return
            art.verdict = verdict
            art.verdict_reason = reason
            art.score = score
        self.write_event(
            "verdict", {"id": aid, "verdict": verdict, "reason": reason, "score": score}
        )

    def by_verdict(self, verdict: str) -> list[Artifact]:
        with self._lock:
            return [a for a in self.artifacts.values() if a.verdict == verdict]

    def admitted(self) -> list[Artifact]:
        return sorted(self.by_verdict("admit"), key=lambda a: -a.score)

    def candidates(self) -> list[Artifact]:
        with self._lock:
            return sorted(
                [a for a in self.artifacts.values() if a.kind == "candidate"],
                key=lambda a: -a.score,
            )

    # ----------------------------------------------------------- skills

    def add_skill(self, skill: dict) -> None:
        with self._lock:
            names = {s.get("name") for s in self.skills}
            if skill.get("name") in names:
                return
            self.skills.append(skill)
        self.write_event("skill_admit", skill)

    def skill_block(self, context: str = "") -> str:
        """Render skills whose applicability condition is not contradicted.

        Conditions are evaluated as supported / unknown; a condition that
        mentions terms absent from the visible state is 'unknown' and the
        skill is still offered, flagged. Contradiction needs a negation the
        state asserts, which is handled by the critic, not here.
        """
        with self._lock:
            skills = list(self.skills)
        if not skills:
            return ""
        low = context.lower()
        lines = ["LEARNED SKILLS (induced from earlier jobs in this run):"]
        for s in skills[-12:]:
            cond = str(s.get("condition", "")).strip()
            toks = [t for t in cond.lower().split() if len(t) > 4]
            support = "supported" if toks and any(t in low for t in toks) else "unknown"
            lines.append(
                f"  - when {cond or 'applicable'} [{support}] → {s.get('action','')}"
            )
        return "\n".join(lines)

    # ---------------------------------------------------------- summary

    def context_block(self, limit: int = 14) -> str:
        """Rolling view handed to the planner. Bounded by construction."""
        with self._lock:
            adm = sorted(
                [a for a in self.artifacts.values() if a.verdict == "admit"],
                key=lambda a: -a.score,
            )[:limit]
            opens = sorted(
                [q for q in self.frontier.values() if q.status == "open"],
                key=lambda q: (-q.priority, q.opened),
            )[:limit]
            rejected = sum(1 for a in self.artifacts.values() if a.verdict == "reject")

        out = [f"GOAL: {self.goal}", ""]
        if self._summary:
            out += ["SUMMARY SO FAR:", self._summary, ""]
        out.append(f"ADMITTED FINDINGS ({len(adm)} shown):")
        out += [f"  - {a.brief()}" for a in adm] or ["  (none yet)"]
        out += ["", f"OPEN QUESTIONS ({len(opens)} shown of {self.open_count()}):"]
        out += [f"  - [{q.id}] {q.text}" for q in opens] or ["  (frontier empty)"]
        out += [
            "",
            f"RUN STATE: cycle {self.cycle}, jobs ok {self.jobs_done}, "
            f"jobs failed {self.jobs_failed}, rejected artifacts {rejected}",
        ]
        return "\n".join(out)

    def set_summary(self, text: str) -> None:
        with self._lock:
            self._summary = text.strip()

    # ------------------------------------------------------------ report

    def stats(self) -> dict:
        with self._lock:
            verdicts: dict[str, int] = {}
            for a in self.artifacts.values():
                verdicts[a.verdict] = verdicts.get(a.verdict, 0) + 1
            return {
                "cycle": self.cycle,
                "artifacts": len(self.artifacts),
                "verdicts": verdicts,
                "frontier_open": sum(
                    1 for q in self.frontier.values() if q.status == "open"
                ),
                "frontier_total": len(self.frontier),
                "skills": len(self.skills),
                "jobs_done": self.jobs_done,
                "jobs_failed": self.jobs_failed,
                "elapsed_s": round(time.time() - self.started, 1),
            }

    def write_report(self) -> Path:
        adm = self.admitted()
        cands = self.candidates()
        st = self.stats()
        lines = [
            "# Mycelia run report",
            "",
            f"**Goal:** {self.goal}",
            "",
            f"Cycles: {st['cycle']} · artifacts: {st['artifacts']} · "
            f"skills induced: {st['skills']} · elapsed: {st['elapsed_s']}s",
            "",
            "## Admitted findings",
            "",
        ]
        if adm:
            for a in adm:
                src = a.provenance.source or "—"
                lines += [
                    f"### {a.title}  `{a.id}`",
                    "",
                    f"{a.data.get('summary') or a.data.get('text') or json.dumps(a.data, default=str)}",
                    "",
                    f"- score: {a.score:.2f}",
                    f"- tool: `{a.provenance.tool or 'none'}`"
                    f"{'  **(ungrounded)**' if not a.provenance.grounded else ''}",
                    f"- source: {src}",
                    "",
                ]
        else:
            lines += ["_None admitted._", ""]

        if cands:
            lines += ["## Candidate molecules", "", "| id | name | SMILES | score | verdict |", "|---|---|---|---|---|"]
            for c in cands[:40]:
                lines.append(
                    f"| {c.id} | {c.data.get('name','—')} | `{c.data.get('smiles','—')}` "
                    f"| {c.score:.2f} | {c.verdict} |"
                )
            lines.append("")

        if self.skills:
            lines += ["## Induced skills", ""]
            for s in self.skills:
                lines.append(
                    f"- **{s.get('name')}** — when {s.get('condition')} → {s.get('action')}"
                )
            lines.append("")

        lines += [
            "## Caveats",
            "",
            "Every result here is a computational hypothesis. Database lookups are as",
            "reliable as their source; predicted properties are surrogate models with",
            "wide error bars; nothing here has been tested in a wet lab. Findings marked",
            "**(ungrounded)** came from a model assertion with no tool call behind them",
            "and should be treated as unverified.",
            "",
        ]
        path = self.run_dir / "report.md"
        path.write_text("\n".join(lines), encoding="utf-8")
        return path
