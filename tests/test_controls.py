"""Offline checks for cycle boundaries and the worker counts in the console."""

import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock

from mycelia.agents import Job
from mycelia.config import Config
from mycelia.llm import BudgetExhausted, Completion, ToolCall
from mycelia.loop import Harness


class ControlTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.events = []
        config = Config(run_dir=Path(temp.name), demo=True, max_cycles=1, max_workers=1)
        self.h = Harness("Inspect sample records", config, on_event=self.events.append)
        self.addCleanup(self.shutdown)
        self.h.orch.seed = Mock(return_value=[])
        self.h.orch.plan = Mock(side_effect=self.plan)
        self.h.client.complete = Mock(return_value=Completion(text="{}"))

    def shutdown(self):
        self.h.stop()
        self.h.join(3)
        self.h.bb.close()

    def plan(self, board, *args):
        jobs = [Job("literature", q.text, question_id=q.id) for q in board.open_questions()]
        return jobs or [Job("literature", "Check sample")], "", [], []

    def wait_paused(self, cycle):
        h = self.h
        with h._gate:
            self.assertTrue(h._gate.wait_for(
                lambda: h.snapshot()["phase"] == "paused" and h.bb.cycle == cycle, timeout=3
            ), h.snapshot())

    def finish(self):
        self.h.join(3)
        self.assertFalse(self.h.running)
        self.assertFalse(self.h.failed, self.h.stop_reason)
        snap = self.h.snapshot()
        self.assertEqual(snap["phase"], "finished")
        self.assertEqual(snap["queued"], [])
        self.assertEqual(snap["active"], [])
        self.assertFalse(self.h.next_cycle())
        return snap["board"]

    def test_step_grants_one_cycle_and_resume_reaches_limit(self):
        h = self.h
        h.cfg.max_cycles = 3
        h.cfg.induce_every = 10
        self.assertFalse(h.next_cycle())
        h.start(step=True)
        self.wait_paused(1)
        h.steering.push("steer", "Check sample B first")
        with h._gate:  # Keep the loop from consuming the grant between these two calls.
            self.assertTrue(h.next_cycle())
            self.assertFalse(h.next_cycle())
        self.wait_paused(2)
        self.assertEqual(h.orch.plan.call_count, 2)
        self.assertIn("Check sample B first", h.orch.plan.call_args.args[1])
        h.resume()
        self.assertEqual(self.finish()["jobs_done"], 3)
        self.assertEqual(h.stop_reason, "cycle limit reached")
        self.assertEqual(h.orch.plan.call_count, 3)
        self.assertNotIn("Check sample B first", h.orch.plan.call_args.args[1])

    def test_stop_before_start_saves_report_without_calling_planner(self):
        h = self.h
        h.stop("cancelled before startup")
        h.start()
        self.assertEqual(self.finish()["cycle"], 0)
        h.orch.seed.assert_not_called()
        h.orch.plan.assert_not_called()
        self.assertIn("cancelled before startup", h.report_path.read_text(encoding="utf-8"))

    def test_cycle_limit_finishes_step_mode_without_an_extra_grant(self):
        self.h.start(step=True)
        self.assertEqual(self.finish()["jobs_done"], 1)
        self.assertEqual(self.h.stop_reason, "cycle limit reached")

    def test_progress_is_saved_automatically_and_replaced_at_shutdown(self):
        h = self.h
        h.cfg.max_cycles = 2
        h.start(step=True)
        self.wait_paused(1)
        path = h.run_dir / "report.md"
        progress = path.read_text(encoding="utf-8")
        self.assertIn("in progress", progress)
        self.assertIn("Cycles: 1", progress)
        h.resume()
        self.finish()
        final = path.read_text(encoding="utf-8")
        self.assertIn("Cycles: 2", final)
        self.assertIn("cycle limit reached", final)
        self.assertNotIn("in progress", final)

    def test_automatic_reports_are_rate_limited_and_retry_on_final_save(self):
        h = self.h
        h.cfg.max_cycles = 4
        h.cfg.induce_every = 10
        save = h.bb.write_report

        def fail_snapshot(**kwargs):
            if kwargs["reason"] == "in progress":
                raise OSError("no space")
            return save(**kwargs)

        h.bb.write_report = Mock(side_effect=fail_snapshot)
        h.start()
        self.finish()
        self.assertEqual(h.bb.write_report.call_count, 2)
        self.assertTrue(h.report_path.exists())
        self.assertTrue(any(e.kind == "error" and "no space" in e.text for e in self.events))
        self.assertEqual(h.bb.write_report.call_args.kwargs["reason"], "cycle limit reached")

    def block_first_call(self):
        entered, release = threading.Event(), threading.Event()
        self.addCleanup(release.set)

        def complete(*args, **kwargs):
            entered.set()
            if not release.wait(3):
                raise TimeoutError("Test did not release the worker")
            return Completion(tool_calls=[ToolCall("sample_literature", {})])

        self.h.client.complete.side_effect = complete
        self.h.start()
        self.assertTrue(entered.wait(3))
        return release

    def test_pause_at_boundary_and_stop_wakes_waiter(self):
        h = self.h
        h.cfg.max_cycles = 2
        h.cfg.cycle_pause = 60
        release = self.block_first_call()
        h.pause()
        self.assertEqual(h.snapshot()["phase"], "working")
        self.assertFalse(h.next_cycle())
        h.client.complete.side_effect = None
        release.set()
        self.wait_paused(1)
        h.stop("finished inspection")
        self.assertEqual(self.finish()["cycle"], 1)
        self.assertIn("finished inspection", h.report_path.read_text(encoding="utf-8"))

    def test_stop_skips_queued_jobs_and_releases_claims(self):
        h = self.h
        h.orch.seed.return_value = ["A", "B", "C"]
        h.registry.call = Mock()
        release = self.block_first_call()
        snap = h.snapshot()
        self.assertEqual([j["objective"] for j in snap["active"]], ["A"])
        self.assertEqual([j["objective"] for j in snap["queued"]], ["B", "C"])
        self.assertTrue(all(j["elapsed"] == 0 for j in snap["queued"]))
        h.stop("user cancelled")
        release.set()
        board = self.finish()
        self.assertEqual(board["jobs_cancelled"], 3)
        self.assertEqual(board["jobs_failed"], 0)
        self.assertEqual(board["jobs_done"], 0)
        self.assertEqual(board["frontier_open"], 3)
        self.assertEqual(h.client.complete.call_count, 1)
        h.registry.call.assert_not_called()
        self.assertEqual([e.job.objective for e in self.events if e.kind == "job_start"], ["A"])
        self.assertEqual([e.kind for e in self.events].count("job_cancelled"), 3)
        log = (h.run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(json.loads(log[-1])["reason"], "user cancelled")

    def test_budget_stop_precedes_next_worker_dispatch(self):
        h = self.h
        h.orch.seed.return_value = ["A", "B"]
        h.client.complete.side_effect = BudgetExhausted("simulation budget exhausted")
        h.start()
        board = self.finish()
        self.assertEqual(h.client.complete.call_count, 1)
        self.assertEqual(h.stop_reason, "simulation budget exhausted")
        self.assertEqual(board["jobs_failed"], 1)
        self.assertEqual(board["jobs_cancelled"], 1)
        self.assertEqual(board["frontier_open"], 2)
