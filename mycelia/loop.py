"""The perpetual loop.

Runs on a background thread so the UI thread stays responsive and can accept
steering at any moment. One cycle:

    drain steering  ->  plan N independent jobs  ->  run them in parallel
    ->  critic gates every artifact  ->  update the frontier
    ->  (periodically) induce and review skills  ->  repeat

Runs end on a stop request, an explicit limit, access failure or sustained
lack of new source data. The final report is written on every exit path.
"""

from __future__ import annotations

import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

from . import resume as resume_mod
from .agents import Concluder, Critic, EvidenceCheck, Inducer, Job, Orchestrator, Worker, advance_job_ids
from .blackboard import Blackboard
from .config import PLANS, Config
from .demo import demo_registry
from .llm import Budget, CallCancelled, ModelClient, ProviderFailure, RunStop
from .steering import SteeringQueue
from .tools import ToolRegistry, build_registry


def _count(n: int, noun: str) -> str:
    return f"{n} {noun}{'s' if n != 1 else ''}"


@dataclass
class Event:
    kind: str
    text: str = ""
    job: Job | None = None
    data: dict | None = None
    at: float = 0.0



def describe_models(cfg) -> str:
    """One line naming the models in use, e.g. "gpt-6-luna · high effort"."""
    roles = {cfg.model_plan, cfg.model_work, cfg.model_crit}
    if len(roles) == 1:
        names = cfg.model_work
    else:
        names = f"plan {cfg.model_plan} · work {cfg.model_work} · critic {cfg.model_crit}"
    return names + (f" · {cfg.effort} effort" if cfg.effort else "")

