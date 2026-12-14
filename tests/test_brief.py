"""Question to research brief: templates, planner path, and every view."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mycelia.brief import (BRIEF_VERSION, Brief, brief_lines, brief_markdown, from_planner,
                           read_question)

TODAY = "2026-12-14"
IL23R = "Is IL23R a valid drug target for Crohn's disease?"


class TemplateTest(unittest.TestCase):
    def test_il23r_keeps_question_and_labels_sources(self):
        b = read_question(IL23R, TODAY)
        self.assertEqual((b.question, b.path, b.version), (IL23R, "template:target_validity", BRIEF_VERSION))
        self.assertEqual((b.values["target"], b.sources["target"]), ("IL23R", "question"))
        self.assertEqual((b.values["disease"], b.sources["disease"]), ("Crohn's disease", "question"))
        for name in ("population", "region", "evidence_cutoff", "mechanism", "comparison"):
            self.assertEqual(b.sources[name], "assumption", name)
        self.assertEqual(b.values["evidence_cutoff"], TODAY)
        self.assertTrue(b.assumptions)

    def test_il23r_tracks_direct_evidence_apart_from_pathway(self):
        b = read_question(IL23R, TODAY)
        self.assertTrue(any("apart from evidence on its pathway" in c and "IL23A" in c for c in b.required_checks))
        self.assertTrue(any("rather than on IL23R itself" in s for s in b.seeds))

    def test_variants(self):
        for q, target, disease in (
                ("IL23R as a therapeutic target in Crohn disease", "IL23R", "Crohn disease"),
                ("Could targeting IL23R treat Crohn's disease?", "IL23R", "Crohn's disease"),
                ("Should we target IL23R in Crohn's disease?", "IL23R", "Crohn's disease"),
                ("Is IL23R a valid drug target for type 2 diabetes?", "IL23R", "type 2 diabetes"),
                ("Is there clinical evidence that DPP4 is a valid drug target for type 2 diabetes mellitus?",
                 "DPP4", "type 2 diabetes mellitus")):
            b = read_question(q, TODAY)
            self.assertIsNotNone(b, q)
            self.assertEqual((b.values["target"], b.values["disease"], b.question), (target, disease, q))

    def test_drug_template(self):
        b = read_question("Does tanezumab work for osteoarthritis pain?", TODAY)
        self.assertEqual((b.path, b.values["drug"], b.values["disease"]),
                         ("template:drug_efficacy", "tanezumab", "osteoarthritis pain"))

    def test_ambiguous_or_open_questions_go_to_the_planner(self):
        for q in ("Is p40 a good target for Crohn's?", "What are promising targets for IPF?",
                  "Compare IL23R and IL12B as targets in Crohn's disease and psoriasis"):
            self.assertIsNone(read_question(q, TODAY), q)


class PlannerTest(unittest.TestCase):
    def test_fields_not_in_question_are_assumptions(self):
        q = "Is p40 a good target for Crohn's?"
        b = from_planner(q, {"decision": "is p40 a good target", "target": "IL12B (p40)",
                             "disease": "Crohn's", "region": "United States", "assumed": ["target"],
                             "required_checks": ["approved anti-p40 drugs"], "questions": ["a?", "b?"]}, TODAY)
        self.assertEqual(b.path, "planner")
        self.assertEqual(b.sources["target"], "assumption")
        self.assertEqual(b.sources["disease"], "question")
        self.assertEqual(b.sources["region"], "assumption")
        self.assertEqual(b.seeds, ["a?", "b?"])
        self.assertEqual(b.question, q)

    def test_bad_reply_still_gives_a_brief(self):
        b = from_planner("What now?", None, TODAY)
        self.assertEqual((b.path, b.values["decision"], b.seeds), ("planner-fallback", "What now?", []))

    def test_round_trip_and_markdown(self):
        b = read_question(IL23R, TODAY)
        d = Brief.from_dict(json.loads(json.dumps(b.to_dict()))).to_dict()
        self.assertEqual(d, b.to_dict())
        md = "\n".join(brief_markdown(d))
        self.assertIn("## Research brief", md)
        self.assertIn(f"> {IL23R}", md)
        self.assertIn("| Target | IL23R | question |", md)

    def test_simple_lookup_skips_the_planner_call(self):
        from mycelia.agents import Orchestrator
        client = mock.Mock()
        b = Orchestrator(client, mock.Mock(model_plan="m")).read_brief(IL23R)
        self.assertEqual(b.path, "template:target_validity")
        client.complete.assert_not_called()

    def test_unclear_question_uses_one_planner_call(self):
        from mycelia.agents import Orchestrator
        from mycelia.llm import Completion
        client = mock.Mock()
        client.complete.return_value = Completion(text=json.dumps({"disease": "IPF", "questions": ["x?"]}))
        b = Orchestrator(client, mock.Mock(model_plan="m")).read_brief("What are promising targets for IPF?")
        self.assertEqual((b.path, b.seeds, client.complete.call_count), ("planner", ["x?"], 1))


class RunTest(unittest.TestCase):
    def run_once(self, goal, **over):
        from mycelia.config import Config
        from mycelia.loop import Harness
        tmp = tempfile.mkdtemp()
        cfg = Config.load(provider="mock", max_cycles=1, run_dir=Path(tmp), **over)
        with mock.patch.object(Harness, "_cycle", lambda self: self._stop.set()), \
                mock.patch("mycelia.agents.Orchestrator.seed", return_value=["fallback seed?"]) as seed:
            h = Harness(goal, cfg)
            h.start()
            h._thread.join(60)
        events = [json.loads(l) for l in (h.run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        return h, events, seed

    def test_brief_is_logged_shown_and_used_for_seeds(self):
        h, events, seed = self.run_once(IL23R)
        (ev,) = [e for e in events if e["kind"] == "brief"]
        self.assertEqual((ev["question"], ev["path"]), (IL23R, "template:target_validity"))
        seed.assert_not_called()
        opened = [e["text"] for e in events if e["kind"] == "question_open"]
        self.assertIn("Which drugs act directly on IL23R, and is any approved for Crohn's disease?", opened)
        md = h.report_path.read_text(encoding="utf-8")
        self.assertIn("## Research brief", md)
        self.assertIn("| Target | IL23R | question |", md)
        html = h.report_path.with_suffix(".html")
        if html.exists():
            self.assertIn('class="brief"', html.read_text(encoding="utf-8"))
        from mycelia import resume as R
        self.assertEqual(R.load(h.run_dir).brief["values"]["target"], "IL23R")

    def test_off_keeps_the_old_path(self):
        h, events, seed = self.run_once(IL23R, brief="off")
        self.assertFalse([e for e in events if e["kind"] == "brief"])
        seed.assert_called_once()

    def test_views_render_the_brief(self):
        from mycelia.dashboard import Dashboard
        from mycelia.loop import Event
        from mycelia.ui import Theme
        d = read_question(IL23R, TODAY).to_dict()
        dash = Dashboard.__new__(Dashboard)
        dash.t, dash.page_width, dash.view, dash.offset, dash.panel, dash.feed, dash.refresh_at = \
            Theme(enabled=False), 100, "activity", 0, None, [], 0.0
        dash.event(Event(kind="brief", text="", data=d))
        text = "\n".join(r[0] for r in dash.feed)
        self.assertIn("Target: IL23R", text)
        self.assertIn("(assumption)", text)
        js = (Path(__file__).resolve().parents[1] / "mycelia/webui_static/app.js").read_text(encoding="utf-8")
        self.assertIn('case "brief"', js)
        self.assertEqual(brief_lines(d)[0][0], "Decision")


if __name__ == "__main__":
    unittest.main()
