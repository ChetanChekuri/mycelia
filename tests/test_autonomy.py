"""Production run loop and provider protocol, using a local catalog and no network."""

import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from mycelia.agents import Job
from mycelia.config import Config
from mycelia.llm import ModelError
from mycelia.loop import Harness
from mycelia.tools import ToolRegistry, ToolResult


def response(content=None, *, lookup=False):
    message = {"content": json.dumps(content) if content else ""}
    if lookup:
        message["tool_calls"] = [
            {"id": "lookup", "function": {"name": "catalog", "arguments": "{}"}}
        ]
    payload = {"choices": [{"message": message}],
               "usage": {"prompt_tokens": 12, "completion_tokens": 6}}
    return io.BytesIO(json.dumps(payload).encode())


def failure(code, delay="0"):
    return HTTPError("https://example.invalid/private", code, "private",
                     {"Retry-After": delay}, io.BytesIO(b"private credential"))


class AutonomousTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        registry = ToolRegistry()
        self.version = 1
        self.lookups = 0
        self.title = "Catalog entry"
        self.summary = "The catalog lists a single copy of this book."

        @registry.add("catalog", "test", ("literature",), "Read the book catalog.",
                      {"type": "object", "properties": {}})
        def lookup():
            self.lookups += 1
            return ToolResult(ok=True, summary=self.summary, data={"revision": self.version},
                              source="catalog://books/1")

        # These tests pin the deterministic cycle/stall bookkeeping with one
        # scripted job shape; adversarial redteam scheduling is covered separately.
        cfg = Config(provider="openai", base_url="https://example.invalid", api_key="private",
                     run_dir=Path(temp.name), max_cycles=12, stall_cycles=2, induce_every=50,
                     falsify=False, brief="off")  # these tests count model calls on the old seed path
        self.h = Harness("Check the catalog", cfg, registry=registry)
        self.jobs = [{"role": "literature", "objective": "Check the catalog"}]
        self.calls = []
        transport = patch("urllib.request.urlopen", side_effect=self.respond)
        self.request = transport.start()
        self.addCleanup(transport.stop)
        self.addCleanup(self.shutdown)

    def shutdown(self):
        self.h.stop()
        self.h.join(2)
        self.h.bb.close()

    def respond(self, request, **kwargs):
        message = json.loads(request.data)["messages"]
        system = message[0]["content"]
        if system.startswith("Break "):
            self.calls.append("seed")
            return response({"questions": ["Which edition is listed?"]})
        if system.startswith("You are the planner"):
            self.calls.append("plan")
            return response({"jobs": self.jobs})
        if system.startswith("You are the verifier"):
            self.calls.append("review")
            return response({"verdict": "admit", "reason": "Matches the entry", "confidence": .9})
        if len(message) == 2:
            self.calls.append("request")
            return response(lookup=True)
        self.calls.append("read")
        return response({"findings": [{"result_index": 1, "title": self.title,
                                        "summary": self.summary, "confidence": .7}]})

    def finish(self, *, failed=False):
        h = self.h
        h.start()
        h.join(3)
        self.assertFalse(h.running)
        self.assertEqual(h.failed, failed, h.stop_reason)
        self.assertTrue(h.report_path.exists())
        events = [json.loads(line) for line in (h.run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(events[-1]["kind"], "run_stop")
        self.assertEqual(events[-1]["failed"], failed)
        return events

    def test_real_path_skips_duplicate_jobs_and_stops_on_unchanged_results(self):
        self.jobs.append({"role": "literature", "objective": "Check   the catalog "})
        self.h.cfg.max_cycles = None
        events = self.finish()
        self.assertEqual(self.lookups, 3)
        self.assertEqual(self.calls.count("review"), 1)
        self.assertEqual(self.h.bb.jobs_done, 3)
        self.assertEqual(self.h.bb.stats()["artifacts"], 1)
        self.assertEqual(self.h.bb.repeats, 2)
        self.assertIn("no new source data in 2 cycles", self.h.stop_reason)
        self.assertIn(self.h.stop_reason, self.h.report_path.read_text(encoding="utf-8"))
        self.assertEqual([e["new_results"] for e in events if e["kind"] == "cycle_end"], [1, 0, 0])
        original, = self.h.bb.admitted()
        self.assertEqual([e["original"] for e in events if e["kind"] == "artifact_repeat"],
                         [original.id, original.id])
        self.assertEqual(len([e for e in events if e["kind"] == "job_end"]), 3)

    def test_change_at_same_source_resets_stall_counter(self):
        def change_at_third_cycle(event):
            if event.kind == "cycle":
                self.version = 2 if self.h.bb.cycle >= 3 else 1
        self.h._emit_cb = change_at_third_cycle
        events = self.finish()
        self.assertEqual([e["new_results"] for e in events if e["kind"] == "cycle_end"], [1, 0, 1, 0, 0])
        self.assertEqual(self.calls.count("review"), 2)
        self.assertEqual(self.h.bb.stats()["distinct_results"], 2)

    def test_new_model_wording_does_not_reset_stall_counter(self):
        self.h._emit_cb = lambda event: setattr(self, "title", f"Summary {self.h.bb.cycle}")
        self.finish()
        self.assertEqual(self.h.bb.cycle, 3)
        self.assertEqual(self.h.bb.stats()["distinct_results"], 1)

    def test_explicitly_disabled_stop_still_obeys_cycle_limit(self):
        self.h.cfg.stall_cycles = 0
        self.h.cfg.max_cycles = 4
        self.finish()
        self.assertEqual(self.h.bb.cycle, 4)
        self.assertEqual(self.h.stop_reason, "cycle limit reached")

    def test_parallel_duplicate_claims_recorded_once(self):
        result = ToolResult(ok=True, tool="catalog", source="catalog://books/1",
                            summary=self.summary)
        def publish(n):
            text = json.dumps({"findings": [{"title": self.title, "summary": self.summary,
                                             "result_index": 1, "confidence": n / 100}]})
            return self.h.worker._harvest(Job("literature", "Check"), text, [result], self.h.bb)
        with ThreadPoolExecutor(4) as pool:
            submitted = list(pool.map(publish, range(24)))
        self.assertEqual(sum(map(len, submitted)), 1)
        self.assertEqual(self.h.bb.repeats, 23)

    def test_bad_credentials_during_worker_stop_queued_calls(self):
        self.h.cfg.max_workers = 1
        self.jobs.append({"role": "literature", "objective": "Check a second entry"})
        def reject_worker(request, **kwargs):
            if "tools" in json.loads(request.data):
                raise failure(401)
            return self.respond(request)
        self.request.side_effect = reject_worker
        events = self.finish(failed=True)
        self.assertEqual(self.request.call_count, 3)
        self.assertEqual(self.h.bb.jobs_cancelled, 1)
        self.assertIn("HTTP 401", self.h.stop_reason)
        self.assertNotIn("private", self.h.report_path.read_text(encoding="utf-8") + str(events))

    def test_access_error_during_review_is_fatal(self):
        def deny_review(request, **kwargs):
            if json.loads(request.data)["messages"][0]["content"].startswith("You are the verifier"):
                raise failure(403)
            return self.respond(request)
        self.request.side_effect = deny_review
        self.finish(failed=True)
        self.assertIn("HTTP 403", self.h.stop_reason)
        self.assertEqual(self.h.bb.stats()["verdicts"], {"pending": 1})
        self.assertEqual(self.h.bb.cycle, 1)

    def test_rate_limit_uses_provider_delay_then_recovers(self):
        self.request.side_effect = [failure(429, "10"), response({"ok": True})]
        with patch.object(self.h._stop, "wait", return_value=False) as wait:
            reply = self.h.client.complete([])
        wait.assert_called_once_with(10)
        self.assertEqual(json.loads(reply.text), {"ok": True})
        self.assertEqual(self.h.budget.errors, 1)
        self.assertEqual(self.h.budget.calls, 1)

    def test_invalid_request_is_not_retried(self):
        self.request.side_effect = failure(400)
        with self.assertRaisesRegex(ModelError, "HTTP 400"):
            self.h.client.complete([])
        self.assertEqual(self.request.call_count, 1)

    def test_unreasonable_retry_delay_saves_and_stops(self):
        self.request.side_effect = failure(429, "86400")
        self.finish(failed=True)
        self.assertIn("retry delay", self.h.stop_reason)
        self.assertEqual(self.request.call_count, 1)

    def test_complete_worker_failure_is_not_a_successful_exit(self):
        def reject_worker(request, **kwargs):
            if "tools" in json.loads(request.data):
                raise failure(400)
            return self.respond(request)
        self.request.side_effect = reject_worker
        self.finish(failed=True)
        self.assertEqual(self.h.bb.jobs_failed, 2)
        self.assertEqual(self.h.stop_reason, "all dispatched jobs failed")
        self.assertEqual(self.h.bb.stats()["artifacts"], 0)

    def test_fresh_empty_results_cannot_defeat_stall_limit(self):
        def empty(name, args):
            return ToolResult(ok=True, empty=True, tool=name, source="catalog://empty",
                              summary=f"No books matched request number {self.h.bb.cycle}.")
        self.h.registry.call = empty
        self.finish()
        self.assertEqual(self.h.bb.cycle, 2)
        self.assertEqual(self.h.bb.observation_count(), 0)
        self.assertEqual(self.calls.count("review"), 0)

    def test_stop_interrupts_retry_without_new_requests(self):
        started = threading.Event()
        def limited(*args, **kwargs):
            started.set()
            raise failure(429, "60")
        self.request.side_effect = limited
        self.h.start()
        self.assertTrue(started.wait(2))
        self.h.stop("operator cancelled")
        self.h.join(2)
        self.assertFalse(self.h.running)
        self.assertFalse(self.h.failed)
        self.assertEqual(self.h.stop_reason, "operator cancelled")
        self.assertEqual(self.request.call_count, 1)
        self.assertTrue(self.h.report_path.exists())


@unittest.skipUnless(os.name == "posix", "POSIX signal handling")
class BackgroundRunTests(unittest.TestCase):
    def test_sigterm_writes_report_and_closes_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            command = [sys.executable, "-m", "mycelia", "--demo", "--run-dir", tmp, "--cycle-pause", "60"]
            with subprocess.Popen(command, cwd=Path(__file__).resolve().parents[1],
                                  stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
                try:
                    # Wait for a run event emitted after the CLI has installed its handler.
                    deadline = time.monotonic() + 5
                    while time.monotonic() < deadline:
                        log = next(Path(tmp).glob("*/events.jsonl"), None)
                        if log and "cycle_start" in log.read_text(encoding="utf-8"):
                            break
                        time.sleep(.02)
                    else:
                        self.fail("background CLI did not start a cycle")
                    proc.terminate()
                    _, errors = proc.communicate(timeout=5)
                    self.assertEqual(proc.returncode, 0, errors)
                    last = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
                    self.assertEqual(last["kind"], "run_stop")
                    self.assertEqual(last["reason"], "SIGTERM received")
                    self.assertIn("SIGTERM received", log.with_name("report.md").read_text(encoding="utf-8"))
                finally:
                    if proc.poll() is None:
                        proc.kill()
