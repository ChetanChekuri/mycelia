"""Resume from events.jsonl: state equality, truncated tail, budget, refusals."""

import contextlib
import io
import itertools
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mycelia import agents, blackboard
from mycelia import resume as R
from mycelia.cli import main
from mycelia.config import Config
from mycelia.loop import Harness


def key_state(h):
    bb = h.bb
    return {
        "goal": bb.goal,
        "cycle": bb.cycle,
        "frontier": {i: (q.text, q.status, q.origin, q.closed_reason) for i, q in bb.frontier.items()},
        "artifacts": {i: a.to_json() for i, a in bb.artifacts.items()},
        "claims": dict(bb._claims),
        "observations": set(bb._observations),
        "repeats": bb.repeats,
        "stalled": bb.stalled_cycles,
        "jobs": (bb.jobs_done, bb.jobs_failed, bb.jobs_cancelled),
        "skills": list(bb.skills),
        "tokens": (h.budget.tokens_in, h.budget.tokens_out, h.budget.calls),
    }


def events_of(run_dir):
    return [json.loads(x) for x in (Path(run_dir) / "events.jsonl").read_text(encoding="utf-8").splitlines()]


@patch("mycelia.llm.time.sleep")
class ResumeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def cfg(self, **kw):
        kw.setdefault("demo", True)
        kw.setdefault("max_cycles", 1)
        return Config(run_dir=self.root, **kw)

    def first_run(self, goal="Review sample records", **kw):
        h = Harness(goal, self.cfg(**kw))
        h.start()
        h.join(10)
        self.assertFalse(h.running)
        return h

    def test_round_trip_state_and_numbering(self, _):
        h1 = self.first_run()
        before = key_state(h1)
        self.assertGreater(before["tokens"][2], 0)
        # Simulate a new process: id counters start from scratch.
        with patch.object(blackboard, "_ids", itertools.count(1)), \
                patch.object(agents, "_job_ids", itertools.count(1)):
            h2 = Harness("ignored", self.cfg(max_cycles=3), resume=h1.run_dir)
            self.addCleanup(h2.bb.close)
            self.assertEqual(key_state(h2), before)
            self.assertEqual(h2.run_dir, h1.run_dir)
            h2.start()
            h2.join(10)
            self.assertFalse(h2.running)
            self.assertFalse(h2.failed)
        ev = events_of(h1.run_dir)
        self.assertEqual([e["cycle"] for e in ev if e["kind"] == "cycle_end"], [1, 2, 3])
        self.assertEqual([e["kind"] for e in ev].count("run_start"), 1)
        resumed = [e for e in ev if e["kind"] == "resumed"]
        self.assertEqual(len(resumed), 1)
        self.assertEqual(resumed[0]["from_cycle"], 1)
        self.assertTrue(resumed[0]["demo"])
        ids = [e["id"] for e in ev if e["kind"] == "job_end"]
        self.assertEqual(len(ids), len(set(ids)))
        qids = [e["id"] for e in ev if e["kind"] == "question_open"]
        self.assertEqual(len(qids), len(set(qids)))
        self.assertGreater(h2.budget.tokens_in, before["tokens"][0])
        self.assertIn("Cycles: 3", (h1.run_dir / "report.md").read_text(encoding="utf-8"))
        self.assertIn("resumed 1x", (h1.run_dir / "report.md").read_text(encoding="utf-8"))
        self.assertIn("Cycles 3", (h1.run_dir / "report.html").read_text(encoding="utf-8"))
        # A second replay of the extended log still works.
        self.assertEqual(R.load(h1.run_dir).cycle, 3)

    def test_non_ascii_goal_survives_resume_and_reports(self, _):
        goal = "Is TNF-\u03b1 a valid target for Sj\u00f6gren syndrome \u2014 \u65e5\u672c?"
        h1 = self.first_run(goal=goal)
        h2 = Harness("ignored", self.cfg(max_cycles=2), resume=h1.run_dir)
        self.addCleanup(h2.bb.close)
        self.assertEqual(h2.bb.goal, goal)
        h2.start()
        h2.join(10)
        self.assertFalse(h2.failed)
        for name in ("report.md", "report.html"):
            text = (h1.run_dir / name).read_bytes().decode("utf-8")
            self.assertIn("Sj\u00f6gren", text, name)
        self.assertEqual(events_of(h1.run_dir)[0]["goal"], goal)

    def test_truncated_final_line(self, _):
        h1 = self.first_run()
        log = h1.run_dir / "events.jsonl"
        good = log.read_bytes()
        log.write_bytes(good + b'{"kind": "artifact", "id": "find-99', )
        state = R.load(h1.run_dir)
        self.assertEqual(len(state.warnings), 1)
        self.assertEqual(state.tail_offset, len(good))
        h2 = Harness("x", self.cfg(max_cycles=2), resume=h1.run_dir)
        self.addCleanup(h2.bb.close)
        h2.start()
        h2.join(10)
        lines = log.read_text(encoding="utf-8").splitlines()
        self.assertTrue(all(json.loads(x) for x in lines))  # every line valid again
        self.assertEqual((h1.run_dir / "events.jsonl.truncated").read_text(encoding="utf-8").strip(),
                         '{"kind": "artifact", "id": "find-99')
        warned = [e for e in events_of(h1.run_dir) if e["kind"] == "resumed"][0]["warnings"]
        self.assertEqual(len(warned), 1)

    def test_unterminated_but_valid_last_line_gets_newline(self, _):
        h1 = self.first_run()
        log = h1.run_dir / "events.jsonl"
        log.write_bytes(log.read_bytes().rstrip(b"\n"))
        h2 = Harness("x", self.cfg(max_cycles=2), resume=h1.run_dir)
        self.addCleanup(h2.bb.close)
        h2.start()
        h2.join(10)
        self.assertEqual(len(events_of(h1.run_dir)), len(log.read_text(encoding="utf-8").splitlines()))

    def test_malformed_middle_line_refused(self, _):
        h1 = self.first_run()
        log = h1.run_dir / "events.jsonl"
        lines = log.read_text(encoding="utf-8").splitlines()
        lines[3] = lines[3][:10]
        log.write_text("\n".join(lines) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(R.ResumeError, "corrupt at line 4"):
            R.load(h1.run_dir)

    def test_budget_carries_over(self, _):
        h1 = self.first_run()
        spent = h1.budget.spent
        self.assertGreater(spent, 0)
        h2 = Harness("x", self.cfg(max_cycles=5, budget_usd=spent / 2), resume=h1.run_dir)
        self.addCleanup(h2.bb.close)
        self.assertAlmostEqual(h2.budget.spent, spent)
        h2.start()
        h2.join(10)
        self.assertEqual(h2.bb.cycle, 1)                     # no new cycle: already over budget
        stop = events_of(h1.run_dir)[-1]
        self.assertEqual(stop["kind"], "run_stop")
        self.assertIn("budget of", stop["reason"])

    def test_interrupted_cycle_replans(self, _):
        h1 = self.first_run(max_cycles=2)
        log = h1.run_dir / "events.jsonl"
        ev = events_of(h1.run_dir)
        # Cut the log inside cycle 2: keep cycle_start and the artifact, drop its verdict,
        # job_end, cycle_end and run_stop.
        cut = []
        for e in ev:
            cut.append(e)
            if e["kind"] == "cycle_start" and e["cycle"] == 2:
                break
        art = next(e for e in ev if e["kind"] == "artifact")
        art = dict(art, id="find-0900", verdict="pending", verdict_reason="")
        cut.append(art)
        log.write_text("".join(json.dumps(e) + "\n" for e in cut), encoding="utf-8")
        state = R.load(h1.run_dir)
        self.assertTrue(state.interrupted)
        self.assertEqual(state.cycle, 2)
        self.assertEqual(state.last_cycle_end, 1)
        h2 = Harness("x", self.cfg(max_cycles=3), resume=h1.run_dir)
        self.addCleanup(h2.bb.close)
        self.assertIn("find-0900", state.pending_artifacts)
        self.assertNotIn("find-0900", h2.bb._claims.values())
        self.assertTrue(all(q.status in ("open", "closed") for q in h2.bb.frontier.values()))
        h2.start()
        h2.join(10)
        ends = [e["cycle"] for e in events_of(h1.run_dir) if e["kind"] == "cycle_end"]
        self.assertEqual(ends[-1], 3)
        self.assertEqual(h2.bb.cycle, 3)

    def test_steering_replayed(self, _):
        h1 = Harness("Review sample records", self.cfg())   # killed before its first cycle
        h1.steering.push("constrain", "no rodent models")
        gone = h1.steering.push("constrain", "temporary")
        h1.steering.drop_constraint(gone.id)
        h1.steering.push("focus", "kinase")
        h1.steering.push("steer", "prefer recent data")
        h1.steering.push("ask", "what now?")
        applied = h1.steering.push("steer", "already used")
        h1.steering.drain_pending()          # applies both steers
        h1.steering.push("steer", "queued at stop")
        h1.bb.close()
        h2 = Harness("x", self.cfg(max_cycles=2), resume=h1.run_dir)
        self.addCleanup(h2.bb.close)
        snap = h2.steering.snapshot()
        self.assertEqual([c["text"] for c in snap["constraints"]], ["no rodent models"])
        self.assertEqual(snap["focus"], "kinase")
        self.assertEqual(snap["pending"], 1)
        self.assertEqual(snap["asks"], 0)
        self.assertEqual(h2.steering.drain_pending()[0].text, "queued at stop")
        self.assertGreater(h2.steering.push("steer", "new").id, applied.id)

    def test_refusals(self, _):
        h1 = self.first_run()
        log = h1.run_dir / "events.jsonl"
        orig = log.read_text(encoding="utf-8")
        with self.assertRaisesRegex(R.ResumeError, "demo mode"):
            Harness("x", Config(run_dir=self.root, provider="mock", max_cycles=2), resume=h1.run_dir)
        lines = orig.splitlines()
        first = json.loads(lines[0])
        log.write_text(json.dumps(dict(first, schema=99)) + "\n" + "\n".join(lines[1:]) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(R.ResumeError, "schema 99"):
            R.load(h1.run_dir)
        legacy = {k: v for k, v in first.items() if k != "schema"}
        log.write_text(json.dumps(legacy) + "\n" + "\n".join(lines[1:]) + "\n", encoding="utf-8")
        with self.assertRaisesRegex(R.ResumeError, "older Mycelia"):
            R.load(h1.run_dir)
        log.write_text(orig, encoding="utf-8")
        with self.assertRaisesRegex(R.ResumeError, "already at cycle 1"):
            Harness("x", self.cfg(max_cycles=1), resume=h1.run_dir)

    def test_real_run_refuses_demo_and_second_writer(self, _):
        h = Harness("Real-ish goal", Config(run_dir=self.root, provider="mock", max_cycles=1))
        self.addCleanup(h.bb.close)
        h.bb.write_event("cycle_start", {"cycle": 1})
        if blackboard.fcntl is not None:   # the single-writer lock is POSIX-only
            with self.assertRaisesRegex(R.ResumeError, "in use"):
                Harness("x", Config(run_dir=self.root, provider="mock", max_cycles=2),
                        resume=h.run_dir)
        h.bb.close()
        with self.assertRaisesRegex(R.ResumeError, "--demo cannot resume"):
            Harness("x", self.cfg(max_cycles=2), resume=h.run_dir)

    def test_find_latest_and_cli(self, _):
        with self.assertRaises(R.ResumeError):
            R.find_latest(self.root)
        h1 = self.first_run()
        self.assertEqual(R.find_latest(self.root), h1.run_dir)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(["--resume", "latest", "--run-dir", str(self.root), "--plain", "--no-color"])
        self.assertEqual(code, 0, err.getvalue())
        self.assertEqual([e["cycle"] for e in events_of(h1.run_dir) if e["kind"] == "cycle_end"], [1, 2, 3])
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            self.assertEqual(main(["--resume", str(self.root / "nope"), "--no-color"]), 2)
            self.assertEqual(main(["--resume", "latest", "--run-dir", str(self.root), "--demo",
                                   "--cycles", "1", "--no-color"]), 2)


if __name__ == "__main__":
    unittest.main()
