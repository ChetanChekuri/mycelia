"""Eval attempt identity: layout, resume, status, lock, scoring. Offline, fake mycelia."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))

import run_eval  # noqa: E402
import score  # noqa: E402


def item(i, expected="supported"):
    return {"id": i, "goal": f"goal {i}", "disease": "Crohn disease",
            "target": {"symbol": "TNF", "uniprot": "P01375"}, "expected": expected,
            "target_aliases": [], "disease_aliases": []}


def write_items(d, items):
    p = Path(d) / "items.jsonl"
    p.write_text("\n".join(json.dumps(i) for i in items) + "\n", encoding="utf-8")
    return p


def fake_events(goal, outcome, answer="supported"):
    ev = [{"kind": "run_start", "goal": goal}, {"kind": "configuration", "provider": "anthropic"}]
    if outcome == "success":
        ev += [{"kind": "conclusion", "answer": answer, "status": "ok"},
               {"kind": "run_stop", "failed": False, "budget": {"spent_usd": 0.1}}]
    elif outcome == "skipped":
        ev += [{"kind": "conclusion", "answer": "unclear", "status": "skipped"},
               {"kind": "run_stop", "failed": False}]
    elif outcome == "partial":
        ev += [{"kind": "run_stop", "failed": False}]
    elif outcome in ("failed", "quota"):
        ev += [{"kind": "run_stop", "failed": True}]
    return ev  # crashed: no run_stop


class FakeMycelia:
    """Replaces run_eval.run_command. outcomes: goal -> list of outcomes per call."""

    def __init__(self, outcomes, answer="supported"):
        self.outcomes, self.answer, self.calls = outcomes, answer, []

    def __call__(self, cmd, log_path, timeout):
        run_dir = Path(cmd[cmd.index("--run-dir") + 1])
        goal = cmd[-1]
        self.calls.append(cmd)
        seq = self.outcomes[goal]
        outcome = seq.pop(0) if len(seq) > 1 else seq[0]
        sub = run_dir / "20260101-000000-fake"
        sub.mkdir(parents=True)
        (sub / "events.jsonl").write_text(
            "\n".join(json.dumps(e) for e in fake_events(goal, outcome, self.answer)) + "\n",
            encoding="utf-8")
        text = "Error: usage limit reached" if outcome == "quota" else "ok"
        log_path.write_text(text, encoding="utf-8")
        return "timeout" if outcome == "timeout" else (0 if outcome != "crashed" else 1)


def run(args, fake):
    with mock.patch.object(run_eval, "run_command", fake), \
            mock.patch.object(run_eval, "git_info", lambda: {"commit": "abc", "dirty": False}):
        return run_eval.main(args)


def cfg_dirs(out):
    return sorted(d for d in Path(out).iterdir() if (d / "config.json").is_file())


class RunnerTest(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)
        self.items = write_items(self.td.name, [item("a"), item("b")])
        self.out = Path(self.td.name) / "out"

    def args(self, *more):
        return ["--items", str(self.items), "--out", str(self.out), "--cycles", "1", *more]

    def test_two_configs_do_not_collide(self):
        fake = FakeMycelia({"goal a": ["success"], "goal b": ["success"]})
        self.assertEqual(run(self.args("--provider", "anthropic"), fake), 0)
        self.assertEqual(run(self.args("--provider", "openai"), fake), 0)
        dirs = cfg_dirs(self.out)
        self.assertEqual(len(dirs), 2)
        self.assertEqual(len(fake.calls), 4)  # second provider is not skipped
        for d in dirs:
            self.assertTrue((d / "a" / "r0" / "attempt-1" / "manifest.json").is_file())
            self.assertFalse((d / ".lock").exists())

    def test_model_and_effort_passthrough_only_when_given(self):
        fake = FakeMycelia({"goal a": ["success"]})
        run(self.args("--only", "a"), fake)
        self.assertNotIn("--model", fake.calls[0])
        self.assertNotIn("--effort", fake.calls[0])
        run(self.args("--only", "a", "--model", "m1", "--effort", "high"), fake)
        c = fake.calls[1]
        self.assertEqual(c[c.index("--model") + 1], "m1")
        self.assertEqual(c[c.index("--effort") + 1], "high")

    def test_rerun_skips_success_retries_failure_keeps_attempt_1(self):
        fake = FakeMycelia({"goal a": ["success"], "goal b": ["failed", "success"]})
        run(self.args(), fake)
        self.assertEqual(len(fake.calls), 2)
        run(self.args(), fake)
        self.assertEqual(len(fake.calls), 3)  # only b retried
        slot_b = cfg_dirs(self.out)[0] / "b" / "r0"
        self.assertEqual(sorted(p.name for p in slot_b.iterdir()), ["attempt-1", "attempt-2"])
        st = [json.loads((slot_b / f"attempt-{n}" / "manifest.json").read_text(encoding="utf-8"))["status"]
              for n in (1, 2)]
        self.assertEqual(st, ["failed", "success"])
        self.assertFalse((cfg_dirs(self.out)[0] / "a" / "r0" / "attempt-2").exists())

    def test_force_adds_attempt_and_failed_retry_keeps_success_scored(self):
        fake = FakeMycelia({"goal a": ["success", "failed"]})
        run(self.args("--only", "a"), fake)
        run(self.args("--only", "a", "--force"), fake)
        slot = cfg_dirs(self.out)[0] / "a" / "r0"
        self.assertEqual(len(list(slot.glob("attempt-*"))), 2)
        res = score.score_config([item("a")], cfg_dirs(self.out)[0])
        row = res["rows"][0]
        self.assertEqual(row["status"], "scored")
        self.assertEqual(row["attempt"], "attempt-1")
        self.assertEqual(res["attempts"]["completed"], 1)
        self.assertEqual(res["attempts"]["failed"], 1)

    def test_repeats_are_separate_slots(self):
        fake = FakeMycelia({"goal a": ["success"]})
        run(self.args("--only", "a", "--repeats", "2"), fake)
        base = cfg_dirs(self.out)[0] / "a"
        self.assertTrue((base / "r0" / "attempt-1").is_dir())
        self.assertTrue((base / "r1" / "attempt-1").is_dir())

    def test_manifest_final_fields(self):
        fake = FakeMycelia({"goal a": ["success"]})
        run(self.args("--only", "a"), fake)
        m = json.loads((cfg_dirs(self.out)[0] / "a" / "r0" / "attempt-1" / "manifest.json")
                       .read_text(encoding="utf-8"))
        for k in ("config_key", "item_id", "question", "attempt", "repeat", "started_at",
                  "returncode", "seconds", "mycelia_run_dir"):
            self.assertIn(k, m)
        self.assertEqual(m["status"], "success")
        self.assertEqual(m["question"], "goal a")

    def test_manifest_written_before_launch(self):
        seen = {}

        def fake(cmd, log_path, timeout):
            m = Path(cmd[cmd.index("--run-dir") + 1]) / "manifest.json"
            seen.update(json.loads(m.read_text(encoding="utf-8")))
            return 1
        run(self.args("--only", "a"), fake)
        self.assertEqual(seen["status"], "running")

    def test_reserved_and_unknown_modes_rejected(self):
        fake = FakeMycelia({})
        for m in ("plain_agent", "no_tools", "bogus"):
            self.assertEqual(run(self.args("--mode", m), fake), 2)
        self.assertEqual(fake.calls, [])

    def test_dry_run_writes_nothing(self):
        fake = FakeMycelia({})
        self.assertEqual(run(self.args("--dry-run"), fake), 0)
        self.assertFalse(self.out.exists())
        self.assertEqual(fake.calls, [])

    def test_quota_stops_run(self):
        fake = FakeMycelia({"goal a": ["quota"], "goal b": ["success"]})
        run(self.args(), fake)
        self.assertEqual(len(fake.calls), 1)

    def test_config_key_changes_with_provider_and_dirty(self):
        base = {"provider": "x", "harness": {"commit": "c", "dirty": False}}
        self.assertEqual(run_eval.config_key(base), run_eval.config_key(dict(base)))
        self.assertNotEqual(run_eval.config_key(base), run_eval.config_key({**base, "provider": "y"}))
        self.assertNotEqual(run_eval.config_key(base),
                            run_eval.config_key({**base, "harness": {"commit": "c", "dirty": True}}))


class StatusTest(unittest.TestCase):
    def test_classification(self):
        c = score.classify_attempt
        self.assertEqual(c(fake_events("g", "success")), "success")
        self.assertEqual(c(fake_events("g", "skipped")), "partial")
        self.assertEqual(c(fake_events("g", "partial")), "partial")
        self.assertEqual(c(fake_events("g", "failed")), "failed")
        self.assertEqual(c(fake_events("g", "failed"), "HTTP 429 Too Many Requests"), "quota")
        self.assertEqual(c(fake_events("g", "crashed"), "You hit your Usage Limit"), "quota")
        self.assertEqual(c(fake_events("g", "crashed"), "Traceback"), "crashed")
        self.assertEqual(c(fake_events("g", "crashed"), "", "timeout"), "timeout")

    def test_quota_via_run_log_end_to_end(self):
        with tempfile.TemporaryDirectory() as td:
            items = write_items(td, [item("a")])
            fake = FakeMycelia({"goal a": ["quota"]})
            run(["--items", str(items), "--out", td + "/out"], fake)
            d = cfg_dirs(Path(td) / "out")[0] / "a" / "r0" / "attempt-1"
            self.assertEqual(json.loads((d / "manifest.json").read_text(encoding="utf-8"))["status"], "quota")

    def test_stop_without_conclusion_is_not_scored(self):
        with tempfile.TemporaryDirectory() as td:
            items = write_items(td, [item("a")])
            run(["--items", str(items), "--out", td + "/out"], FakeMycelia({"goal a": ["partial"]}))
            res = score.score_config([item("a")], cfg_dirs(Path(td) / "out")[0])
            self.assertEqual(res["n_scored"], 0)
            self.assertEqual(res["attempts"]["partial"], 1)


class LockTest(unittest.TestCase):
    def test_live_lock_refused_stale_taken_over(self):
        with tempfile.TemporaryDirectory() as td:
            lock = Path(td) / "k" / ".lock"
            run_eval.acquire_lock(lock)
            with self.assertRaises(run_eval.LockError):
                run_eval.acquire_lock(lock)  # our own pid is alive
            run_eval.release_lock(lock)
            self.assertFalse(lock.exists())
            p = subprocess.Popen([sys.executable, "-c", "pass"])
            p.wait()
            lock.write_text(json.dumps({"pid": p.pid, "started": "x"}), encoding="utf-8")
            run_eval.acquire_lock(lock)  # stale: taken over
            self.assertEqual(json.loads(lock.read_text(encoding="utf-8"))["pid"], run_eval.os.getpid())

    def test_main_refuses_live_writer_and_cleans_lock(self):
        with tempfile.TemporaryDirectory() as td:
            items = write_items(td, [item("a")])
            out = Path(td) / "out"
            fake = FakeMycelia({"goal a": ["success"]})
            args = ["--items", str(items), "--out", str(out)]
            run(args, fake)
            cfg = cfg_dirs(out)[0]
            (cfg / ".lock").write_text(json.dumps({"pid": run_eval.os.getpid(), "started": "x"}),
                                       encoding="utf-8")
            self.assertEqual(run(args + ["--force"], fake), 2)
            self.assertEqual(len(fake.calls), 1)
            (cfg / ".lock").unlink()
            run(args, fake)
            self.assertFalse((cfg / ".lock").exists())


class ScoreLayoutTest(unittest.TestCase):
    def test_denominators_and_repeats_excluded_from_headline(self):
        with tempfile.TemporaryDirectory() as td:
            items = [item("a"), item("b")]
            p = write_items(td, items)
            # a: r0 and r1 succeed; b: r0 and r1 fail
            fake = FakeMycelia({"goal a": ["success", "success"], "goal b": ["failed"]})
            run(["--items", str(p), "--out", td + "/out", "--repeats", "2"], fake)
            out = Path(td) / "out"
            allres = score.score_all(items, out, p)
            self.assertEqual(len(allres["configs"]), 1)
            self.assertIsNone(allres["legacy"])
            c = allres["configs"][0]
            self.assertEqual(c["n_scored"], 1)           # b r0 failed, not scored
            self.assertEqual(c["n_items"], 2)
            self.assertEqual(c["accuracy"], 1.0)
            self.assertEqual(sorted(r["id"] for r in c["repeats"]), ["a", "b"])  # r1 slots listed, not weighted
            att = c["attempts"]
            self.assertEqual((att["attempts"], att["completed"], att["failed"], att["unique_cases"]),
                             (4, 2, 2, 2))
            md = score.to_markdown_all(allres)
            self.assertIn("1/1 scored", md)
            self.assertIn("Repeats", md)
            json.dumps(allres)  # serialisable

    def test_latest_success_chosen_over_later_failure(self):
        with tempfile.TemporaryDirectory() as td:
            cfg = Path(td) / "k"
            slot = cfg / "a" / "r0"
            for n, outcome in ((1, "failed"), (2, "success"), (3, "failed")):
                d = slot / f"attempt-{n}" / "run"
                d.mkdir(parents=True)
                (d / "events.jsonl").write_text(
                    "\n".join(json.dumps(e) for e in fake_events("goal a", outcome)) + "\n", encoding="utf-8")
            res = score.score_config([item("a")], cfg)
            self.assertEqual(res["rows"][0]["attempt"], "attempt-2")
            self.assertEqual(res["rows"][0]["status"], "scored")

    def test_legacy_folder(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "a" / "20260101-000000-x"
            d.mkdir(parents=True)
            (d / "events.jsonl").write_text(
                "\n".join(json.dumps(e) for e in fake_events("goal a", "success")) + "\n", encoding="utf-8")
            allres = score.score_all([item("a")], Path(td))
            self.assertEqual(allres["configs"], [])
            self.assertEqual(allres["legacy"]["layout"], "legacy")
            self.assertEqual(allres["legacy"]["n_scored"], 1)
            self.assertIn("Legacy", score.to_markdown_all(allres))


if __name__ == "__main__":
    unittest.main()
