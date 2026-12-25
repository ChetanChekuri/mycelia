"""Static checks on the web UI script (no browser required)."""

from __future__ import annotations

import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP_JS = ROOT / "mycelia" / "webui_static" / "app.js"


def node_binary():
    found = shutil.which("node")
    if found:
        return found
    local = Path.home() / ".local" / "bin" / "node"
    return str(local) if local.is_file() else None


def boot_source():
    js = APP_JS.read_text(encoding="utf-8")
    start = js.index("async function boot()")
    return js[start:js.index("boot().catch", start)]


class BootReattachTests(unittest.TestCase):
    def setUp(self):
        self.js = APP_JS.read_text(encoding="utf-8")
        self.boot = boot_source()

    def test_boot_asks_for_events_and_reattaches_any_session(self):
        self.assertIn('api("/api/events?since=0")', self.boot)
        # Reattach must not be limited to a still-running session: a finished
        # run should restore its transcript, report and brief after reload.
        self.assertIn("if (d.run && d.state)", self.boot)
        self.assertNotIn("d.state.running", self.boot)
        self.assertIn("openRun({ run: d.run, goal: d.goal }", self.boot)
        self.assertIn("mode: d.mode", self.boot)

    def test_reattached_finished_run_restores_last_run_and_brief(self):
        self.assertIn("onRunFinished(d.run, s)", self.js)
        self.assertIn("lastRun = run;", self.js)
        self.assertIn('$("brief-btn").hidden = false;', self.js)
        self.assertIn('$("nav-brief").hidden = false;', self.js)
        self.assertIn("function openRun(r, body, reattaching)", self.js)
        self.assertIn("Reattached to this run.", self.js)

    def test_reload_without_a_session_stays_on_start(self):
        # boot only switches views when /api/events reports a run and state.
        self.assertIn('if (curView === "start") showView("start");', self.js)
        self.assertIn("if (d.run && d.state)", self.boot)

    def test_reopening_respects_new_and_the_current_view(self):
        self.assertIn("if (runName) return;", self.boot)                        # no second openRun
        self.assertIn('recall("mycelia-closed") === d.run', self.boot)          # "New" survives a reload
        self.assertIn('if (!reattaching || curView === "start") showView("run"', self.js)
        self.assertIn('if (ended) setStatus("idle"', self.js)                   # never shown as running
        self.assertIn("if (mine !== runName)", self.js)                         # late reply of another run

    def test_brief_still_offers_a_visible_save_path(self):
        self.assertIn('text: "Save to project"', self.js)
        self.assertIn("saveRunToProject", self.js)
        self.assertIn('api("/api/project/save"', self.js)

    def test_app_js_has_no_obvious_template_or_parse_damage(self):
        stripped = self.js.rstrip()
        self.assertTrue(stripped.startswith('"use strict";\n(() => {'))
        self.assertTrue(stripped.endswith("})();"))

    @unittest.skipUnless(node_binary(), "node is not installed")
    def test_app_js_syntax_with_node(self):
        r = subprocess.run([node_binary(), "--check", str(APP_JS)], capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
