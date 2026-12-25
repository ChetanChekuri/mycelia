"""Shared state.

Three jobs:

  1. Hold scientific objects (findings, candidates, structures) so that a
     perpetual run never depends on one ever-growing transcript.
  2. Attach provenance to every single one. A claim with no provenance record
     is a hallucination, and the critic rejects it on that basis alone.
  3. Maintain the frontier: the open questions that make the loop perpetual.
     Jobs do not end the run, they mutate the frontier.

An append-only JSONL log records questions, artifacts and review decisions.
"""

from __future__ import annotations

import errno
import hashlib
import itertools
import json
import os
import secrets
import threading
import time
from dataclasses import asdict, dataclass, field
from itertools import islice
from pathlib import Path

try:  # POSIX single-writer lock.
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None

try:  # Windows single-writer lock (best effort via msvcrt).
    import msvcrt
except ImportError:  # pragma: no cover
    msvcrt = None


# msvcrt locks are mandatory: a locked byte cannot be read through any other
# handle. Lock one byte far past the end so the console can still read the log.
_WIN_LOCK_OFFSET = 0x7FFFFFFE


def _lock_log(fh) -> bool | None:
    """Try a non-blocking exclusive lock on an open log file.

    Returns True when locked, False when another writer holds it, and None
    when this platform or filesystem has no supported locking primitive.
    """
    if fcntl is not None:
        try:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError as exc:
            if exc.errno in (errno.EWOULDBLOCK, errno.EAGAIN, errno.EACCES):
                return False
            return None  # e.g. a network filesystem without flock support
    if msvcrt is not None:
        try:
            # Lock one byte at a fixed offset so every writer contends on the
            # same region regardless of current file length or append position.
            fh.flush()
            os.lseek(fh.fileno(), _WIN_LOCK_OFFSET, os.SEEK_SET)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            return True
        except OSError:
            return False
    return None


def _unlock_log(fh) -> None:
    """Best-effort release of the log lock (closing the file also releases it)."""
    if fcntl is not None:
        try:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        except OSError:
            pass
    elif msvcrt is not None:
        try:
            os.lseek(fh.fileno(), _WIN_LOCK_OFFSET, os.SEEK_SET)
            msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError:
            pass

# Version of the events.jsonl layout. Bump when replay (resume.py) could
# misread an older log. Recorded in the run_start event.
LOG_SCHEMA = 1

_ids = itertools.count(1)


def _nid(prefix: str) -> str:
    return f"{prefix}-{next(_ids):04d}"


def advance_ids(used: int) -> None:
    """Make newly minted ids start above `used`. A resumed run must not reuse ids."""
    global _ids
    nxt = next(_ids)
    _ids = itertools.count(max(nxt, used + 1))


def claim_key(art: "Artifact") -> bytes | None:
    """Fingerprint of a claim backed by a tool result, or None if it has none."""
    p = art.provenance
    if not p.grounded or not p.result_hash:
        return None
    data = {k: v for k, v in art.data.items() if k not in ("claimed_confidence", "assessment")}
    claim = (art.kind, art.title, data, p.result_hash)
    return hashlib.sha256(json.dumps(claim, sort_keys=True, default=str).encode()).digest()


ANSWER_LABELS = {"supported": "Supported", "not_supported": "Not supported",
                 "unclear": "Unclear", "not_applicable": "Not a yes/no question"}


from .evidence import STATUS_WORDS


def conclusion_view(c: dict | None) -> dict | None:
    """The one reading of a conclusion that every view shows.

    The CLI, the dashboard, the browser UI (through the event's label and note),
    and the Markdown and HTML reports all render these fields, so they cannot
    disagree. Older runs whose conclusion has no blocking field still render.
    """
    if not c:
        return None
    answer = c.get("answer") if c.get("answer") in ANSWER_LABELS else "unclear"
    status = c.get("status") or ""
    reason = str(c.get("reason") or "")
    if status == "downgraded":
        proposed = ANSWER_LABELS.get(c.get("proposed"), str(c.get("proposed") or "?"))
        note = f"Proposed {proposed}, downgraded to Unclear: {reason}"
    elif status in ("skipped", "no_evidence", "partial"):
        note = reason
    else:
        note = f"Review: {reason}" if reason else ""
    extra = " ".join(str(c.get("note") or "").split())
    if extra and note and extra.startswith(note):
        note = ""             # a saved conclusion already carries the full note
    if extra and extra not in note:
        note = f"{note} {extra}".strip()
    fu = c.get("followup") or {}
    if fu.get("gap"):
        if fu.get("ran"):
            first = ANSWER_LABELS.get(fu.get("first_answer"), str(fu.get("first_answer") or "?"))
            fu_text = f"Follow-up on \"{fu['gap']}\" ran ({fu.get('admitted', 0)} admitted); first answer was {first}."
        else:
            fu_text = f"Follow-up on \"{fu['gap']}\" not run: {fu.get('reason') or 'skipped'}."
        if fu_text not in note:
            note = f"{note} {fu_text}".strip()
    es = str(c.get("evidence_status") or "")
    bal = c.get("balance") or {}
    return {"answer": answer, "label": ANSWER_LABELS[answer],
            "statement": str(c.get("statement") or ""),
            "for": [str(i) for i in c.get("for") or []],
            "against": [str(i) for i in c.get("against") or []],
            "blocking": str(c.get("blocking") or ""), "status": status, "note": note,
            "evidence_status": es, "evidence_status_text": STATUS_WORDS.get(es, ""),
            "strongest_for": str(bal.get("for") or ""), "strongest_against": str(bal.get("against") or ""),
            "missing": [str(m) for m in c.get("missing") or []]}


