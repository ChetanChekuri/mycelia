"""Verify terminal layout, command output and the local demo without a display."""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from mycelia.blackboard import Artifact, Provenance
from mycelia.cli import App, main
from mycelia.config import Config
from mycelia.dashboard import Dashboard, VIEWS
from mycelia.loop import Event
from mycelia.ui import SGR, Keyboard, Theme, cells, clip, edit_window, identity


class DashboardTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        cfg = Config(run_dir=Path(tmp.name), demo=True, max_cycles=2)
        theme = Theme(enabled=False)
        theme.on = True
        self.app = App("A goal with wide text 科学", cfg, theme, allow_code_exec=False)
        self.h = self.app.harness
        self.addCleanup(self.shutdown)
        self.d = Dashboard(theme, self.h)
        self.app.console = self.app.dashboard = self.d

    def shutdown(self):
        self.h.stop()
        self.h.join(3)
        self.h.bb.close()

    def screen(self, cols=118, rows=32):
        lines, x = self.d.frame(self.h.snapshot(), cols, rows)
        self.assertEqual(len(lines), rows)
        self.assertTrue(all(cells(line) < cols for line in lines))
        self.assertTrue(1 <= x <= cols)
        return SGR.sub("", "\n".join(lines))

    def test_resize_and_wide_text(self):
        self.h.bb.seed_questions(["文献 " * 30])
        self.d.buffer = "data " * 40 + "試験"
        self.d.cursor = len(self.d.buffer) - 1
        self.d.event(Event("plan", "Extra long text " * 50))
        for view in VIEWS:
            self.d.navigate(view)
            for shape in [(120, 36), (100, 25), (80, 24), (46, 18), (30, 12), (20, 5)]:
                with self.subTest(view=view, size=shape):
                    self.assertIn("試", self.screen(*shape))
        self.assertEqual(edit_window("abc試験", 4, 4), ("c試", 3))
        self.assertEqual(cells(clip(self.d.t.gold("測試案"), 5)), 5)

    def test_mark_uses_full_cell_backgrounds(self):
        for large in (True, False):
            logo = identity(self.d.t, self.h.cfg, 80, large=large)
            for row in logo:
                self.assertIn("\033[48;5;", row)
                self.assertFalse(set("█▀▄").intersection(row))
            self.assertIn("\033[48;5;221m", logo[0])
            self.assertIn("\033[48;5;255m", logo[-1])

    def test_picker_has_four_actions_and_preserves_aliases_and_history(self):
        kb = Keyboard(self.d)
        kb._feed("/")
        self.assertIsNone(kb.poll())
        def actions():
            return [name for name, desc in self.d._matches()]

        self.assertEqual(actions(), ["/findings", "/status", "/pause", "/quit"])
        self.h.pause()
        self.assertEqual(actions(), ["/findings", "/status", "/resume", "/quit"])
        kb._feed("\x1b[B\r/qui\r")
        self.assertEqual(kb.poll(), "/status")
        self.assertIsNone(kb.poll())
        self.assertEqual(self.d.buffer, "/quit")
        kb._keys.append("escape")
        kb.poll()
        self.assertEqual(self.d.buffer, "")
        kb._feed("/q\r")
        self.assertEqual(kb.poll(), "/q")
        kb._feed("\x1b[A\x1b[A\r")
        self.assertEqual(kb.poll(), "/status")

    def test_findings_open_with_enter_and_keep_selection_during_updates(self):
        kb = Keyboard(self.d)
        for n in range(8):
            self.h.bb.add(Artifact("finding", f"Record {n}", {}, Provenance("sample")))
        self.d.navigate("findings")
        self.screen(72, 20)
        kb._feed("\x1b[B\x1b[B")
        kb.poll()
        selected = self.h.bb.recent_artifacts(3)[2]
        self.assertEqual(self.d.record_id, selected.id)
        self.h.bb.add(Artifact("finding", "New arrival", {}, Provenance("sample")))
        self.assertIn(selected.title, self.screen(72, 20))
        kb._feed("\r")
        command = kb.poll()
        self.assertEqual(command, "/inspect " + selected.id)
        self.d.begin_command(command)
        self.app.handle(command)
        self.assertIn(selected.title, self.screen())
        self.d.navigate("escape")
        self.assertEqual(self.d.view, "findings")
        self.assertEqual(self.d.record_id, selected.id)
        self.d.navigate("escape")
        self.assertEqual(self.d.view, "activity")

    def test_scrollback_anchors_and_control_sequences(self):
        for i in range(50):
            self.d.event(Event("plan", f"Entry {i}\033]0;untrusted\a\r\n"))
        self.screen()
        self.d.navigate("up")
        previous = self.screen()
        self.d.event(Event("plan", "While reading"))
        now = self.screen()
        self.assertIn("Entry 28", previous)
        self.assertIn("Entry 28", now)
        self.assertNotIn("While reading", now)
        self.assertNotIn("\033", now)
        self.assertNotIn("\a", now)
        self.d.navigate("escape")
        self.assertIn("While reading", self.screen())

    def test_inspect_and_help_panel_leave_feed_running(self):
        record = self.h.bb.add(Artifact("finding", "Sample", {
            "summary": "Test summary", "evidence": "Source excerpt"
        }, Provenance("literature", tool="sample_literature", source="demo://sample")))
        self.h.bb.set_verdict(record.id, "defer", "Needs verification", .3)
        command = "/inspect " + record.id
        self.d.begin_command(command)
        self.app.handle(command)
        self.d.event(Event("plan", "Continuing in background"))
        screen = self.screen()
        for item in ["Needs verification", "Source excerpt", "demo://sample", "Test summary"]:
            self.assertIn(item, screen)
        self.assertNotIn("Continuing in background", screen)
        self.d.begin_command("/help")
        self.app.handle("/help")
        self.screen(80, 20)
        self.d.navigate("down")
        self.assertGreater(self.d.offset, 0)
        self.d.navigate("escape")
        self.assertIn("Continuing in background", self.screen())

    def test_redraw_updates_only_changed_rows_and_restores_screen(self):
        out = io.StringIO()
        with redirect_stdout(out), patch("mycelia.dashboard.shutil.get_terminal_size",
                                         return_value=os.terminal_size((98, 26))), \
                patch.object(self.h, "snapshot", return_value=self.h.snapshot()):
            self.d.start()
            self.d.draw_bottom(tick=True)
            length = out.tell()
            self.d.draw_bottom(tick=True)
            self.assertEqual(length, out.tell())
            self.d.buffer, self.d.cursor = "/foc", 4
            self.d.draw_bottom(tick=True)
            self.assertIn("/focus", out.getvalue()[length:])
            self.assertNotIn("Research console", out.getvalue()[length:])
            self.d.finish()
        self.assertIn("\033[?1049h", out.getvalue())
        self.assertTrue(out.getvalue().endswith("\033[?1049l"))

    @patch("mycelia.llm.time.sleep")
    def test_step_demo_has_consistent_reviews_and_pinned_followup(self, sleep):
        h = self.h
        h.start(step=True)
        with h._gate:
            self.assertTrue(h._gate.wait_for(lambda: h.snapshot()["phase"] == "paused", timeout=3))
        self.app.drain()
        self.assertEqual(h.bb.stats()["verdicts"], {"admit": 1, "defer": 1, "reject": 1})
        self.assertEqual(h.bb.open_count(), 2)
        self.assertIn("/next", self.screen())
        self.app.handle("/focus citations")
        self.app.handle("/next")
        h.join(3)
        self.assertFalse(h.running)
        self.assertFalse(h.failed)
        self.assertEqual(h.bb.jobs_done, 4)
        self.assertEqual(h.history[-1].role, "literature")
        self.assertEqual(h.history[-1].note, "Sample unchanged")
        self.assertEqual(h.bb.stats()["artifacts"], 3)

    @patch("mycelia.llm.time.sleep")
    def test_plain_text_steers_demo_without_pinning(self, sleep):
        self.app.handle("check the protein link")
        self.h.start()
        self.h.join(3)
        self.assertFalse(self.h.running)
        self.assertEqual([job.role for job in self.h.history], ["target", "clinical"])
        self.assertIsNone(self.h.steering.focus())

    def test_step_rejects_unattended_input(self):
        with patch("sys.stdin", io.StringIO()), redirect_stderr(io.StringIO()), \
                self.assertRaises(SystemExit) as raised:
            main(["--demo", "--step"])
        self.assertEqual(raised.exception.code, 2)

    @patch("mycelia.llm.time.sleep")
    def test_redirected_output_is_clean(self, sleep):
        stream = io.StringIO()
        with patch("sys.stdin", io.StringIO()), redirect_stdout(stream):
            self.assertEqual(main(["--demo", "--run-dir", str(self.app.cfg.run_dir)]), 0)
        self.assertNotIn("\033", stream.getvalue())
        self.assertIn("Run finished", stream.getvalue())
        self.assertIn("Sample unchanged", stream.getvalue())
        self.assertIn("cycles 2", stream.getvalue())
