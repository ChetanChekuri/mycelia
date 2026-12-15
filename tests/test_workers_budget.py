"""Worker slider, job cap and one shared budget ledger."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mycelia import workers
from mycelia.config import Config
from mycelia.llm import Budget


class WorkersTest(unittest.TestCase):
    def test_range_follows_provider_and_machine(self):
        self.assertEqual(workers.worker_range("codex", cpu=8), (1, 2))
        self.assertEqual(workers.worker_range("openai", cpu=8), (1, 6))
        self.assertEqual(workers.worker_range("openai", cpu=1), (1, 2))
        self.assertEqual(workers.worker_range("ollama", cpu=16), (1, 1))

    def test_resolve(self):
        self.assertEqual(workers.resolve("solo", "openai", 6, cpu=8)[:2], (1, 1))
        self.assertEqual(workers.resolve("0", "openai", 6, cpu=8)[:2], (1, 1))
        self.assertEqual(workers.resolve("auto", "openai", 4, cpu=8)[:2], (4, 4))
        self.assertEqual(workers.resolve("auto", "codex", 6, cpu=8)[:2], (2, 6))
        n, _, note = workers.resolve("9", "codex", 6, cpu=8)
        self.assertEqual(n, 2)
        self.assertIn("allows 1 to 2", note)
        with self.assertRaises(ValueError):
            workers.parse("lots")
        with self.assertRaises(ValueError):
            workers.parse("-1")

    def test_config_resolves_but_keeps_explicit_workers(self):
        cfg = Config.load(provider="mock", workers="solo")
        self.assertEqual((cfg.max_workers, cfg.jobs_per_cycle), (1, 1))
        cfg = Config.load(provider="mock", max_workers=3, jobs_per_cycle=3)
        self.assertEqual(cfg.max_workers, 3)


class LedgerTest(unittest.TestCase):
    def cfg(self, **kw):
        return Config.load(provider="mock", **kw)

    def test_calls_are_booked_to_stages_with_reasons(self):
        b = Budget(self.cfg())
        seen = []
        b.on_call = seen.append
        with b.stage("plan", "plan cycle 1"):
            b.record(100, 20)
            b.record_tool("pubmed_search")
        b.record(5, 5)
        snap = b.snapshot()
        self.assertEqual(snap["stages"]["plan"], {"calls": 1, "tokens_in": 100, "tokens_out": 20, "tool_calls": 1})
        self.assertEqual(snap["stages"]["other"]["calls"], 1)
        self.assertEqual(seen[0], {"stage": "plan", "reason": "plan cycle 1", "tokens_in": 100, "tokens_out": 20})
        self.assertEqual((snap["calls"], snap["tool_calls"]), (2, 1))

    def test_ledger_survives_resume(self):
        b = Budget(self.cfg())
        with b.stage("work", "job"):
            b.record(10, 10)
        snap = json.loads(json.dumps(b.snapshot()))
        b2 = Budget(self.cfg())
        b2.restore(snap)
        self.assertEqual(b2.snapshot()["stages"]["work"]["calls"], 1)
        self.assertGreaterEqual(b2.seconds, snap["seconds"])

    def test_afford_keeps_room_for_the_final_answer(self):
        b = Budget(self.cfg(max_calls=20))
        for _ in range(10):
            b.record(100, 10)
        # 10 calls left; 3 reserved for the answer; 3 calls a job: 2 jobs fit
        self.assertEqual(b.afford(5, per_job_calls=3, final_calls=3), 2)
        for _ in range(6):
            b.record(100, 10)
        self.assertEqual(b.afford(5, per_job_calls=3, final_calls=3), 0)

    def test_dollar_budget_limits_jobs(self):
        cfg = self.cfg(budget_usd=0.01)
        b = Budget(cfg)
        self.assertLess(b.afford(100, per_job_calls=10, final_calls=3), 100)

    def test_call_cap_stops_the_run(self):
        from mycelia.llm import BudgetExhausted
        b = Budget(self.cfg(max_calls=1))
        b.record(1, 1)
        with self.assertRaises(BudgetExhausted):
            b.check()


class RunTest(unittest.TestCase):
    def run_demo(self, **over):
        from mycelia.loop import Harness
        tmp = tempfile.mkdtemp()
        cfg = Config.load(provider="mock", demo=True, run_dir=Path(tmp), **{"max_cycles": 2, **over})
        h = Harness("Check the sample records", cfg)
        h.start()
        h._thread.join(90)
        events = [json.loads(l) for l in (h.run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        return h, events

    def test_every_model_call_is_logged_with_a_reason(self):
        h, events = self.run_demo()
        calls = [e for e in events if e["kind"] == "model_call"]
        stop = [e for e in events if e["kind"] == "run_stop"][-1]
        self.assertEqual(len(calls), stop["budget"]["calls"])
        self.assertTrue(all(c["stage"] != "other" and c["reason"] for c in calls), {c["stage"] for c in calls})
        self.assertIn("Usage by stage", h.report_path.read_text(encoding="utf-8"))

    def test_job_cap_stops_and_still_concludes(self):
        h, events = self.run_demo(max_jobs=1, max_cycles=3)
        self.assertEqual(sum(1 for e in events if e["kind"] == "job_end"), 1)
        self.assertIn("job cap", h.stop_reason)
        self.assertTrue([e for e in events if e["kind"] == "conclusion"])

    def test_tight_call_cap_leaves_a_checked_or_partial_answer(self):
        h, events = self.run_demo(max_calls=6, max_cycles=3)
        (c,) = [e for e in events if e["kind"] == "conclusion"]
        self.assertIn(c["status"], ("accepted", "downgraded", "no_evidence", "partial"))
        if c["status"] == "partial":
            self.assertIn("stopped before a checked answer", c["statement"])

    def test_call_cap_keeps_calls_for_the_final_answer(self):
        # A live run hit its cap during work and was left with a partial answer.
        # Work now stops a few calls early, and the final answer gets those calls.
        for cap in (6, 12, 30):
            h, events = self.run_demo(max_calls=cap, max_cycles=6)
            (c,) = [e for e in events if e["kind"] == "conclusion"]
            self.assertNotEqual(c["status"], "partial", (cap, h.stop_reason))
            stop = [e for e in events if e["kind"] == "run_stop"][-1]
            self.assertLessEqual(stop["budget"]["calls"], cap)

    def test_work_stops_before_the_cap_but_the_final_answer_does_not(self):
        from mycelia.llm import BudgetExhausted, RunStop
        b = Budget(Config.load(provider="mock", max_calls=12))
        for _ in range(9):
            b.record(1, 1)
        with b.stage("work", "job"):
            with self.assertRaises(RunStop) as e:
                b.check()
            self.assertNotIsInstance(e.exception, BudgetExhausted)
        with b.stage("conclude", "answer"):
            b.check()  # 3 calls kept for the answer
            for _ in range(3):
                b.record(1, 1)
            with self.assertRaises(BudgetExhausted):
                b.check()

    def test_cancel_still_writes_report_and_ledger(self):
        from mycelia.loop import Harness
        tmp = tempfile.mkdtemp()
        cfg = Config.load(provider="mock", demo=True, max_cycles=5, run_dir=Path(tmp), cycle_pause=0.5)
        h = Harness("Check the sample records", cfg)
        h.start()
        h.stop("operator stopped the run")
        h._thread.join(90)
        events = [json.loads(l) for l in (h.run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        stop = [e for e in events if e["kind"] == "run_stop"][-1]
        self.assertIn("stages", stop["budget"])
        self.assertEqual(stop["reason"], "operator stopped the run")

    def test_rate_limit_retries_are_not_booked_as_calls(self):
        b = Budget(Config.load(provider="mock"))
        b.record_error()
        self.assertEqual((b.calls, b.errors), (0, 1))


if __name__ == "__main__":
    unittest.main()
