"""Integration checks for bounded runs, decisions and evidence handling."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import Mock, patch

from mycelia.agents import Job
from mycelia.blackboard import Artifact, Provenance
from mycelia.cli import main
from mycelia.config import Config
from mycelia.llm import BudgetExhausted, Completion, ToolCall
from mycelia.loop import Harness
from mycelia.tools import ToolResult, validate


class RunTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cfg = Config(run_dir=Path(temp.name), demo=True, max_cycles=1)
        self.h = Harness("Review sample records", self.cfg)
        self.addCleanup(self.h.bb.close)

    @patch("urllib.request.urlopen", side_effect=AssertionError("offline only"))
    @patch("mycelia.llm.time.sleep")
    def test_demo_end_to_end(self, sleep, network):
        self.cfg.max_cycles = 2
        self.h.start()
        self.h.join(5)
        self.assertFalse(self.h.running)
        self.assertFalse(self.h.failed)
        network.assert_not_called()
        self.assertIn("Simulation", self.h.report_path.read_text(encoding="utf-8"))
        events = [json.loads(line) for line in
                  (self.h.run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(events[-1]["reason"], "cycle limit reached")
        self.assertEqual([e["cycle"] for e in events if e["kind"] == "cycle_end"], [1, 2])
        arts = [e for e in events if e["kind"] == "artifact"]
        self.assertEqual(len(arts), 3)
        self.assertEqual(len({a["provenance"]["source"] for a in arts}), 3)
        self.assertEqual(self.h.bb.jobs_done, 4)
        self.assertEqual(self.h.history[-1].note, "Sample unchanged")
        self.assertEqual(self.h.history[-1].role, "clinical")
        self.assertEqual(self.h.bb.stats()["verdicts"], {"reject": 1, "defer": 1, "admit": 1})
        self.assertEqual({a["artifact_kind"] for a in arts}, {"finding"})
        self.assertTrue(all(a["provenance"]["grounded"] for a in arts))
        self.assertEqual({a["id"] for a in arts}, {e["id"] for e in events if e["kind"] == "verdict"})

    def test_distinct_directories(self):
        other = Harness("Second", self.cfg)
        self.addCleanup(other.bb.close)
        self.assertNotEqual(self.h.run_dir, other.run_dir)

    def test_demo_rejects_remote_provider(self):
        self.cfg.provider = "openai"
        with self.assertRaises(ValueError):
            Harness("goal", self.cfg)

    def test_invalid_limits(self):
        for flag, value in [("--cycles", "0"), ("--workers", "-1"),
                            ("--budget", "nan"), ("--cycle-pause", "inf")]:
            with self.subTest(flag=flag), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main(["--demo", flag, value])

    def test_secrets_redacted(self):
        self.cfg.api_key = "private"
        self.assertNotIn("private", repr(self.cfg))
        self.assertNotIn("private", str(self.cfg.summary()))

    def test_nonfinite_tool_parameters(self):
        for raw in [True, "NaN", "inf"]:
            _, errors = validate({"properties": {"limit": {"type": "number"}}}, {"limit": raw})
            self.assertTrue(errors)

    def test_question_lifecycle(self):
        h = self.h
        q, unrelated = h.bb.seed_questions(["Which record?", "Other question"])
        h.orch.plan = Mock(return_value=([], "", [], []))
        h.cfg.jobs_per_cycle = 1

        def produce(job):
            art = h.bb.add(Artifact("finding", "record", {}, Provenance(job.role)))
            job.artifacts = [art.id]
            return [art]

        h._run_job = produce
        for decision in ["defer", "reject", "admit"]:
            q.priority = 10
            h.critic.judge = Mock(return_value=(decision, .7, "reviewed"))
            h._cycle()
            self.assertEqual(q.status, "closed" if decision == "admit" else "open")
            self.assertEqual(unrelated.status, "open")

    def test_out_of_scope_call_never_dispatched(self):
        self.h.registry.call = Mock()
        self.h.client.complete = Mock(side_effect=[
            Completion(tool_calls=[ToolCall("sample_chem", {})]), Completion(text="{}")])
        job = Job("literature", "Check")
        self.h.worker.run(job, self.h.bb)
        self.h.registry.call.assert_not_called()
        self.assertEqual((job.steps, job.strikes), (1, 1))

    def test_ambiguous_or_invented_source(self):
        records = [ToolResult(ok=True, tool="lookup", source="index", empty=empty)
                   for empty in (False, True)]
        for ref in [{"source": "invented"}, {"source": "index"}, {}, {"result_index": -1},
                    {"result_index": 1, "source": "wrong"}, {"result_index": 2}]:
            text = json.dumps({"findings": [{"summary": "A sufficiently long sample finding", **ref}]})
            art, = self.h.worker._harvest(Job("literature", "Check"), text, records, self.h.bb)
            verdict, _, _ = self.h.critic.judge(art, self.h.bb)
            self.assertEqual(verdict, "defer" if ref.get("result_index") == 2 else "reject")

    def test_budget_propagates_from_critic(self):
        art = Artifact("finding", "record", {"summary": "A sufficiently long sample finding"},
                       Provenance("literature", tool="lookup"))
        self.h.client.complete = Mock(side_effect=BudgetExhausted("limit"))
        with self.assertRaises(BudgetExhausted):
            self.h.critic.judge(art, self.h.bb)

    def test_error_saves_report_and_signals_failure(self):
        self.h.orch.seed = Mock(side_effect=RuntimeError("provider error"))
        self.h._main()
        self.assertTrue(self.h.failed)
        self.assertIn("provider error", self.h.report_path.read_text(encoding="utf-8"))

    def test_malformed_plan_is_empty(self):
        self.h.client.complete = Mock(return_value=Completion(text='{"jobs":true,"new_questions":"abc"}'))
        jobs, _, questions, _ = self.h.orch.plan(self.h.bb, "", 2, "")
        self.assertEqual((jobs, questions), ([], []))

    def test_cache_replaces_complete_entries(self):
        from mycelia.tools.http import _save_cache
        path = self.h.run_dir / "cache" / "entry.json"
        for value in ["old", "new"]:
            _save_cache(path, json.dumps(value))
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), value)
        self.assertEqual(list(path.parent.iterdir()), [path])

    def test_compute_off_by_default_and_no_inherited_key(self):
        from mycelia.tools import ToolRegistry, compute
        registry = ToolRegistry()
        compute.register(registry, workdir=self.h.run_dir)
        self.assertFalse(registry.get("python_exec").available)
        compute.register(registry, enabled=True, workdir=self.h.run_dir)
        with patch.dict("os.environ", MYCELIA_API_KEY="private"):
            result = registry.call("python_exec", {
                "code": "import os\nprint('MYCELIA_API_KEY' in os.environ)"})
        self.assertTrue(result.ok, result.error)
        self.assertEqual(result.data["stdout"], "False")
