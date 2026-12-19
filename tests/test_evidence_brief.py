"""The evidence brief: build from a run, exports, project history and refresh diff."""

import csv
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

from mycelia import evidence_brief as eb
from mycelia import projects as pj
from mycelia.blackboard import Artifact, Provenance
from mycelia.evidence import EvidenceRecord
from mycelia.resume import ReplayState


def state(answer="supported", against=(), extra_records=(), stance="for", conclusion=True, demo=False):
    rec = EvidenceRecord.from_dict({
        "id": "ev-NCT00783718", "source_type": "trial", "citation": "GEMINI 1 (NCT00783718)",
        "url": "https://clinicaltrials.gov/study/NCT00783718", "version": "2014", "entities": {},
        "scope": "", "excerpt": "Clinical remission at week 52: p < 0.0001", "excerpt_field": "primary",
        "stance": stance, "stance_basis": "posted p-value", "completed": "2012-03"})
    s = ReplayState(run_dir=Path("/tmp/runs/20261214-000000-abcd"), goal="Is ITGB7 a valid drug target for ulcerative colitis?",
                    demo=demo, provider="openai")
    s.evidence = {rec.id: rec}
    for r in extra_records:
        s.evidence[r.id] = r
    art = Artifact(kind="finding", title="Vedolizumab approved for UC", data={"summary": "<b>approved</b> 2014"},
                   provenance=Provenance(agent="clinical", tool="pubmed_search", source="PMID: 23964932"), id="find-0001")
    art.verdict, art.verdict_reason = "admit", "matches source"
    rej = Artifact(kind="finding", title="Rejected", data={}, provenance=Provenance(agent="x", tool="t"), id="find-0002")
    rej.verdict = "reject"
    s.artifacts = {a.id: a for a in (art, rej)}
    if conclusion:
        s.conclusion = {"answer": answer, "status": "accepted", "statement": "Vedolizumab works in UC.",
                        "for": ["ev-NCT00783718", "find-0001"], "against": list(against), "reason": "",
                        "balance": {"for": "ev-NCT00783718"}, "missing": ["no label found for X"]}
    return s


class BuildTest(unittest.TestCase):
    def test_sections_and_cited_ids(self):
        b = eb.build(state())
        self.assertEqual(b["schema"], eb.SCHEMA)
        self.assertEqual(b["decision"]["label"], "Supported")
        self.assertEqual([e["id"] for e in b["evidence_for"]], ["ev-NCT00783718", "find-0001"])
        self.assertTrue(b["evidence_for"][0]["strongest"])
        ids = [e["id"] for e in b["appendix"]]
        self.assertEqual(ids, ["ev-NCT00783718", "find-0001"])      # rejected finding left out
        self.assertEqual(b["appendix"][1]["url"], "https://pubmed.ncbi.nlm.nih.gov/23964932/")
        self.assertIn("no label found for X", b["gaps"])
        self.assertEqual(b["review"]["status"], "not reviewed")

    def test_unknown_cited_id_is_a_gap(self):
        b = eb.build(state(against=["ev-PMID-1"]))
        self.assertFalse(b["evidence_against"][0]["found"])
        self.assertTrue(any("ev-PMID-1" in g for g in b["gaps"]))

    def test_no_conclusion_and_demo_label(self):
        b = eb.build(state(conclusion=False, demo=True))
        self.assertEqual(b["decision"]["status"], "missing")
        self.assertEqual(b["mode"], "demo")
        self.assertIn("Not evidence", eb.to_html(b))

    def test_guided_goal(self):
        self.assertEqual(eb.guided_goal(" IL23R ", "Crohn's  disease"), "Is IL23R a valid drug target for Crohn's disease?")
        with self.assertRaises(ValueError):
            eb.guided_goal("IL23R", "")


class ExportTest(unittest.TestCase):
    def setUp(self):
        self.b = eb.build(state())

    def test_html_escapes_links_and_prints(self):
        h = eb.to_html(self.b)
        self.assertIn('<tr id="ev-NCT00783718">', h)
        self.assertIn('href="#find-0001"', h)
        self.assertIn('href="https://clinicaltrials.gov/study/NCT00783718"', h)
        self.assertNotIn("<b>approved</b>", h)
        self.assertIn("@media print", h)
        self.assertIn("prefers-reduced-motion", h)

    def test_html_drops_unsafe_urls(self):
        self.b["appendix"][0]["url"] = "javascript:alert(1)"
        self.assertNotIn("javascript:", eb.to_html(self.b))

    def test_markdown_csv_json(self):
        md = eb.to_markdown(self.b)
        self.assertIn("**Supported.**", md)
        self.assertIn("[ev-NCT00783718](#ev-NCT00783718)", md)
        rows = list(csv.DictReader(io.StringIO(eb.to_csv(self.b))))
        self.assertEqual([r["id"] for r in rows], ["ev-NCT00783718", "find-0001"])
        self.assertEqual(rows[0]["cited"], "for")
        self.assertEqual(json.loads(eb.to_json(self.b))["goal"], self.b["goal"])
        with self.assertRaises(ValueError):
            eb.export(self.b, "pdf")


