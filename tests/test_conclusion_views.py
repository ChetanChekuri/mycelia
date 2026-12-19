"""One checked conclusion reads the same in every view.

A fixture conclusion (downgraded, with cited ids and a blocking problem) goes
through a real demo run. The CLI output, the dashboard, the Markdown and HTML
reports, the logged event, the browser UI and a resumed run must all show the
same label, statement, ids, blocking problem and note.
"""

import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mycelia import blackboard
from mycelia.blackboard import conclusion_markdown, conclusion_view

FIXTURE = {"answer": "unclear", "proposed": "supported", "status": "downgraded",
           "statement": "Anti-NGF antibodies reduced osteoarthritis pain in phase 3 trials.",
           "for": ["find-0002"], "against": ["find-0003"],
           "blocking": "FDA declined approval after joint safety findings",
           "reason": "supported despite a blocking problem: FDA declined approval"}
NOTE = "Proposed Supported, downgraded to Unclear: supported despite a blocking problem: FDA declined approval"


def plain(text):
    return re.sub(r"\x1b\[[0-9;]*m", "", text)


class ViewTest(unittest.TestCase):
    def test_view_fields(self):
        v = conclusion_view(FIXTURE)
        self.assertEqual((v["label"], v["note"], v["blocking"]), ("Unclear", NOTE, FIXTURE["blocking"]))

    def test_legacy_conclusion_without_blocking_or_status(self):
        v = conclusion_view({"answer": "supported", "statement": "s"})
        self.assertEqual((v["label"], v["blocking"], v["note"], v["for"]), ("Supported", "", "", []))
        self.assertIsNone(conclusion_view(None))
        self.assertEqual(conclusion_view({"answer": "weird"})["label"], "Unclear")

    def test_markdown_lists_every_field(self):
        md = "\n".join(conclusion_markdown(FIXTURE))
        for part in ("**Unclear.**", FIXTURE["statement"], "`find-0002`", "`find-0003`",
                     "blocking problem: " + FIXTURE["blocking"], NOTE):
            self.assertIn(part, md)


class EveryViewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def run_cli(self, *args):
        from mycelia.cli import main
        out = io.StringIO()
        with mock.patch("mycelia.loop.Concluder.conclude", return_value=dict(FIXTURE)), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            try:
                main(["--demo", "--plain", "--no-color", "--cycles", "1", "--run-dir", str(self.root), *args])
            except SystemExit:
                pass
        return plain(out.getvalue())

    def run_dir(self):
        (d,) = [p.parent for p in self.root.rglob("events.jsonl")]
        return d

    def assert_all_fields(self, text, where):
        for part in ("Unclear", FIXTURE["statement"], "find-0002", "find-0003", FIXTURE["blocking"]):
            self.assertIn(part, " ".join(text.split()), f"{where} is missing {part!r}")
        self.assertIn("downgraded to Unclear", " ".join(text.split()), where)

    def test_cli_reports_and_event_agree(self):
        out = self.run_cli()
        self.assert_all_fields(out, "CLI output")
        d = self.run_dir()
        self.assert_all_fields((d / "report.md").read_text(encoding="utf-8"), "report.md")
        html = (d / "report.html").read_text(encoding="utf-8")
        self.assert_all_fields(re.sub(r"<[^>]+>", " ", html), "report.html")
        events = [json.loads(l) for l in (d / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        (ev,) = [e for e in events if e["kind"] == "conclusion"]
        self.assertEqual((ev["label"], ev["note"], ev["blocking"]), ("Unclear", NOTE, FIXTURE["blocking"]))
        self.assertEqual((ev["for"], ev["against"]), (["find-0002"], ["find-0003"]))

    def test_resume_keeps_the_conclusion(self):
        from mycelia import resume as R
        from mycelia.blackboard import Blackboard
        self.run_cli()
        d = self.run_dir()
        state = R.load(d)
        bb = Blackboard.__new__(Blackboard)
        bb._lock = __import__("threading").RLock()
        bb._claims, bb._observations, bb.artifacts = {}, set(), {}
        R.restore_board(bb, state)
        self.assertEqual(conclusion_view(bb.conclusion), conclusion_view(dict(FIXTURE, label="Unclear", note=NOTE)))

    def test_dashboard_shows_every_field(self):
        from mycelia.dashboard import Dashboard
        from mycelia.loop import Event
        from mycelia.ui import Theme
        dash = Dashboard.__new__(Dashboard)
        dash.t, dash.page_width, dash.view, dash.offset, dash.panel, dash.feed, dash.refresh_at = \
            Theme(enabled=False), 100, "activity", 0, None, [], 0.0
        dash.event(Event(kind="conclusion", text=FIXTURE["statement"], data=dict(FIXTURE, label="Unclear", note=NOTE)))
        self.assert_all_fields("\n".join(plain(r[0]) for r in dash.feed), "dashboard")

    def test_browser_ui_reads_the_shared_fields(self):
        js = (Path(blackboard.__file__).with_name("webui_static") / "app.js").read_text(encoding="utf-8")
        case = js[js.index('case "conclusion"'):]
        case = case[: case.index("break;")]
        for field in ("d.label", "d.note", "d.blocking", "d.for", "d.against", "d.statement"):
            self.assertIn(field, case)


if __name__ == "__main__":
    unittest.main()
