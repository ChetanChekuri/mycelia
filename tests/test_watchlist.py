"""Evidence Watchlist: watch metadata, change alerts, refresh and CLI."""

from __future__ import annotations

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from mycelia import cli, evidence_brief as eb, projects as pj, watchlist


class EnrichChangesTest(unittest.TestCase):
    def briefs(self):
        old = {"decision": {"answer": "supported"},
               "appendix": [
                   {"id": "ev-PAPER-1", "title": "Old trial", "source_type": "paper", "stance": "for",
                    "excerpt": "positive trial"},
                   {"id": "ev-OLD-1", "title": "Old record", "source_type": "paper", "stance": "neutral",
                    "excerpt": "old"},
               ]}
        new = {"decision": {"answer": "unclear"},
               "appendix": [
                   {"id": "ev-PAPER-1", "title": "Old trial", "source_type": "paper", "stance": "against",
                    "excerpt": "negative trial"},
                   {"id": "ev-SAFETY-1", "title": "New boxed warning", "source_type": "safety_label",
                    "stance": "against", "excerpt": "boxed warning for serious infections"},
                   {"id": "ev-APPROVAL-1", "title": "New approval", "source_type": "approval",
                    "stance": "for", "excerpt": "approved"},
               ]}
        return old, new

    def test_classifies_answer_safety_stance_and_removal(self):
        old, new = self.briefs()
        d = eb.enrich_changes(old, new)
        kinds = [a["kind"] for a in d["alerts"]]
        self.assertIn("decision_changed", kinds)
        self.assertIn("new_safety_signal", kinds)
        self.assertIn("stance_changed", kinds)
        self.assertIn("evidence_removed", kinds)
        self.assertIn("new_approval", kinds)
        self.assertEqual(d["alerts"][0]["kind"], "decision_changed")
        self.assertEqual(d["counts"]["added"], 2)
        self.assertEqual(d["counts"]["removed"], 1)
        self.assertIn("Decision changed from supported to unclear", d["summary"])
        self.assertEqual(eb.change_lines(d), [a["text"] for a in d["alerts"]])
        # Empty diff stays clean and keeps the old change_lines fallback.
        d2 = eb.enrich_changes(old, old)
        self.assertEqual(d2["alerts"], [])
        self.assertEqual(d2["summary"], "No evidence changed.")
        self.assertEqual(eb.change_lines(d2), ["No evidence changed."])


class WatchProjectTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name) / "projects"
        self.runs = Path(self.tmp.name) / "runs"

    def demo_run(self):
        from mycelia.config import Config
        from mycelia.loop import Harness
        h = Harness("Is IL23R a valid drug target for Crohn's disease?",
                    Config.load(provider="mock", demo=True, max_cycles=1, run_dir=self.runs))
        h.start()
        h._thread.join(60)
        return h.run_dir

    def test_watch_defaults_interval_due_and_save_updates(self):
        p = pj.create(self.base, "Is IL23R a valid drug target for Crohn's disease?",
                      target="IL23R", disease="Crohn's disease")
        self.assertTrue(p["watch"]["enabled"])
        self.assertEqual(p["watch"]["interval_days"], 7)
        self.assertTrue(p["watch"]["next_due"])
        row = pj.watchlist(self.base)[0]
        self.assertTrue(row["due"])
        pj.set_watch(self.base, p["id"], interval_days=14)
        self.assertEqual(pj.load(self.base, p["id"])["watch"]["interval_days"], 14)
        with self.assertRaises(ValueError):
            pj.set_watch(self.base, p["id"], interval_days=0)
        r1 = self.demo_run()
        v1 = pj.save_version(self.base, p["id"], r1)
        after = pj.load(self.base, p["id"])
        self.assertEqual(after["watch"]["last_checked"], v1["made_at"])
        self.assertTrue(after["watch"]["next_due"] > after["watch"]["last_checked"])
        self.assertFalse(pj.watchlist(self.base)[0]["due"])
        r2 = self.demo_run()
        v2 = pj.save_version(self.base, p["id"], r2)
        self.assertIsNotNone(v2["changes"])
        self.assertIn("alerts", v2["changes"])
        self.assertIn("summary", v2["changes"])
        # due_days override works against the last checked timestamp.
        from datetime import datetime, timedelta, timezone
        last = datetime.strptime(v2["made_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        self.assertTrue(pj.due_projects(self.base, now=last + timedelta(days=15), due_days=14))
        self.assertFalse(pj.due_projects(self.base, now=last + timedelta(days=1), due_days=14))

    def test_refresh_project_and_monitor_with_runner(self):
        p = pj.create(self.base, "Is IL23R a valid drug target for Crohn's disease?")
        runs = [self.demo_run() for _ in range(2)]
        def runner(project):
            return 0, runs.pop(0)
        res = watchlist.refresh_project(self.base, self.runs, p["id"], runner=runner)
        self.assertEqual(res["version"]["v"], 1)
        self.assertEqual(res["brief"]["decision"]["answer"], "unclear")
        self.assertEqual(res["lines"], [])
        # A new project with no version is due; monitor refreshes it.
        p2 = pj.create(self.base, "Is TNF a valid drug target for Crohn disease?")
        out = watchlist.monitor(self.base, self.runs, runner=runner)
        self.assertEqual([r["id"] for r in out["due"]], [p2["id"]])
        self.assertTrue(out["results"][0]["ok"])
        self.assertEqual(out["results"][0]["version"]["v"], 1)
        # Refresh lock prevents a concurrent refresh.
        with pj.refresh_lock(self.base):
            with self.assertRaises(ValueError):
                pj.refresh_lock(self.base).__enter__()

    def test_cli_watchlist_and_dry_run_monitor(self):
        p = pj.create(self.base, "Is DPP4 a valid drug target for type 2 diabetes?")
        env = dict(os.environ, MYCELIA_PROJECTS=str(self.base))
        old = os.environ.get("MYCELIA_PROJECTS")
        os.environ["MYCELIA_PROJECTS"] = str(self.base)
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli.main(["--run-dir", str(self.runs), "--watchlist"])
            self.assertEqual(rc, 0)
            self.assertIn(p["id"][:30], buf.getvalue())
            self.assertIn("due", buf.getvalue())
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli.main(["--run-dir", str(self.runs), "--monitor", "--dry-run",
                               "--provider", "mock", "--limit", "1"])
            self.assertEqual(rc, 0)
            self.assertIn("Would refresh 1 project", buf.getvalue())
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli.main(["--run-dir", str(self.runs), "--refresh-project", p["id"], "--dry-run",
                               "--provider", "mock"])
            self.assertEqual(rc, 0)
            self.assertIn("Would refresh", buf.getvalue())
            self.assertEqual(cli.main(["--run-dir", str(self.runs), "--refresh-project", "missing",
                                       "--dry-run"]), 2)
        finally:
            if old is None:
                os.environ.pop("MYCELIA_PROJECTS", None)
            else:
                os.environ["MYCELIA_PROJECTS"] = old
        self.assertTrue(env)


if __name__ == "__main__":
    unittest.main()