class DiffTest(unittest.TestCase):
    def test_added_removed_changed_and_answer(self):
        old = eb.build(state())
        new_rec = EvidenceRecord.from_dict({"id": "ev-PMID-9", "source_type": "paper", "citation": "x", "url": "",
                                           "version": "", "entities": {}, "scope": "", "excerpt": "e",
                                           "excerpt_field": "", "stance": "against", "stance_basis": ""})
        new = eb.build(state(answer="unclear", stance="neutral", extra_records=[new_rec]))
        d = eb.diff(old, new)
        self.assertEqual(d["added"], ["ev-PMID-9"])
        self.assertEqual(d["removed"], [])
        self.assertEqual(d["changed"], [{"id": "ev-NCT00783718", "fields": ["stance"]}])
        self.assertEqual(d["answer"], {"from": "supported", "to": "unclear"})
        self.assertIn("Answer changed from supported to unclear", eb.change_lines(d))
        self.assertEqual(eb.change_lines(eb.diff(old, old)), ["No evidence changed."])


class ProjectTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name) / "projects"
        self.runs = Path(self.tmp.name) / "runs"

    def tearDown(self):
        self.tmp.cleanup()

    def demo_run(self):
        from mycelia.config import Config
        from mycelia.loop import Harness
        h = Harness("Is IL23R a valid drug target for Crohn's disease?",
                    Config.load(provider="mock", demo=True, max_cycles=1, run_dir=self.runs))
        h.start()
        h._thread.join(60)
        return h.run_dir

    def test_versions_notes_and_refresh(self):
        p = pj.create(self.base, "Is IL23R a valid drug target for Crohn's disease?", target="IL23R",
                      disease="Crohn's disease")
        self.assertEqual(p["id"], "il23r-crohn-s-disease")
        self.assertEqual(pj.create(self.base, p["goal"], target="IL23R", disease="Crohn's disease")["id"], p["id"])
        r1, r2 = self.demo_run(), self.demo_run()
        v1 = pj.save_version(self.base, p["id"], r1)
        self.assertEqual((v1["v"], v1["changes"]), (1, None))
        with self.assertRaises(ValueError):
            pj.save_version(self.base, p["id"], r1)
        v2 = pj.save_version(self.base, p["id"], r2)
        self.assertEqual(v2["v"], 2)
        self.assertIn("added", v2["changes"])
        b2 = pj.brief(self.base, p["id"])
        some_id = b2["appendix"][0]["id"]
        pj.add_note(self.base, p["id"], "source checked", evidence_id=some_id, status="reviewed", author="KP")
        with self.assertRaises(ValueError):
            pj.add_note(self.base, p["id"], "x", evidence_id="ev-nope")
        with self.assertRaises(ValueError):
            pj.add_note(self.base, p["id"], "x", status="approved")
        b2 = pj.brief(self.base, p["id"])
        self.assertEqual(b2["review"]["status"], "reviewed")
        self.assertEqual(b2["review"]["notes"][0]["evidence_id"], some_id)
        self.assertEqual(pj.brief(self.base, p["id"], 1)["review"], {"status": "not reviewed", "notes": []})
        listed = pj.list_all(self.base)
        self.assertEqual((listed[0]["versions"], listed[0]["reviewed"]), (2, "reviewed"))
        self.assertIn("Changes since the last version", eb.to_html(b2))

    def test_bad_ids_rejected(self):
        for bad in ("../x", "", "A", "a/b"):
            with self.assertRaises(ValueError):
                pj.load(self.base, bad)

    def test_root_env_override(self):
        os.environ["MYCELIA_PROJECTS"] = str(self.base)
        try:
            self.assertEqual(pj.root(self.runs), self.base)
        finally:
            del os.environ["MYCELIA_PROJECTS"]
        self.assertEqual(pj.root(self.runs).name, "projects")


if __name__ == "__main__":
    unittest.main()


class RegressionTest(unittest.TestCase):
    def test_saved_note_not_repeated(self):
        from mycelia.blackboard import conclusion_view
        c = {"answer": "unclear", "status": "accepted", "reason": "no decisive answer claimed",
             "note": "Supported without opposing record.",
             "followup": {"gap": "g", "ran": False, "reason": "not enough budget left"}}
        first = conclusion_view(c)["note"]
        again = conclusion_view({**c, "note": first})["note"]
        self.assertEqual(first, again)
        self.assertEqual(again.count("Review: no decisive answer claimed"), 1)
        self.assertEqual(again.count("Follow-up"), 1)

    def test_mock_model_is_not_live(self):
        s = state()
        s.provider = "mock"
        b = eb.build(s)
        self.assertEqual(b["mode"], "mock")
        self.assertIn("Not evidence", b["mode_text"])


class PrintablePageTest(unittest.TestCase):
    def test_csp_allows_only_the_search_script(self):
        import base64, hashlib, re
        from mycelia.webui import BRIEF_CSP, REPORT_CSP
        h = eb.to_html(eb.build(state()))
        scripts = re.findall(r"<script>(.*?)</script>", h, re.S)
        self.assertEqual(len(scripts), 1)
        digest = base64.b64encode(hashlib.sha256(scripts[0].encode("utf-8")).digest()).decode()
        self.assertIn(f"script-src 'sha256-{digest}'", BRIEF_CSP)
        self.assertTrue(BRIEF_CSP.startswith(REPORT_CSP))
        self.assertNotIn("unsafe-inline'; script", BRIEF_CSP.replace("style-src 'unsafe-inline'", ""))
