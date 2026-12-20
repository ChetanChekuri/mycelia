"""The run ends with one answer to its goal, drawn only from admitted findings."""

import json
import tempfile
import unittest
from pathlib import Path

from mycelia.agents import Concluder
from mycelia.blackboard import Artifact, Blackboard, Provenance
from mycelia.llm import Completion

GOAL = "Is there clinical evidence that TNF is a valid drug target for Crohn disease?"


class FakeClient:
    """Returns scripted replies in order and records what it was sent."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.sent = []

    def complete(self, messages, **kw):
        self.sent.append(messages)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return Completion(text=json.dumps(reply) if isinstance(reply, dict) else reply)


class Cfg:
    model_crit = "m"


class ConcluderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.bb = Blackboard(GOAL, Path(self.tmp.name))

    def tearDown(self):
        self.bb.close()
        self.tmp.cleanup()

    def add(self, title, verdict="admit", grounded=True):
        a = self.bb.add_once(Artifact(
            kind="finding", title=title, data={"summary": f"{title} summary"},
            provenance=Provenance(agent="clinical", tool="pubmed_search" if grounded else "model_assertion",
                                  source="https://pubmed.ncbi.nlm.nih.gov/17634459/" if grounded else "")))
        a.verdict = verdict
        return a.id

    def conclude(self, *replies):
        client = FakeClient(*replies)
        return Concluder(client, Cfg()).conclude(self.bb), client

    def test_accepted_answer_cites_admitted_findings(self):
        a = self.add("CLASSIC-I remission")
        out, client = self.conclude(
            {"answer": "supported", "statement": "Anti-TNF trials met their endpoints.", "for": [a], "against": []},
            {"verdict": "admit", "reason": "Follows from the cited trial."})
        self.assertEqual((out["answer"], out["status"], out["for"]), ("supported", "accepted", [a]))
        self.assertEqual(len(client.sent), 2)
        self.assertIn(f"[{a}] CLASSIC-I remission", client.sent[0][1]["content"])

    def test_decisive_gap_is_kept_only_when_named(self):
        a = self.add("Phase 2 signal")
        out, _ = self.conclude(
            {"answer": "unclear", "statement": "Phase 2 only.", "for": [a], "against": [],
             "decisive_gap": "  What did the phase 3 trial report? "},
            {"verdict": "admit", "reason": "ok"})
        self.assertEqual(out.get("decisive_gap"), "What did the phase 3 trial report?")
        out, _ = self.conclude(
            {"answer": "unclear", "statement": "Phase 2 only.", "for": [a], "against": [], "decisive_gap": "none"},
            {"verdict": "admit", "reason": "ok"})
        self.assertNotIn("decisive_gap", out)

    def test_only_admitted_grounded_findings_are_shown(self):
        a = self.add("Admitted")
        d = self.add("Deferred", verdict="defer")
        u = self.add("Ungrounded", grounded=False)
        _, client = self.conclude({"answer": "unclear", "statement": "Too thin.", "for": [], "against": []})
        prompt = client.sent[0][1]["content"]
        self.assertIn(a, prompt)
        self.assertNotIn(d, prompt)
        self.assertNotIn(u, prompt)

    def test_uncited_or_unknown_ids_downgrade(self):
        self.add("Admitted")
        d = self.add("Deferred", verdict="defer")
        out, client = self.conclude(
            {"answer": "supported", "statement": "Yes.", "for": [d, "find-9999"], "against": []})
        self.assertEqual((out["answer"], out["status"], out["proposed"]), ("unclear", "downgraded", "supported"))
        self.assertEqual(out["for"], [])
        self.assertEqual(len(client.sent), 1)  # no review call for a failed check

    def test_review_rejection_downgrades(self):
        a = self.add("Single citation")
        out, _ = self.conclude(
            {"answer": "supported", "statement": "TNF is validated.", "for": [a], "against": []},
            {"verdict": "reject", "reason": "A citation alone does not show efficacy."})
        self.assertEqual((out["answer"], out["status"]), ("unclear", "downgraded"))
        self.assertIn("citation alone", out["reason"])

    def test_review_rejection_gets_one_revision_before_downgrade(self):
        a = self.add("Single citation")
        out, client = self.conclude(
            {"answer": "supported", "statement": "TNF is validated.", "for": [a], "against": []},
            {"verdict": "reject", "reason": "Statement is broader than the cited finding."},
            {"answer": "supported", "statement": "The cited finding supports TNF in Crohn disease.",
             "for": [a], "against": []},
            {"verdict": "admit", "reason": "Revised statement follows from the cited finding."})
        self.assertEqual((out["answer"], out["status"]), ("supported", "accepted"))
        self.assertTrue(out.get("revised"))
        self.assertEqual(len(client.sent), 4)
        self.assertIn("reviewer rejected", client.sent[2][-1]["content"])
        self.assertIn("must be cited", client.sent[2][-1]["content"])

    def test_review_rejection_still_downgrades_if_revision_rejected(self):
        a = self.add("Single citation")
        out, client = self.conclude(
            {"answer": "supported", "statement": "TNF is validated.", "for": [a], "against": []},
            {"verdict": "reject", "reason": "Citation alone does not show efficacy."},
            {"answer": "supported", "statement": "TNF still validated.", "for": [a], "against": []},
            {"verdict": "reject", "reason": "Still overstates the citation."})
        self.assertEqual((out["answer"], out["status"]), ("unclear", "downgraded"))
        self.assertIn("Still overstates", out["reason"])
        self.assertEqual(len(client.sent), 4)

    def test_benefit_with_blocking_problem_is_unclear(self):
        eff = self.add("Tanezumab phase 3 pain improvement")
        hold = self.add("FDA clinical hold for joint safety")
        out, client = self.conclude(
            {"answer": "supported", "statement": "Trials improved pain.", "for": [eff], "against": [hold],
             "blocking": f"clinical hold for rapidly progressive osteoarthritis ({hold})"})
        self.assertEqual((out["answer"], out["status"], out["proposed"]), ("unclear", "downgraded", "supported"))
        self.assertIn("blocking problem", out["reason"])
        self.assertIn(hold, out["blocking"])
        self.assertEqual(len(client.sent), 1)  # decided without a review call
        self.assertIn("Benefit alone is not enough", client.sent[0][0]["content"])

    def test_no_blocking_problem_keeps_supported(self):
        a = self.add("Adalimumab approved for Crohn disease")
        for none in ("none", "None.", "", None):
            reply = {"answer": "supported", "statement": "Approved anti-TNF.", "for": [a], "against": []}
            if none is not None:
                reply["blocking"] = none
            out, _ = self.conclude(reply, {"verdict": "admit", "reason": "Approval cited."})
            self.assertEqual((out["answer"], out["status"]), ("supported", "accepted"))
            self.assertNotIn("blocking", out)

    def test_blocking_problem_does_not_touch_not_supported(self):
        a = self.add("Darapladib phase 3 failed")
        out, _ = self.conclude(
            {"answer": "not_supported", "statement": "Phase 3 failed.", "for": [], "against": [a],
             "blocking": "development discontinued"},
            {"verdict": "admit", "reason": "Failed trial cited."})
        self.assertEqual((out["answer"], out["status"]), ("not_supported", "accepted"))

    def test_bad_reply_and_no_evidence(self):
        out, _ = self.conclude()
        self.assertEqual((out["answer"], out["status"]), ("unclear", "no_evidence"))
        self.add("Something")
        out, _ = self.conclude("not json at all")
        self.assertEqual((out["answer"], out["status"]), ("unclear", "downgraded"))

    def test_unclear_needs_no_review(self):
        self.add("Something")
        out, client = self.conclude({"answer": "Not applicable", "statement": "Open goal.", "for": [], "against": []})
        self.assertEqual((out["answer"], out["status"]), ("not_applicable", "accepted"))
        self.assertEqual(len(client.sent), 1)


class RunEndToEnd(unittest.TestCase):
    def run_demo(self, **over):
        from mycelia.config import Config
        from mycelia.loop import Harness
        tmp = tempfile.mkdtemp()
        cfg = Config.load(provider="mock", demo=True, max_cycles=1, run_dir=Path(tmp), **over)
        h = Harness("Check the sample records", cfg)
        h.start()
        h._thread.join(60)
        events = [json.loads(l) for l in (h.run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        return h, events

    def test_conclusion_is_logged_and_reported(self):
        h, events = self.run_demo()
        kinds = [e["kind"] for e in events]
        self.assertIn("conclusion", kinds)
        self.assertLess(kinds.index("conclusion"), kinds.index("run_stop"))
        self.assertIn("## Conclusion", h.report_path.read_text(encoding="utf-8"))
        html = h.report_path.with_suffix(".html")
        if html.exists():
            self.assertIn('class="conclusion', html.read_text(encoding="utf-8"))

    def test_scorer_prefers_the_conclusion(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
        import score
        item = {"target": {"symbol": "TNF"}, "disease": "Crohn disease"}
        events = [{"kind": "conclusion", "answer": "not_supported"}, {"kind": "run_stop"}]
        self.assertEqual(score.analyse_run(events, item)["verdict"], "not_supported")
        self.assertEqual(score.analyse_run(events, item)["method"], "conclusion")
        events[0]["answer"] = "not_applicable"
        self.assertEqual(score.analyse_run(events, item)["verdict"], "unclear")
        self.assertEqual(score.analyse_run([{"kind": "run_stop"}], item)["method"], "keywords")


if __name__ == "__main__":
    unittest.main()