def usage_markdown(budget: dict | None) -> list[str]:
    """Per-stage usage: where the model calls, tokens and source calls went."""
    stages = (budget or {}).get("stages") or {}
    if not stages:
        return []
    out = ["**Usage by stage**", "", "| Stage | Model calls | Tokens in | Tokens out | Source calls |",
           "|---|---:|---:|---:|---:|"]
    for name, s in sorted(stages.items(), key=lambda kv: -kv[1].get("calls", 0)):
        out.append(f"| {name} | {s.get('calls', 0)} | {s.get('tokens_in', 0):,} | {s.get('tokens_out', 0):,} | "
                   f"{s.get('tool_calls', 0)} |")
    out.append(f"| total | {budget.get('calls', 0)} | {budget.get('tokens_in', 0):,} | "
               f"{budget.get('tokens_out', 0):,} | {budget.get('tool_calls', 0)} |")
    if budget.get("seconds") is not None:
        out += ["", f"Run time {budget['seconds']:.0f}s"
                + (f" · call cap {budget['max_calls']}" if budget.get("max_calls") else "")]
    return out + [""]


def evidence_markdown(records: dict, conclusion: dict | None = None) -> list[str]:
    if not records:
        return []
    cited = set((conclusion or {}).get("for") or []) | set((conclusion or {}).get("against") or [])
    out = ["## Evidence records", ""]
    for rec in sorted(records.values(), key=lambda r: (r.id not in cited, r.id)):
        state = (f" · {rec.status or '?'} · completed {'yes' if rec.completed else 'no'}"
                 f" · results posted {'yes' if rec.results_posted else 'no'}" if rec.source_type == "trial_registry"
                 else f" · {rec.source_type} · {rec.status or '?'}")
        out.append(f"- **`{rec.id}`**{' (cited)' if rec.id in cited else ''} [{rec.citation}]({rec.url})"
                   f"{state} · stance {rec.stance}" + (f" ({rec.stance_basis})" if rec.stance_basis else ""))
        if rec.details.get("has_boxed_warning"):
            out.append(f"  - boxed warning: \"{rec.details['boxed_warning']}\"")
        if rec.same_study:
            out.append(f"  - same study as: {', '.join(f'`{i}`' for i in rec.same_study)}")
        if rec.licence or rec.source_version:
            out.append(f"  - licence: {rec.licence or '?'}" + (f" · source version {rec.source_version}" if rec.source_version else ""))
        for e in rec.endpoints[:2]:
            out.append(f"  - primary endpoint: {e.get('measure', '')}" + (f" (p={e['p']})" if e.get("p") else ""))
        if rec.excerpt:
            out.append(f"  - {rec.excerpt_field}: \"{rec.excerpt}\"")
        if rec.scope_flags:
            out.append(f"  - scope: {'; '.join(rec.scope_flags)}")
    return out + [""]


def conclusion_markdown(c: dict | None) -> list[str]:
    v = conclusion_view(c)
    if not v:
        return []
    out = ["## Conclusion", "", f"**{v['label']}.** {v['statement']}".rstrip(), ""]
    if v["for"]:
        out.append(f"- evidence for: {', '.join(f'`{i}`' for i in v['for'])}")
    if v["against"]:
        out.append(f"- evidence against: {', '.join(f'`{i}`' for i in v['against'])}")
    if v["evidence_status"]:
        out.append(f"- strongest evidence for: {'`' + v['strongest_for'] + '`' if v['strongest_for'] else 'none found'}")
        out.append(f"- strongest evidence against: "
                   f"{'`' + v['strongest_against'] + '`' if v['strongest_against'] else 'none found'}")
        out.append(f"- evidence status: {v['evidence_status_text'] or v['evidence_status']}")
    if v["missing"]:
        out.append("- missing: " + "; ".join(v["missing"]))
    if v["blocking"]:
        out.append(f"- blocking problem: {v['blocking']}")
    if v["note"]:
        out.append(f"- {v['note']}")
    return out + [""]