class Harness:
    def __init__(
        self,
        goal: str,
        cfg: Config,
        *,
        on_event=None,
        registry: ToolRegistry | None = None,
        allow_code_exec: bool = False,
        resume: Path | str | None = None,
    ) -> None:
        """`resume` is an existing run directory to continue (see resume.py)."""
        if cfg.sample:
            from . import sample
            if cfg.provider != "codex" or cfg.demo or allow_code_exec or registry is not None:
                raise ValueError("Sample runs require Codex and only the built-in sample documents")
            registry = sample.registry()
        if cfg.demo:
            if cfg.provider != "mock" or allow_code_exec or registry is not None:
                raise ValueError("Demo requires mock mode and the offline registry")
            registry = demo_registry()
        self.cfg = cfg
        self._emit_cb = on_event

        self.failed = False
        self.report_path = None
        self.replayed: resume_mod.ReplayState | None = None
        if resume is not None:
            self.run_dir = Path(resume)
            try:
                self.bb = Blackboard("", self.run_dir, resume=True)
            except RuntimeError as exc:
                raise resume_mod.ResumeError(str(exc)) from None
            try:
                self.replayed = resume_mod.load(self.run_dir)
                resume_mod.check_compatible(self.replayed, cfg)
            except Exception:
                self.bb.close()
                raise
            goal = self.replayed.goal
            resume_mod.keep_tail(self.bb, self.replayed)
            resume_mod.restore_board(self.bb, self.replayed)
            advance_job_ids(self.replayed.max_job_id)
        else:
            stamp = time.strftime("%Y%m%d-%H%M%S")
            Path(cfg.run_dir).mkdir(parents=True, exist_ok=True)
            self.run_dir = Path(tempfile.mkdtemp(prefix=stamp + "-", dir=cfg.run_dir))
            self.bb = Blackboard(goal, self.run_dir)
        self.goal = goal
        self.bb.write_event("configuration", {"provider": cfg.provider, "demo": cfg.demo,
                                              "model": cfg.model_work, "max_cycles": cfg.max_cycles,
                                              "sample": cfg.sample, "effort": "high" if cfg.provider == "codex" else None,
                                              "stall_cycles": cfg.stall_cycles})
        self.steering = SteeringQueue(listener=self.bb.write_event)
        self.budget = Budget(cfg)
        self._stop = threading.Event()
        self._closing = threading.Event()
        self.client = ModelClient(cfg, self.budget, stop=self._stop)
        self.registry = registry or build_registry(
            allow_code_exec=allow_code_exec,
            http_cache=cfg.http_cache,
            workdir=self.run_dir / "scratch",
        )

        self.orch = Orchestrator(self.client, cfg)
        self.worker = Worker(self.client, cfg, self.registry)
        self.critic = Critic(self.client, cfg)
        self.registry.observer = self.budget.record_tool
        self.budget.on_call = self._log_call
        self.jobs_started = 0
        self.inducer = Inducer(self.client, cfg)
        if self.replayed:
            st = self.replayed
            self.budget.restore(st.budget)
            requeued = resume_mod.restore_steering(self.steering, st)
            self.inducer.admitted = len(st.skills)
            self.inducer.rejected = st.skills_rejected
            self.inducer.proposed = len(st.skills) + st.skills_rejected
            self.bb.write_event("resumed", {
                "from_cycle": st.cycle, "last_complete_cycle": st.last_cycle_end,
                "interrupted_cycle": st.interrupted, "previous_stop": st.last_stop,
                "dropped_unreviewed": st.pending_artifacts, "requeued_directives": requeued,
                "stalled_cycles": st.stalled, "budget": self.budget.snapshot(),
                "warnings": st.warnings, "demo": cfg.demo})

        self._lock = threading.RLock()
        self._gate = threading.Condition(self._lock)
        self._pause = False
        self._step = False
        self._phase = "ready"
        self._thread: threading.Thread | None = None
        self.queued: dict[str, Job] = {}
        self.active: dict[str, Job] = {}
        self.history: list[Job] = []
        self.stop_reason = ""
        self._planner_misses = 0
        self._next_report = 0.0
        # A cycle limit still allows one final falsification cycle if the last
        # cycle admitted support claims whose adversarial checks are still open.
        self._falsify_grace_used = False
        self._falsify_grace_pending = False

    # ---------------------------------------------------------------- api

    def start(self, *, step: bool = False) -> None:
        with self._gate:
            if self._thread is not None:
                return  # A completed run owns a closed log.
            if step:
                self._pause = self._step = True
            self._thread = threading.Thread(target=self._main, name="mycelia-loop", daemon=True)
            self._thread.start()

    def stop(self, reason: str = "operator stopped the run") -> None:
        with self._gate:
            if self._stop.is_set():
                self._closing.set()  # a second stop also cancels the conclusion
            self.stop_reason = self.stop_reason or reason
            self._stop.set()
            self._gate.notify_all()

    def _log_call(self, rec: dict) -> None:
        try:
            self.bb.write_event("model_call", rec)
        except Exception:  # noqa: BLE001 (a closed log must not fail a call)
            pass

    def _handle_stop(self, exc: RunStop) -> None:
        if isinstance(exc, ProviderFailure):
            self.failed = True
            self._emit("error", str(exc))
        self.stop(str(exc))

    def set_model(self, model: str | None = None, effort: str | None = None,
                  role: str = "all") -> str:
        """Change the model and/or ChatGPT effort. Takes effect on the next model call.

        role is all, plan, work or critic. Raises ValueError with a readable reason.
        """
        cfg = self.cfg
        model = (model or "").strip() or None
        effort = (effort or "").strip().lower() or None
        if role not in ("all", "plan", "work", "critic"):
            raise ValueError("role must be all, plan, work or critic")
        if model and (len(model) > 80 or not all(ch.isalnum() or ch in "._-:/" for ch in model)):
            raise ValueError(f"not a model id: {model!r}")
        if effort in ("auto", "default"):
            effort = None
            clear_effort = cfg.provider != "codex"
        else:
            clear_effort = False
        if effort and cfg.provider != "codex":
            from .model_catalog import check_effort
            problem = check_effort(cfg.provider, effort)
            if problem:
                raise ValueError(problem)
        fields = {"all": ("model_plan", "model_work", "model_crit"), "plan": ("model_plan",),
                  "work": ("model_work",), "critic": ("model_crit",)}[role]
        new_effort = effort or cfg.effort
        if cfg.provider == "codex":
            from .codex_models import check
            models = {getattr(cfg, f) for f in ("model_plan", "model_work", "model_crit")}
            if model:
                models = {model} | {getattr(cfg, f) for f in
                                    {"model_plan", "model_work", "model_crit"} - set(fields)}
            for m in models:
                problem = check(m, new_effort)
                if problem:
                    raise ValueError(problem)
        if model:
            for f in fields:
                setattr(cfg, f, model)
        if effort:
            cfg.effort = effort
        elif clear_effort:
            cfg.effort = ""
        state = {"model_plan": cfg.model_plan, "model_work": cfg.model_work,
                 "model_crit": cfg.model_crit, "effort": cfg.effort}
        try:
            self.bb.write_event("model_change", state)
        except Exception:  # noqa: BLE001
            pass
        text = describe_models(cfg)
        self._emit("model_change", text, data=state)
        return text

    def pause(self) -> None:
        with self._gate:
            self._pause, self._step = True, False
            self._gate.notify_all()

    def resume(self) -> None:
        with self._gate:
            self._pause = self._step = False
            self._gate.notify_all()

    def next_cycle(self) -> bool:
        """Grant one planning turn, only at an actual pause boundary."""
        with self._gate:
            if self._phase != "paused" or self._step or not self._pause or self._stop.is_set():
                return False
            self._step = True
            self._gate.notify_all()
            return True

    def _await_cycle(self) -> bool:
        with self._gate:
            if self._pause and not self._step:
                self._phase = "paused"
                self._gate.notify_all()
                self._gate.wait_for(lambda: not self._pause or self._step or self._stop.is_set())
            if self._stop.is_set():
                return False
            self._step = False
            self._phase = "planning"
            return True

    @property
    def running(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    @property
    def paused(self) -> bool:
        with self._lock:
            return self._pause

    def join(self, timeout: float | None = None) -> None:
        if self._thread:
            self._thread.join(timeout)

    def snapshot(self) -> dict:
        def describe(job: Job) -> dict:
            return {"id": job.id, "role": job.role, "objective": job.objective,
                    "steps": job.steps, "status": job.status, "note": job.note,
                    "elapsed": round(job.elapsed, 1) if job.started else 0}

        with self._lock:
            with self.bb._lock:
                fq = [q for q in self.bb.frontier.values()
                      if str(q.origin).startswith("falsify:")]
            return {
                "cycle": self.bb.cycle,
                "phase": self._phase,
                "queued": [describe(j) for j in self.queued.values()],
                "active": [describe(j) for j in self.active.values()],
                "recent": [describe(j) for j in reversed(self.history[-25:])],
                "budget": self.budget.snapshot(),
                "board": self.bb.stats(),
                "falsification": {
                    "questions": len(fq),
                    "closed": sum(1 for q in fq if q.status == "closed"),
                    "open": sum(1 for q in fq if q.status == "open"),
                },
                "steering": self.steering.snapshot(),
                "critic": {
                    "hard_rejects": self.critic.hard_rejects,
                    "model_calls": self.critic.model_calls,
                },
                "skills": {
                    "proposed": self.inducer.proposed,
                    "admitted": self.inducer.admitted,
                    "rejected": self.inducer.rejected,
                },
                "paused": self.paused,
                "running": self.running,
            }

    # -------------------------------------------------------------- events

    def _emit(self, kind: str, text: str = "", job: Job | None = None, data: dict | None = None):
        ev = Event(kind=kind, text=text, job=job, data=data, at=time.time())
        if self._emit_cb:
            try:
                self._emit_cb(ev)
            except Exception:
                pass

    # ---------------------------------------------------------------- main

    def _main(self) -> None:
        try:
            if self._stop.is_set():
                return
            if self.cfg.provider == "codex":
                from .codex import check_login
                self._phase = "connecting"
                check_login()
            if self.cfg.provider == "claude":
                from .claude_code import check_login as claude_login
                self._phase = "connecting"
                claude_login()
            if self.replayed and self.bb.frontier:
                st = self.replayed
                usage = (PLANS[self.cfg.provider] if self.cfg.provider in PLANS
                         else f"${self.budget.spent:.4f} already spent")
                self._emit("boot", f"resumed at cycle {st.cycle} · {self.bb.open_count()} open questions · {usage}")
                for w in st.warnings:
                    self._emit("error", w)
            else:
                self._phase = "seeding"
                self._emit("boot", "seeding frontier from goal")
                seeds = []
                if self.cfg.brief != "off" and not (self.cfg.demo or self.cfg.sample):
                    with self.budget.stage("brief", "read the question into a research brief"):
                        brief = self.orch.read_brief(self.goal).to_dict()
                    with self.bb._lock:
                        self.bb.brief = brief
                    self.bb.write_event("brief", brief)
                    self._emit("brief", f"question read: {brief['path']}", data=brief)
                    seeds = list(brief.get("seeds") or [])
                if not seeds:
                    with self.budget.stage("seed", "turn the goal into opening questions"):
                        seeds = self.orch.seed(self.goal)
                self.bb.seed_questions(seeds, origin="seed")
                self._emit("seeded", f"{len(seeds)} opening questions", data={"questions": seeds})

            while self._await_cycle():
                self.budget.check()
                self._cycle()
                if self._stop.is_set():
                    break
                if self.cfg.max_cycles and self.bb.cycle >= self.cfg.max_cycles:
                    if self._falsify_grace_pending:
                        self._falsify_grace_pending = False
                    else:
                        self.stop("cycle limit reached")
                        break
                self.budget.check()
                # Leave a readable report during long unattended runs, too.
                if self.paused or time.monotonic() >= self._next_report:
                    self._save_progress()
                if self.cfg.cycle_pause:
                    with self._gate:
                        self._phase = "waiting"
                        self._gate.wait_for(lambda: self._pause or self._stop.is_set(),
                                            self.cfg.cycle_pause)

        except RunStop as exc:
            self._handle_stop(exc)
        except Exception as exc:  # noqa: BLE001
            self.failed = True
            self.stop(f"loop crashed: {type(exc).__name__}: {exc}")
            self._emit("error", f"{type(exc).__name__}: {exc}")
        finally:
            self._conclude()
            self._phase = "saving"
            try:
                self.report_path = self.bb.write_report(provider=self.cfg.provider,
                                                        budget=self.budget.snapshot(),
                                                        reason=self.stop_reason)
                self._emit("report", str(self.report_path))
            except Exception as exc:
                self.failed = True
                self._emit("error", f"Could not save report: {exc}")
            try:
                self.bb.write_event("run_stop", {"reason": self.stop_reason,
                                                 "budget": self.budget.snapshot(), "failed": self.failed})
            except Exception as exc:
                self.failed = True
                self._emit("error", f"Could not finish log: {exc}")
            finally:
                self.bb.close()
            self._phase = "failed" if self.failed else "finished"
            self._emit("stopped", self.stop_reason or "stopped")

    def _conclude(self) -> None:
        """Answer the goal from the admitted record before the report is written.

        Runs after a normal end or an operator stop, not after a failure or a
        spent budget. It uses its own client: the run's client refuses calls
        once the run is stopping. A second stop request cancels it.
        """
        if self.failed or self.cfg.sample:
            return
        if "budget" in (self.stop_reason or "").lower() or "call cap" in (self.stop_reason or "").lower():
            # No room for a model call: a partial answer from the record, made in code.
            n = sum(1 for a in self.bb.admitted() if a.kind == "finding")
            result = {"answer": "unclear", "status": "partial",
                      "statement": (f"The run stopped before a checked answer: {self.stop_reason}. "
                                    f"{n} admitted finding{'s are' if n != 1 else ' is'} listed below, unreviewed as a whole."),
                      "for": [], "against": [], "reason": f"partial: {self.stop_reason}"}
            from .blackboard import conclusion_view
            view = conclusion_view(result)
            result = {**result, "label": view["label"], "note": view["note"]}
            self.bb.set_conclusion(result)
            self.bb.write_event("conclusion", result)
            self._emit("conclusion", result["statement"], data=result)
            return
        self._phase = "concluding"
        self._emit("concluding", "writing the conclusion from admitted findings")
        client = ModelClient(self.cfg, self.budget, stop=self._closing)
        if self.cfg.provider != "mock" and not self.cfg.demo:
            try:
                check = EvidenceCheck(self.registry)
                with self.budget.stage("evidence_check", "direct lookups before the conclusion"):
                    added = check.run(self.bb)
                if added:
                    self._emit("evidence", f"direct lookups added {len(added)} findings: " + ", ".join(added))
                for err in check.errors:
                    self._emit("error", f"Direct lookup failed: {err}")
            except Exception as exc:  # noqa: BLE001 (lookups are a bonus; never block the conclusion)
                self._emit("error", f"Direct lookups failed: {type(exc).__name__}: {exc}")
        try:
            with self.budget.stage("conclude", "one checked final answer"):
                result = Concluder(client, self.cfg).conclude(self.bb)
        except Exception as exc:  # noqa: BLE001 (a conclusion must never lose the report)
            result = {"answer": "unclear", "status": "skipped", "statement": "",
                      "for": [], "against": [], "reason": f"{type(exc).__name__}: {exc}"[:300]}
        result = self._follow_up(client, result)
        from .blackboard import conclusion_view
        view = conclusion_view(result)
        result = {**result, "label": view["label"], "note": view["note"]}
        self.bb.set_conclusion(result)
        try:
            self.bb.write_event("conclusion", result)
        except Exception as exc:  # noqa: BLE001
            self._emit("error", f"Could not log conclusion: {exc}")
        self._emit("conclusion", result.get("statement") or result.get("reason", ""), data=result)

    def _follow_up(self, client, first: dict) -> dict:
        """One targeted job when a single missing fact could change an unclear answer.

        Runs at most once, only if the conclusion named that fact and the
        ledger can pay for one job plus a second checked answer. The new
        artifacts go through the critic like any other; then the answer is
        concluded again. Anything that fails keeps the first answer.
        """
        gap = str(first.get("decisive_gap") or "").strip()
        if (not gap or first.get("answer") != "unclear" or not self.cfg.followup
                or self.cfg.sample or self._closing.is_set()):
            return first
        st = self.budget.snapshot()["stages"]
        done = max(1, self.bb.jobs_done + self.bb.jobs_failed)
        per_job = ((st.get("work", {}).get("calls", 0) + st.get("review", {}).get("calls", 0)) / done
                   if self.bb.jobs_done + self.bb.jobs_failed else self.cfg.max_job_steps + 2)
        final = max(3, st.get("conclude", {}).get("calls", 0))
        if self.cfg.max_jobs and self.jobs_started >= self.cfg.max_jobs:
            return {**first, "followup": {"gap": gap, "ran": False, "reason": f"job cap of {self.cfg.max_jobs} reached"}}
        if self.budget.afford(1, per_job_calls=per_job, final_calls=final) < 1:
            self._emit("budget", f"no room for a follow-up on: {gap}")
            return {**first, "followup": {"gap": gap, "ran": False, "reason": "not enough budget left"}}
        job = Job("clinical", gap, success="find the one fact named, with its source")
        self.jobs_started += 1
        self._emit("followup", f"one targeted follow-up: {gap}", data={"gap": gap, "job": job.id})
        admitted = 0
        try:
            with self.budget.stage("followup", f"targeted follow-up: {gap}"):
                arts = Worker(client, self.cfg, self.registry).run(
                    job, self.bb, on_event=lambda j, k, t: self._emit(f"job_{k}", t, job=j),
                    stopped=self._closing.is_set)
                critic = Critic(client, self.cfg)
                for art in arts:
                    verdict, score, reason = critic.judge(art, self.bb)
                    self.bb.set_verdict(art.id, verdict, reason, score)
                    admitted += verdict == "admit"
            with self.budget.stage("conclude", "checked answer after the follow-up"):
                second = Concluder(client, self.cfg).conclude(self.bb)
        except Exception as exc:  # noqa: BLE001 (the first answer stands)
            self._emit("error", f"follow-up failed: {type(exc).__name__}: {exc}")
            return {**first, "followup": {"gap": gap, "ran": False, "reason": f"{type(exc).__name__}"}}
        self.bb.write_event("followup", {"gap": gap, "job": job.id, "admitted": admitted,
                                         "first_answer": first.get("answer"), "answer": second.get("answer")})
        second.pop("decisive_gap", None)    # one follow-up only
        return {**second, "followup": {"gap": gap, "ran": True, "job": job.id, "admitted": admitted,
                                       "first_answer": first.get("answer")}}

    def _save_progress(self) -> None:
        try:
            self.bb.write_report(provider=self.cfg.provider, budget=self.budget.snapshot(),
                                 reason="in progress")
        except OSError as exc:
            self._emit("error", f"Could not save progress: {exc}")
        self._next_report = time.monotonic() + 60

    # --------------------------------------------------------------- cycle

    def _cycle(self) -> None:
        self.bb.cycle += 1
        cyc = self.bb.cycle
        self.bb.write_event("cycle_start", {"cycle": cyc})
        self._emit("cycle", f"cycle {cyc}")
        before = self.bb.observation_count()
        try:
            outcome = self._run_batch(cyc)
        except RunStop as exc:
            self._handle_stop(exc)
            outcome = None
        produced, admitted = outcome or (0, 0)
        fresh = self.bb.observation_count() - before
        if not self._stop.is_set():
            self.bb.stalled_cycles = 0 if fresh else self.bb.stalled_cycles + 1
        self.bb.write_event("cycle_end", {"cycle": cyc, "admitted": admitted, "new_results": fresh,
                                          "board": self.bb.stats(), "budget": self.budget.snapshot()})
        total = (f"{self.budget.calls} model calls" if self.cfg.provider in PLANS
                 else f"${self.budget.spent:.4f} total")
        self._emit(
            "cycle_done",
            f"Cycle {cyc}  ·  {_count(produced, 'artifact')}  ·  {admitted} admitted  ·  "
            f"{self.bb.open_count()} open  ·  {total}",
        )
        if self._stop.is_set():
            return
        limit, stalled = self.cfg.stall_cycles, self.bb.stalled_cycles
        at_limit = self.cfg.max_cycles and cyc >= self.cfg.max_cycles
        if (at_limit or (limit and stalled >= limit)) and self.bb.jobs_failed and not self.bb.jobs_done:
            self.failed = True
            self.stop("all dispatched jobs failed")
            return
        if at_limit:
            with self.bb._lock:
                open_checks = [
                    q for q in self.bb.frontier.values()
                    if q.status == "open" and str(q.origin).startswith("falsify:")
                ]
            if (self.cfg.falsify and not self.cfg.demo and not self.cfg.sample
                    and not self._falsify_grace_used and open_checks):
                self._falsify_grace_used = True
                self._falsify_grace_pending = True
                self.bb.write_event("falsify_grace", {
                    "cycle": cyc, "open_checks": [q.id for q in open_checks],
                })
                self._emit(
                    "falsify_grace",
                    f"Cycle limit reached; one final falsification cycle for "
                    f"{_count(len(open_checks), 'open adversarial check')}",
                )
            return
        if limit and stalled >= limit:
            self.stop(f"no new source data in {_count(stalled, 'cycle')}")
            return
        if limit and stalled:
            self._emit("idle", f"No new source data · automatic stop after {_count(limit - stalled, 'more cycle')}")
        if outcome and cyc % max(1, self.cfg.induce_every) == 0:
            self._learn()

    def _run_batch(self, cyc: int) -> tuple[int, int] | None:
        # 1. steering, drained at the turn boundary
        self._serve_asks()
        if self._stop.is_set():
            return
        pending = self.steering.drain_pending()   # logged as directive_applied
        for d in pending:
            self._emit("steer_applied", d.render())
        focus = self.steering.focus()
        if focus:
            n = self.bb.reprioritise(focus.text)
            self._emit(
                "focus",
                f"{focus.text}  ·  " + (_count(n, "question") + " boosted" if n else "pinned for planning"),
            )
        steering_block = self.steering.prompt_block(pending)

        # 2. plan
        budget_note = (
            f"Using a {PLANS[self.cfg.provider]}. Keep jobs concise." if self.cfg.provider in PLANS else
            f"You have ${self.budget.remaining:.2f} of ${self.cfg.budget_usd:.2f} left. "
            f"Keep jobs tight."
        )
        try:
            with self.budget.stage("plan", f"plan cycle {cyc}"):
                jobs, rationale, new_qs, retire = self.orch.plan(
                    self.bb, steering_block, self.cfg.jobs_per_cycle, budget_note
                )
        except RunStop:
            raise
        except Exception as exc:  # noqa: BLE001
            self._emit("error", f"planner failed: {type(exc).__name__}: {exc}")
            jobs, rationale, new_qs, retire = [], "", [], []
            self._stop.wait(2)

        if self._stop.is_set():
            return
        if rationale:
            self._emit("plan", rationale, data={"jobs": len(jobs)})
        if new_qs:
            opened = self.bb.seed_questions(new_qs, origin=f"planner:c{cyc}")
            if opened:
                self._emit("questions", f"+{len(opened)} question(s) opened")
        for qid in retire:
            q = self.bb.frontier.get(qid)
            # The planner may retire ordinary questions, never an adversarial
            # falsification check (otherwise an untested claim could look passed).
            if q and str(q.origin).startswith("falsify:"):
                continue
            self.bb.close_question(qid, "retired by planner")

        if not jobs:
            # A cheap model will sometimes return a plan we cannot parse. The loop
            # must still make progress, so build jobs directly from the frontier
            # with no model involved. Without this the run can stall forever on a
            # planner that keeps emitting the wrong JSON shape.
            self._planner_misses += 1
            jobs = self._jobs_from_frontier(self.cfg.jobs_per_cycle)
            if jobs:
                self._emit(
                    "fallback",
                    f"planner returned no usable jobs ({self._planner_misses}x); "
                    f"dispatching {len(jobs)} job(s) straight from the frontier",
                )
            else:
                self._emit("idle", "planner produced nothing and the frontier is empty; widening")
                self.bb.seed_questions(
                    [
                        f"What are the highest-evidence protein targets for '{self.goal}'?",
                        f"What adjacent mechanism to '{self.goal}' is under-explored?",
                        f"What has failed clinically for '{self.goal}', and why?",
                    ],
                    origin="widen",
                )
                self._stop.wait(1.0)
                return
        else:
            self._planner_misses = 0

        # Reserve slots for the falsification backlog. The planner is told to
        # assign redteam jobs, but the loop does not trust it to do so: a
        # missed challenge would quietly turn into a passed falsification.
        self._inject_falsification(jobs)

        # Only explicitly assigned work may resolve a question.
        for job in jobs:
            if job.question_id and not self.bb.claim_question(job.question_id):
                job.question_id = ""

        # 3. budget: never start work that would leave no room for a checked answer
        jobs = self._fit_jobs(jobs)
        if not jobs:
            return

        # 4. run in parallel
        with self._lock:
            self._phase = "working"
            self.queued.update((job.id, job) for job in jobs)
        self._emit("dispatch", f"{_count(len(jobs), 'job')}  ·  "
                   f"{_count(min(len(jobs), self.cfg.max_workers), 'worker')} assigned")
        produced: list = []
        with ThreadPoolExecutor(max_workers=self.cfg.max_workers) as pool:
            futures = {pool.submit(self._execute_job, job): job for job in jobs}

            for fut in as_completed(futures):
                job = futures[fut]
                try:
                    arts = fut.result()
                except RunStop as exc:
                    # _execute_job already stopped dispatch before releasing this worker.
                    job.status = "cancelled" if isinstance(exc, CallCancelled) else "failed"
                    job.note = str(exc)
                    arts = []
                except Exception as exc:  # noqa: BLE001
                    job.status = "failed"
                    job.note = f"{type(exc).__name__}: {exc}"
                    arts = []
                if job.status == "running":
                    job.status = "done"
                with self._lock:
                    self.history.append(job)
                    del self.history[:-100]
                self.bb.write_event("job_end", {"cycle": cyc, "id": job.id, "role": job.role,
                                               "question": job.question_id, "status": job.status,
                                               "steps": job.steps, "artifacts": job.artifacts,
                                               "budget": self.budget.snapshot()})
                if job.status == "cancelled":
                    self.bb.jobs_cancelled += 1
                    self._emit("job_cancelled", job.note, job=job)
                elif job.status == "failed":
                    self.bb.jobs_failed += 1
                    if job.question_id:
                        self.bb.release_question(job.question_id)
                    self._emit("job_fail", job.note, job=job)
                else:
                    self.bb.jobs_done += 1
                    produced.extend(arts)
                    result = job.note if job.note and not arts else _count(len(arts), "artifact")
                    self._emit("job_done", f"{result}  ·  {_count(job.steps, 'tool call')}  ·  "
                               f"{job.elapsed:.1f}s", job=job)

        # 5. critic gates everything
        self._phase = "reviewing"
        admitted_ids = set()
        for art in produced:
            if self._stop.is_set():
                break
            try:
                with self.budget.stage("review", f"check artifact {art.id}"):
                    verdict, score, reason = self.critic.judge(art, self.bb)
            except RunStop as exc:
                self._handle_stop(exc)
                break
            except Exception as exc:  # noqa: BLE001
                verdict, score, reason = "defer", 0.2, f"critic error: {exc}"
            self.bb.set_verdict(art.id, verdict, reason, score)
            if verdict == "admit":
                admitted_ids.add(art.id)
            self._emit(
                "verdict",
                f"{art.id} {verdict} ({score:.2f}) — {reason}",
                data={"verdict": verdict, "artifact": art.id, "title": art.title,
                      "score": score, "reason": reason},
            )

        # 5. frontier bookkeeping
        for job in jobs:
            if not job.question_id:
                continue
            q = self.bb.frontier.get(job.question_id)
            is_falsify = bool(q and str(q.origin).startswith("falsify:"))
            if is_falsify:
                # A falsification question closes only after the critic has
                # reviewed real redteam output: at least one admitted challenge,
                # or a structured no-counter-evidence verdict after tool calls.
                # Failed, cancelled, tool-less or malformed jobs release the
                # question for a later retry and never count as a pass.
                if job.status == "done":
                    admitted_here = [self.bb.get_artifact(aid) for aid in job.artifacts]
                    challenge_ids = []
                    for a in admitted_here:
                        if not a or a.verdict != "admit":
                            continue
                        stance = str(a.data.get("stance") or (
                            "opposes" if str(a.provenance.agent).lower() == "redteam"
                            else "supports"
                        )).lower()
                        if stance in ("opposes", "qualifies"):
                            challenge_ids.append(a.id)
                    if challenge_ids:
                        self.bb.close_question(job.question_id, f"challenged by {job.id}")
                        self.bb.write_event("falsification_challenge", {
                            "question": job.question_id, "target": job.target_artifact,
                            "job": job.id, "artifacts": challenge_ids,
                        })
                        self._emit(
                            "falsify_challenge",
                            f"Counter-evidence admitted against {job.target_artifact} "
                            f"({len(challenge_ids)} claim(s))",
                            job=job,
                        )
                    elif job.redteam_cleared:
                        self.bb.close_question(job.question_id,
                                               f"no admitted counter-evidence ({job.id})")
                        self.bb.write_event("falsification_clear", {
                            "question": job.question_id, "target": job.target_artifact,
                            "job": job.id, "note": job.note,
                        })
                        self._emit(
                            "falsify_clear",
                            f"Survived falsification pass: {job.target_artifact} — {job.note}",
                            job=job,
                        )
                    else:
                        self.bb.release_question(job.question_id)
                        self.bb.write_event("falsification_invalid", {
                            "question": job.question_id, "target": job.target_artifact,
                            "job": job.id, "note": job.note,
                        })
                        self._emit(
                            "falsify_invalid",
                            f"Invalid falsification check for {job.target_artifact} "
                            f"(question reopened): {job.note}",
                            job=job,
                        )
                else:
                    self.bb.release_question(job.question_id)
                continue
            if job.status == "done" and admitted_ids.intersection(job.artifacts):
                self.bb.close_question(job.question_id, f"answered by {job.id}")
            else:
                self.bb.release_question(job.question_id)

        # 6. queue adversarial checks for admitted claims that lack one
        if not self._stop.is_set():
            self._queue_falsification(cyc)

        return len(produced), len(admitted_ids)

    def _fit_jobs(self, jobs: list) -> list:
        """Trim a planned batch to the job cap and to what the budget can pay for,
        keeping room for the running work and one checked final answer."""
        def drop(rest):
            for job in rest:
                if job.question_id:
                    self.bb.release_question(job.question_id)

        if self.cfg.max_jobs:
            room = self.cfg.max_jobs - self.jobs_started
            if room <= 0:
                drop(jobs)
                self.stop(f"job cap of {self.cfg.max_jobs} reached")
                return []
            if len(jobs) > room:
                self._emit("budget", f"job cap: running {room} of {len(jobs)} planned jobs")
                drop(jobs[room:])
                jobs = jobs[:room]
        st = self.budget.snapshot()["stages"]
        done = max(1, self.bb.jobs_done + self.bb.jobs_failed)
        per_job = ((st.get("work", {}).get("calls", 0) + st.get("review", {}).get("calls", 0)) / done
                   if self.bb.jobs_done + self.bb.jobs_failed else self.cfg.max_job_steps + 2)
        conclude = st.get("conclude", {}).get("calls", 0)
        fit = self.budget.afford(len(jobs), per_job_calls=per_job, final_calls=max(3, conclude))
        if fit < len(jobs):
            drop(jobs[fit:])
            if fit == 0:
                self.stop("stopped early to keep room for one checked final answer")
                return []
            self._emit("budget", f"budget: running {fit} of {len(jobs)} planned jobs, "
                       f"keeping room for the final answer (about {per_job:.0f} calls a job)")
            jobs = jobs[:fit]
        self.jobs_started += len(jobs)
        return jobs

    def _learn(self) -> None:
        self._phase = "learning"
        try:
            with self.budget.stage("induce", "learn reusable skills from recent jobs"):
                skills = self.inducer.induce(self.history, self.bb)
        except RunStop as exc:
            self._handle_stop(exc)
            return
        except Exception as exc:  # noqa: BLE001
            self._emit("error", f"induction failed: {exc}")
            skills = []
        for s in skills:
            self._emit("skill", f"{s.get('name')}: when {s.get('condition')} → {s.get('action')}")
        if self.inducer.proposed and not skills:
            self._emit(
                "skill_none",
                f"induction proposed {self.inducer.proposed} skill(s) so far, "
                f"{self.inducer.rejected} rejected by review",
            )
    # ---------------------------------------------------- falsification

    @staticmethod
    def _falsification_question(art) -> str:
        title = " ".join(str(art.title or "").split())[:150]
        summary = " ".join(str(art.data.get("summary") or "").split())[:320]
        return (
            f"Try to refute admitted claim {art.id}: \"{title}\". Claim: {summary} "
            "Search for terminated or failed trials, regulatory safety warnings, contradictory "
            "genetic or expression evidence, or chemical/structural liabilities. Submit a "
            "finding only if a tool result materially contradicts or qualifies the claim; "
            "otherwise return no findings and state which sources you checked."
        )

    def _queue_falsification(self, cyc: int) -> list:
        """Queue adversarial checks for admitted support claims lacking one."""
        if not self.cfg.falsify or self.cfg.demo or self.cfg.sample:
            return []
        with self.bb._lock:
            existing = set()
            for q in self.bb.frontier.values():
                if not str(q.origin).startswith("falsify:"):
                    continue
                if q.status == "closed" and not (
                    str(q.closed_reason).startswith("no admitted counter-evidence")
                    or str(q.closed_reason).startswith("challenged by")
                ):
                    continue
                existing.add(str(q.origin).split(":", 1)[1])
        queued = []
        for art in self.bb.admitted():
            if len(queued) >= max(0, self.cfg.max_challenges_per_cycle):
                break
            if art.kind != "finding" or art.id in existing:
                continue
            if str(art.data.get("stance") or "supports") != "supports":
                continue
            made = self.bb.seed_questions(
                [self._falsification_question(art)], origin=f"falsify:{art.id}"
            )
            for q in made:
                q.priority = max(q.priority, 5.0)
                existing.add(art.id)
                queued.append((q, art))
        if queued:
            self._emit(
                "falsify_queued",
                f"{_count(len(queued), 'adversarial check')} queued "
                f"({', '.join(a.id for _, a in queued)})",
                data={"targets": [a.id for _, a in queued], "cycle": cyc},
            )
        return queued

    def _inject_falsification(self, jobs: list[Job]) -> None:
        """Guarantee open falsification questions get a redteam job this cycle."""
        if not self.cfg.falsify or self.cfg.demo or self.cfg.sample:
            return
        with self.bb._lock:
            questions = {q.id: q for q in self.bb.frontier.values()}
        # If the planner assigned a falsification question to another role,
        # normalise the job: the claim context and target id must not be lost.
        for job in jobs:
            q = questions.get(job.question_id)
            if q and str(q.origin).startswith("falsify:"):
                job.role = "redteam"
                job.target_artifact = str(q.origin).split(":", 1)[1]
                job.objective = q.text
                job.success = ("admit grounded counter-evidence, or return no challenge "
                               "after checking the relevant sources")
        covered = {j.question_id for j in jobs if j.question_id}
        cap = max(0, self.cfg.max_challenges_per_cycle)
        opens = [q for q in self.bb.open_questions()
                 if str(q.origin).startswith("falsify:") and q.id not in covered]
        for q in opens[:cap]:
            new_job = Job(
                role="redteam",
                objective=q.text,
                success=("admit grounded counter-evidence, or return no challenge "
                         "after checking the relevant sources"),
                question_id=q.id,
                target_artifact=str(q.origin).split(":", 1)[1],
            )
            if len(jobs) < self.cfg.jobs_per_cycle:
                jobs.append(new_job)
            else:
                # Displace an unassigned planner job if possible; otherwise
                # exceed the nominal batch rather than drop the check.
                idx = next((i for i in range(len(jobs) - 1, -1, -1)
                            if not jobs[i].question_id), None)
                if idx is not None:
                    jobs[idx] = new_job
                else:
                    jobs.append(new_job)

    # ------------------------------------------------------------------

    # Keyword → role routing for the model-free fallback path. Crude on
    # purpose: it only has to be better than making no progress.
    _ROLE_HINTS: tuple[tuple[str, tuple[str, ...]], ...] = (
        ("redteam", ("try to refute", "falsif", "counter-evidence", "contradict")),
        ("clinical", ("trial", "phase", "clinical", "endpoint", "enrol", "fda", "approved")),
        ("structure", ("structure", "pdb", "alphafold", "pocket", "crystal", "fold", "binding site")),
        ("chem", ("compound", "molecule", "smiles", "ic50", "ki ", "potency", "chembl",
                  "ligand", "inhibitor", "admet", "logp", "scaffold", "analogue")),
        ("target", ("target", "gene", "protein", "tractab", "druggab", "expression",
                    "association", "uniprot", "knockout", "pathway")),
        ("literature", ("paper", "literature", "publish", "review", "evidence", "preprint")),
    )

    def _role_for(self, text: str) -> str:
        """Score every role and take the best, rather than first-match-wins.

        First-match-wins sent "which protein targets have the strongest
        evidence" to chem, because 'molecule' in 'small-molecule' matched
        before 'target' was ever considered.
        """
        low = text.lower()
        best, best_score = "literature", 0
        for role, keys in self._ROLE_HINTS:
            score = sum(1 for k in keys if k in low)
            if score > best_score:
                best, best_score = role, score
        return best

    def _jobs_from_frontier(self, n: int) -> list[Job]:
        """Deterministic job construction. No model call, so it cannot fail."""
        opens = self.bb.open_questions()
        focus = self.steering.focus()
        jobs: list[Job] = []
        for q in opens[:n]:
            if str(q.origin).startswith("falsify:"):
                jobs.append(
                    Job(
                        role="redteam",
                        objective=q.text,
                        success="admit grounded counter-evidence, or return no challenge",
                        question_id=q.id,
                        target_artifact=str(q.origin).split(":", 1)[1],
                    )
                )
                continue
            objective = q.text
            if focus and focus.text.lower() not in objective.lower():
                objective = f"{objective} (bias toward {focus.text})"
            jobs.append(
                Job(
                    role=self._role_for(q.text),
                    objective=objective,
                    success="a finding with a source from a tool result",
                    question_id=q.id,
                )
            )
        return jobs

    def _execute_job(self, job: Job):
        # Start the clock when the executor actually gives the job a worker.
        with self._lock:
            self.queued.pop(job.id)
            if self._stop.is_set():
                job.status, job.note = "cancelled", "stopped before dispatch"
                return []
            job.status = "running"
            job.started = time.time()
            self.active[job.id] = job
        try:
            self._emit("job_start", job.objective, job=job)
            with self.budget.stage("work", f"{job.role} job {job.id}: {' '.join(job.objective.split())[:80]}"):
                return self._run_job(job)
        except RunStop as exc:
            self._handle_stop(exc)
            raise
        finally:
            with self._lock:
                job.ended = time.time()
                self.active.pop(job.id)

    def _run_job(self, job: Job):
        def on_event(j: Job, kind: str, text: str) -> None:
            self._emit(f"job_{kind}", text, job=j)

        return self.worker.run(job, self.bb, on_event=on_event, stopped=self._stop.is_set)

    def _serve_asks(self) -> None:
        for d in self.steering.drain_asks():
            try:
                with self.budget.stage("ask", "answer an operator question"):
                    ans = self.orch.answer(self.bb, d.text)
            except RunStop:
                raise
            except Exception as exc:  # noqa: BLE001
                ans = f"(could not answer: {exc})"
            self._emit("ask_answer", ans, data={"question": d.text})
