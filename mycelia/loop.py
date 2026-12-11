"""The perpetual loop.

Runs on a background thread so the UI thread stays responsive and can accept
steering at any moment. One cycle:

    drain steering  ->  plan N independent jobs  ->  run them in parallel
    ->  critic gates every artifact  ->  update the frontier
    ->  (periodically) induce and review skills  ->  repeat

There is no terminating condition. Drug discovery has no "done" state, so the
loop has none either. It stops when you stop it, when the budget runs out, or
when the frontier is empty and the planner cannot think of anything to open —
and even then it widens rather than exits.
"""

from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

from .agents import Critic, Inducer, Job, Orchestrator, Worker
from .blackboard import Blackboard
from .config import Config
from .llm import Budget, BudgetExhausted, ModelClient
from .steering import SteeringQueue
from .tools import ToolRegistry, build_registry


@dataclass
class Event:
    kind: str
    text: str = ""
    job: Job | None = None
    data: dict | None = None
    at: float = 0.0


class Harness:
    def __init__(
        self,
        goal: str,
        cfg: Config,
        *,
        on_event=None,
        registry: ToolRegistry | None = None,
        allow_code_exec: bool = False,
    ) -> None:
        self.cfg = cfg
        self.goal = goal
        self._emit_cb = on_event

        stamp = time.strftime("%Y%m%d-%H%M%S")
        self.run_dir = Path(cfg.run_dir) / stamp
        self.bb = Blackboard(goal, self.run_dir)
        self.steering = SteeringQueue()
        self.budget = Budget(cfg)
        self.client = ModelClient(cfg, self.budget)
        self.registry = registry or build_registry(
            allow_code_exec=allow_code_exec,
            http_cache=cfg.http_cache,
            workdir=self.run_dir / "scratch",
        )

        self.orch = Orchestrator(self.client, cfg)
        self.worker = Worker(self.client, cfg, self.registry)
        self.critic = Critic(self.client, cfg)
        self.inducer = Inducer(self.client, cfg)

        self._stop = threading.Event()
        self._pause = threading.Event()
        self._thread: threading.Thread | None = None
        self.active: dict[str, Job] = {}
        self.history: list[Job] = []
        self.stop_reason = ""
        self._lock = threading.RLock()
        self._planner_misses = 0

    # ---------------------------------------------------------------- api

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._main, name="mycelia-loop", daemon=True)
        self._thread.start()

    def stop(self, reason: str = "operator stopped the run") -> None:
        self.stop_reason = self.stop_reason or reason
        self._stop.set()

    def pause(self) -> None:
        self._pause.set()

    def resume(self) -> None:
        self._pause.clear()

    @property
    def running(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    @property
    def paused(self) -> bool:
        return self._pause.is_set()

    def join(self, timeout: float | None = None) -> None:
        if self._thread:
            self._thread.join(timeout)

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "cycle": self.bb.cycle,
                "active": [
                    {"id": j.id, "role": j.role, "objective": j.objective, "steps": j.steps}
                    for j in self.active.values()
                ],
                "budget": self.budget.snapshot(),
                "board": self.bb.stats(),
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
            self._emit("boot", f"seeding frontier from goal")
            seeds = self.orch.seed(self.goal)
            self.bb.seed_questions(seeds, origin="seed")
            self._emit("seeded", f"{len(seeds)} opening questions", data={"questions": seeds})

            while not self._stop.is_set():
                if self._pause.is_set():
                    time.sleep(0.25)
                    continue
                try:
                    self.budget.check()
                except BudgetExhausted as exc:
                    self.stop(str(exc))
                    break
                self._cycle()
                if self.cfg.cycle_pause:
                    time.sleep(self.cfg.cycle_pause)

        except BudgetExhausted as exc:
            self.stop(str(exc))
        except Exception as exc:  # noqa: BLE001
            self.stop(f"loop crashed: {type(exc).__name__}: {exc}")
            self._emit("error", f"{type(exc).__name__}: {exc}")
        finally:
            try:
                path = self.bb.write_report()
                self._emit("report", str(path))
            except Exception:
                pass
            self.bb.write_event("run_stop", {"reason": self.stop_reason})
            self.bb.close()
            self._emit("stopped", self.stop_reason or "stopped")

    # --------------------------------------------------------------- cycle

    def _cycle(self) -> None:
        self.bb.cycle += 1
        cyc = self.bb.cycle
        self._emit("cycle", f"cycle {cyc}")

        # 1. steering, drained at the turn boundary
        self._serve_asks()
        pending = self.steering.drain_pending()
        for d in pending:
            self._emit("steer_applied", d.render())
        focus = self.steering.focus()
        if focus:
            n = self.bb.reprioritise(focus.text)
            self._emit(
                "focus",
                f"'{focus.text}' — {n} open question(s) matched and boosted"
                + ("" if n else "; none matched yet, so new work will be steered instead"),
            )
        steering_block = self.steering.prompt_block(pending)

        # 2. plan
        budget_note = (
            f"You have ${self.budget.remaining:.2f} of ${self.cfg.budget_usd:.2f} left. "
            f"Keep jobs tight."
        )
        try:
            jobs, rationale, new_qs, retire = self.orch.plan(
                self.bb, steering_block, self.cfg.jobs_per_cycle, budget_note
            )
        except BudgetExhausted:
            raise
        except Exception as exc:  # noqa: BLE001
            self._emit("error", f"planner failed: {type(exc).__name__}: {exc}")
            time.sleep(2.0)
            return

        if rationale:
            self._emit("plan", rationale, data={"jobs": len(jobs)})
        if new_qs:
            opened = self.bb.seed_questions(new_qs, origin=f"planner:c{cyc}")
            if opened:
                self._emit("questions", f"+{len(opened)} question(s) opened")
        for qid in retire:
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
                time.sleep(1.0)
                return
        else:
            self._planner_misses = 0

        # Attach jobs to open questions so the frontier actually drains.
        # Fallback jobs already carry a question id; mark those claimed in place
        # and only draw fresh questions for the rest.
        with self._lock:
            for job in jobs:
                if job.question_id:
                    q = self.bb.frontier.get(job.question_id)
                    if q and q.status == "open":
                        q.status = "claimed"
        unattached = [j for j in jobs if not j.question_id]
        for job, q in zip(unattached, self.bb.claim_questions(len(unattached))):
            job.question_id = q.id

        # 3. run in parallel
        self._emit("dispatch", f"{len(jobs)} job(s) on {self.cfg.max_workers} workers")
        produced: list = []
        with ThreadPoolExecutor(max_workers=self.cfg.max_workers) as pool:
            futures = {}
            for job in jobs:
                job.status = "running"
                job.started = time.time()
                with self._lock:
                    self.active[job.id] = job
                self._emit("job_start", job.objective, job=job)
                futures[pool.submit(self._run_job, job)] = job

            for fut in as_completed(futures):
                job = futures[fut]
                try:
                    arts = fut.result()
                except BudgetExhausted as exc:
                    job.status = "failed"
                    job.note = "budget exhausted"
                    self.stop(str(exc))
                    arts = []
                except Exception as exc:  # noqa: BLE001
                    job.status = "failed"
                    job.note = f"{type(exc).__name__}: {exc}"
                    arts = []
                job.ended = time.time()
                with self._lock:
                    self.active.pop(job.id, None)
                    self.history.append(job)
                if job.status == "failed":
                    self.bb.jobs_failed += 1
                    if job.question_id:
                        self.bb.release_question(job.question_id)
                    self._emit("job_fail", job.note, job=job)
                else:
                    job.status = "done"
                    self.bb.jobs_done += 1
                    produced.extend(arts)
                    self._emit(
                        "job_done",
                        f"{len(arts)} artifact(s) in {job.elapsed:.1f}s, {job.steps} tool call(s)",
                        job=job,
                    )

        # 4. critic gates everything
        admitted = 0
        for art in produced:
            if self._stop.is_set():
                break
            try:
                verdict, score, reason = self.critic.judge(art, self.bb)
            except BudgetExhausted as exc:
                self.stop(str(exc))
                break
            except Exception as exc:  # noqa: BLE001
                verdict, score, reason = "defer", 0.2, f"critic error: {exc}"
            self.bb.set_verdict(art.id, verdict, reason, score)
            admitted += verdict == "admit"
            self._emit(
                "verdict",
                f"{art.id} {verdict} ({score:.2f}) — {reason}",
                data={"verdict": verdict, "artifact": art.id},
            )

        # 5. frontier bookkeeping
        for job in jobs:
            if not job.question_id:
                continue
            if job.status == "done" and job.artifacts:
                self.bb.close_question(job.question_id, f"answered by {job.id}")
            else:
                self.bb.release_question(job.question_id)

        self._emit(
            "cycle_done",
            f"cycle {cyc}: {len(produced)} artifact(s), {admitted} admitted, "
            f"${self.budget.spent:.3f} spent, {self.bb.open_count()} question(s) open",
        )

        # 6. skill induction
        if cyc % max(1, self.cfg.induce_every) == 0:
            try:
                skills = self.inducer.induce(self.history, self.bb)
            except BudgetExhausted as exc:
                self.stop(str(exc))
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

    # ------------------------------------------------------------------

    # Keyword → role routing for the model-free fallback path. Crude on
    # purpose: it only has to be better than making no progress.
    _ROLE_HINTS: tuple[tuple[str, tuple[str, ...]], ...] = (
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
        with self._lock:
            opens = [q for q in self.bb.frontier.values() if q.status == "open"]
        opens.sort(key=lambda q: (-q.priority, q.opened))
        focus = self.steering.focus()
        jobs: list[Job] = []
        for q in opens[:n]:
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

    def _run_job(self, job: Job):
        def on_event(j: Job, kind: str, text: str) -> None:
            self._emit(f"job_{kind}", text, job=j)

        return self.worker.run(job, self.bb, on_event=on_event)

    def _serve_asks(self) -> None:
        for d in self.steering.drain_asks():
            try:
                ans = self.orch.answer(self.bb, d.text)
            except Exception as exc:  # noqa: BLE001
                ans = f"(could not answer: {exc})"
            self._emit("ask_answer", ans, data={"question": d.text})