@dataclass
class Provenance:
    agent: str                 # which worker role produced this
    tool: str = ""             # which tool call produced it
    params: dict = field(default_factory=dict)
    source: str = ""           # URL / accession / DOI
    at: float = field(default_factory=time.time)
    note: str = ""
    result_hash: str = ""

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
    def __init__(self, goal: str, run_dir: Path, *, resume: bool = False) -> None:
        self.goal = goal
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()

        self.artifacts: dict[str, Artifact] = {}
        self._claims: dict[bytes, str] = {}
        self._observations: set[str] = set()
        self.repeats = 0
        self.stalled_cycles = 0
        self.frontier: dict[str, Question] = {}
        self.skills: list[dict] = []
        self.adjudications: list[dict] = []
        self.cycle = 0
        self.jobs_done = 0
        self.jobs_failed = 0
        self.jobs_cancelled = 0
        self.started = time.time()
        self._summary = ""
        self.conclusion: dict | None = None
        self.brief: dict | None = None
        self.evidence: dict = {}               # record id -> EvidenceRecord
        self.lookup_errors: list = []          # failed direct lookups, for the evidence status
        self.lookup_notes: list = []           # what a lookup could not find ("no label found ...")
        self.resumes = 0
        # newline="\n": JSONL stays LF-only on Windows too; resume counts bytes by b"\n".
        self._log = (self.run_dir / "events.jsonl").open("a", encoding="utf-8", newline="\n")
        # One writer per log. A killed process drops the lock, so a stale log resumes.
        if _lock_log(self._log) is False:
            self._log.close()
            raise RuntimeError(f"{self.run_dir} is in use by another running process")

        if not resume:
            from . import __version__
            self.write_event("run_start", {"goal": goal, "schema": LOG_SCHEMA,
                                           "version": __version__})

    # ------------------------------------------------------------- events

    def write_event(self, kind: str, payload: dict) -> None:
        rec = {**payload, "at": round(time.time(), 3), "kind": kind}
        with self._lock:
            self._log.write(json.dumps(rec, default=str) + "\n")
            self._log.flush()

    def truncate_log(self, offset: int) -> None:
        """Cut the log back to `offset` bytes (used to drop a half-written last line)."""
        with self._lock:
            self._log.flush()
            os.ftruncate(self._log.fileno(), offset)

    def close(self) -> None:
        with self._lock:
            try:
                self._log.flush()
                _unlock_log(self._log)
            except Exception:
                pass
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

    def open_questions(self) -> list[Question]:
        with self._lock:
            return sorted((q for q in self.frontier.values() if q.status == "open"),
                          key=lambda q: (-q.priority, q.opened))

    def claim_question(self, qid: str) -> bool:
        with self._lock:
            q = self.frontier.get(qid)
            if not q or q.status != "open":
                return False
            q.status = "claimed"
            return True

    def claim_questions(self, n: int) -> list[Question]:
        with self._lock:
            opens = self.open_questions()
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

    def add_once(self, art: Artifact) -> Artifact | None:
        """Keep one copy of a repeated claim backed by an identical tool result."""
        p = art.provenance
        if not p.grounded or not p.result_hash:
            return self.add(art)
        key = claim_key(art)
        # Two concurrent workers can finish the same lookup at the same time.
        with self._lock:
            previous = self._claims.get(key)
            if previous is not None:
                self.repeats += 1
                self.write_event("artifact_repeat", {"original": previous, "job": art.job_id,
                                                     "cycle": self.cycle})
                return None
            self.add(art)
            self._claims[key] = art.id
            return art

    def observation_count(self) -> int:
        with self._lock:
            return len(self._observations)

    def add(self, art: Artifact) -> Artifact:
        with self._lock:
            self.artifacts[art.id] = art
        payload = art.to_json()
        payload["artifact_kind"] = payload.pop("kind")
        self.write_event("artifact", payload)
        return art

    def set_verdict(self, aid: str, verdict: str, reason: str, score: float = 0.0) -> None:
        with self._lock:
            art = self.artifacts.get(aid)
            if not art:
                return
            art.verdict = verdict
            art.verdict_reason = reason
            art.score = score
            self._note_observation(art)
        self.write_event(
            "verdict", {"id": aid, "verdict": verdict, "reason": reason, "score": score}
        )

    def _note_observation(self, art: Artifact) -> None:
        if (art.verdict in ("admit", "defer") and art.provenance.grounded
                and art.provenance.result_hash and not art.data.get("from_empty_result")):
            self._observations.add(art.provenance.result_hash)

    def by_verdict(self, verdict: str) -> list[Artifact]:
        with self._lock:
            return [a for a in self.artifacts.values() if a.verdict == verdict]

    def recent_artifacts(self, count: int | None = None) -> list[Artifact]:
        """Newest first, without copying the whole board on each screen refresh."""
        with self._lock:
            return list(islice(reversed(self.artifacts.values()), count))

    def get_artifact(self, aid: str) -> Artifact | None:
        with self._lock:
            return self.artifacts.get(aid)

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

    # ------------------------------------------------------- adjudication

    ADJUDICATION_RULINGS = ("uphold", "reject", "narrow")

    def adjudicate(self, challenge_id: str, ruling: str, note: str,
                   reviewer: str = "operator") -> dict:
        """Record an explicit expert ruling on admitted counter-evidence.

        Rulings are human judgements, not tool-grounded findings. They are
        append-only events; if a challenge is ruled more than once, the latest
        ruling is the one the ledger applies. `reject` excludes the challenge
        from the score, `narrow` treats it as a qualification, and `uphold`
        leaves it in force — all three remain visible in the dossier.
        """
        ruling = str(ruling or "").strip().lower()
        if ruling not in self.ADJUDICATION_RULINGS:
            raise ValueError(
                f"ruling must be one of {', '.join(self.ADJUDICATION_RULINGS)}")
        note = " ".join(str(note or "").split())
        if len(note) < 10:
            raise ValueError("an adjudication needs a rationale of at least 10 characters")
        reviewer = " ".join(str(reviewer or "operator").split())[:80] or "operator"
        with self._lock:
            art = self.artifacts.get(challenge_id)
            if art is None or art.kind != "finding":
                raise ValueError(f"{challenge_id!r} is not a finding artifact in this run")
            if art.verdict != "admit":
                raise ValueError(
                    f"{challenge_id} is {art.verdict}, not admitted; only admitted "
                    "counter-evidence can be adjudicated")
            stance = str(art.data.get("stance") or (
                "opposes" if str(art.provenance.agent).lower() == "redteam" else "supports"))
            if stance not in ("opposes", "qualifies"):
                raise ValueError(
                    f"{challenge_id} is not admitted counter-evidence (stance: {stance})")
            adj = {
                "id": _nid("adj"),
                "challenge": challenge_id,
                "ruling": ruling,
                "note": note[:600],
                "reviewer": reviewer,
                "at": round(time.time(), 3),
            }
            self.adjudications.append(adj)
        self.write_event("adjudication", adj)
        return adj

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
        if self.brief:
            from .brief import brief_lines
            out.append("HOW THE QUESTION WAS READ (fields marked assumption were not in the question):")
            out += [f"  - {label}: {value} [{src}]" for label, value, src in brief_lines(self.brief)]
            out += [f"  - required check: {c}" for c in self.brief.get("required_checks") or []]
            out.append("")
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

    def add_evidence(self, rec) -> str:
        """Keep one record per source id; a second lookup of the same study merges."""
        from .evidence import link_same_study, merge
        with self._lock:
            old = self.evidence.get(rec.id)
            rec = merge(old, rec) if old else rec
            self.evidence[rec.id] = rec
            link_same_study(self.evidence)
            self.write_event("evidence_record", {**rec.to_dict(), "merged": old is not None})
            return rec.id

    def set_conclusion(self, result: dict) -> None:
        with self._lock:
            self.conclusion = dict(result)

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
                "distinct_results": len(self._observations),
                "repeats": self.repeats,
                "stalled_cycles": self.stalled_cycles,
                "verdicts": verdicts,
                "frontier_open": sum(
                    1 for q in self.frontier.values() if q.status == "open"
                ),
                "frontier_total": len(self.frontier),
                "skills": len(self.skills),
                "adjudications": len(self.adjudications),
                "jobs_done": self.jobs_done,
                "jobs_failed": self.jobs_failed,
                "jobs_cancelled": self.jobs_cancelled,
                "elapsed_s": round(time.time() - self.started, 1),
            }

    def write_report(self, *, provider="", budget=None, reason="") -> Path:
        with self._lock:
            return self._write_report(provider, budget, reason)

    def _write_report(self, provider, budget, reason) -> Path:
        adm = self.admitted()
        cands = self.candidates()
        st = self.stats()
        from .config import PLANS
        if provider == "public-snapshot":
            costs = "Curated public-record snapshot · deterministic extraction"
        elif provider in PLANS:
            costs = PLANS[provider]
        else:
            costs = (
                f"Estimated spend ${budget['spent_usd']:.4f}" if budget else "")
        state_label = "Run status" if reason in ("snapshot", "in progress") else "Stop reason"
        lines = [
            "# Mycelia run report",
            "",
            f"**Goal:** {self.goal}",
            "",
            f"Cycles: {st['cycle']} · artifacts: {st['artifacts']} · "
            f"skills induced: {st['skills']} · elapsed: {st['elapsed_s']}s"
            + (f" · resumed {self.resumes}x" if self.resumes else ""),
            "",
            *(["> **Simulation** · Mock reasoning and verdicts. Do not use as evidence.", ""]
              if provider == "mock" else []),
            *(["> Synthetic records · AI-generated reviews for demonstration only.", ""]
              if budget and budget.get("sample") else []),
            *(["> **Curated public-record snapshot** · Deterministic extraction from bundled "
               "public records; no model reasoning. Re-query live sources before acting.", ""]
              if provider == "public-snapshot" else []),
            *([f"**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) "
               f"· [evidence.json](evidence.json)", ""]),
            *([f"**Provider** {provider} · {costs} "
               f"· **Model calls** {budget['calls']} · **{state_label}** {reason}", ""] if budget else []),
            *([f"> {budget['estimated']} model call(s) returned no token usage; their cost is "
               "estimated from text length.", ""] if budget and budget.get("estimated") else []),
            *usage_markdown(budget),
            f"**Jobs** {st['jobs_done']} completed · {st['jobs_failed']} failed · "
            f"{st['jobs_cancelled']} cancelled · "
            f"{st['frontier_open']} open questions",
            "",
            f"**Distinct results supporting admitted or deferred claims** {st['distinct_results']}"
            f" · **Repeats skipped** {st['repeats']} · **Cycles since new data** {st['stalled_cycles']}",
            "",
            *__import__("mycelia.brief", fromlist=["brief_markdown"]).brief_markdown(self.brief),
            *conclusion_markdown(self.conclusion),
            *evidence_markdown(self.evidence, self.conclusion),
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
                    f"- review: {a.verdict_reason}",
                    f"- tool: `{a.provenance.tool or 'none'}`"
                    f"{'  **(ungrounded)**' if not a.provenance.grounded else ''}",
                    f"- source: {src}",
                    *([f"- records: {', '.join(map(str, a.data['records'][:5]))}"]
                      if isinstance(a.data.get("records"), list) and a.data["records"] else []),
                    *([f"- quote (verified against tool result): \"{a.data['quote']}\""]
                      if a.data.get("quote_verified") and a.data.get("quote") else []),
                    *([f"- quote (UNVERIFIED): \"{a.data['quote']}\""]
                      if a.data.get("quote") and a.data.get("quote_verified") is False else []),
                    "",
                ]
        else:
            lines += ["_None admitted._", ""]

        if self.adjudications:
            lines += ["## Expert adjudications", "",
                      "_Latest valid ruling per challenge is applied in the dossier; earlier rulings remain in this log._", ""]
            for adj in self.adjudications:
                lines.append(
                    f"- `{adj['id']}` **{adj['ruling']}** `{adj['challenge']}` — "
                    f"{adj['note']} _(reviewer: {adj['reviewer']})_"
                )
            lines.append("")

        other = [a for state in ("defer", "reject", "pending") for a in self.by_verdict(state)]
        if other:
            lines += ["## Other review decisions", ""]
            for a in other:
                lines.append(f"- **{a.verdict}** `{a.id}` {a.title} — {a.verdict_reason or 'Not reviewed'}")
            lines.append("")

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
        self._atomic_write(path, "\n".join(lines))
        from .htmlreport import render_html
        self._atomic_write(self.run_dir / "report.html", render_html(self, provider, budget, reason))
        # Decision dossier and machine-readable evidence ledger. Imported lazily
        # so blackboard stays independent of presentation code during replay.
        from .evidence import write_artifacts
        write_artifacts(self, provider=provider, budget=budget, reason=reason)
        return path

    @staticmethod
    def _atomic_write(path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        # open("x"), not mkstemp: the file keeps the user's normal permissions.
        draft = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
        try:
            with open(draft, "x", encoding="utf-8") as fh:
                fh.write(text)
                fh.flush()
                os.fsync(fh.fileno())
            draft.replace(path)
        except BaseException:
            try:
                draft.unlink()
            except OSError:
                pass
            raise
