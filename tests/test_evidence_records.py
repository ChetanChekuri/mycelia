"""Compact evidence records: one trial travels from lookup to a cited claim by id."""

import json
import tempfile
import unittest
from pathlib import Path

from mycelia.agents import Concluder, EvidenceCheck
from mycelia.blackboard import Blackboard
from mycelia.evidence import EvidenceRecord, check_scope, merge, trial_record
from mycelia.llm import Completion
from mycelia.tools.registry import ToolResult

GOAL = "Is ITGB7 a valid drug target for ulcerative colitis?"


def study(nct="NCT01234567", status="COMPLETED", results=False, conditions=("Ulcerative Colitis",),
          ages=("ADULT", "OLDER_ADULT"), why="", updated="2024-01-01", p=None):
    s = {"protocolSection": {
            "identificationModule": {"nctId": nct, "briefTitle": "Vedolizumab in UC"},
            "statusModule": {"overallStatus": status, "whyStopped": why,
                             "lastUpdatePostDateStruct": {"date": updated}},
            "conditionsModule": {"conditions": list(conditions)},
            "designModule": {"phases": ["PHASE3"], "enrollmentInfo": {"count": 895}},
            "armsInterventionsModule": {"interventions": [{"name": "Vedolizumab"}, {"name": "Placebo"}],
                                        "armGroups": [{"label": "Vedolizumab", "type": "EXPERIMENTAL",
                                                       "interventionNames": ["Biological: Vedolizumab"]}]},
            "outcomesModule": {"primaryOutcomes": [{"measure": "Clinical remission at week 52", "timeFrame": "Week 52"}]},
            "eligibilityModule": {"stdAges": list(ages)}},
         "hasResults": results}
    if results:
        s["resultsSection"] = {
            "outcomeMeasuresModule": {"outcomeMeasures": [
                {"type": "PRIMARY", "title": "Clinical remission at week 52", "analyses": [{"pValue": p or "<0.001"}]}]},
            "adverseEventsModule": {"eventGroups": [{"title": "Vedolizumab", "seriousNumAffected": 30, "seriousNumAtRisk": 300}]}}
    return s


class RecordTest(unittest.TestCase):
    def test_registered_completed_and_results_posted_are_separate(self):
        posted = trial_record(study(results=True))
        self.assertEqual((posted.id, posted.registered, posted.completed, posted.results_posted),
                         ("ev-NCT01234567", True, True, True))
        self.assertEqual(posted.endpoints[0]["p"], "<0.001")
        self.assertEqual(posted.harms[0]["serious"], 30)
        self.assertEqual(posted.stance, "unknown")      # posted results must be read, not assumed
        running = trial_record(study(status="RECRUITING"))
        self.assertEqual((running.completed, running.results_posted, running.stance), (False, False, "neutral"))

    def test_completed_trial_without_results_is_not_evidence_of_benefit(self):
        r = trial_record(study(results=False))
        self.assertEqual((r.completed, r.results_posted, r.stance), (True, False, "neutral"))
        self.assertIn("no results posted", r.stance_basis)

    def test_stopped_for_futility_is_against_and_quoted(self):
        r = trial_record(study(status="TERMINATED", why="Stopped for futility at interim analysis"))
        self.assertEqual((r.stance, r.excerpt_field), ("against", "why stopped"))
        self.assertIn("futility", r.excerpt)
        biz = trial_record(study(status="TERMINATED", why="Sponsor business decision"))
        self.assertEqual(biz.stance, "neutral")

    def test_irrelevant_real_citation_is_flagged(self):
        r = trial_record(study(conditions=("Plaque Psoriasis",)))
        self.assertTrue(check_scope(r, "ulcerative colitis"))
        self.assertFalse(check_scope(trial_record(study()), "ulcerative colitis"))

    def test_wrong_population_is_flagged(self):
        kids = trial_record(study(ages=("CHILD",)))
        self.assertIn("children only", check_scope(kids, "ulcerative colitis"))
        self.assertFalse(check_scope(kids, "ulcerative colitis", population="children aged 2 to 17"))
        adults = trial_record(study())
        self.assertTrue(check_scope(adults, "ulcerative colitis", population="paediatric patients"))

    def test_duplicate_study_is_one_record(self):
        tmp = tempfile.TemporaryDirectory()
        bb = Blackboard(GOAL, Path(tmp.name))
        try:
            a = bb.add_evidence(trial_record(study(updated="2023-01-01")))
            b = bb.add_evidence(trial_record(study(results=True, updated="2024-06-01")))
            self.assertEqual((a, b, len(bb.evidence)), ("ev-NCT01234567", "ev-NCT01234567", 1))
            self.assertTrue(bb.evidence[a].results_posted)
            merged = merge(trial_record(study(results=True, updated="2024-06-01")), trial_record(study(updated="2023-01-01")))
            self.assertTrue(merged.results_posted)
            self.assertEqual(merged.version, "2024-06-01")
        finally:
            bb.close()
            tmp.cleanup()

    def test_resume_restores_records(self):
        from mycelia import resume as R
        tmp = tempfile.TemporaryDirectory()
        try:
            bb = Blackboard(GOAL, Path(tmp.name))
            bb.add_evidence(trial_record(study(results=True)))
            bb.close()
            state = R.load(Path(tmp.name))
            self.assertEqual(state.evidence["ev-NCT01234567"], trial_record(study(results=True)))
        finally:
            tmp.cleanup()

    def test_round_trip(self):
        r = trial_record(study(results=True))
        self.assertEqual(EvidenceRecord.from_dict(json.loads(json.dumps(r.to_dict()))), r)


class FakeRegistry:
    def __init__(self, studies):
        self.studies, self.calls = studies, []

    def call(self, name, args):
        self.calls.append((name, dict(args)))
        if name == "chembl_drug_mechanisms":
            r = ToolResult(ok=True, summary="ChEMBL: vedolizumab acts on the complex integrin alpha-4/beta-7; approved for UC.",
                           source="https://www.ebi.ac.uk/chembl/", data={"hits": [{"title": "VEDOLIZUMAB", "indication_phase": 4, "max_phase": 4}]})
        elif name == "clinicaltrials_search":
            r = ToolResult(ok=True, summary="2 trials", source="https://clinicaltrials.gov/search",
                           data={"trials": [{"nct": n} for n in self.studies]})
        elif name == "clinicaltrials_study":
            s = self.studies.get(args["nct"])
            rec = trial_record(s) if s else None
            r = ToolResult(ok=bool(rec), summary=rec.line() if rec else "", data={"record": rec.to_dict()} if rec else {},
                           source=rec.url if rec else "", error="" if rec else "no study")
        else:
            r = ToolResult(ok=True, empty=True)
        r.tool, r.params = name, args
        return r


class FakeClient:
    def __init__(self, *replies):
        self.replies, self.sent = list(replies), []

    def complete(self, messages, **kw):
        self.sent.append(messages)
        return Completion(text=json.dumps(self.replies.pop(0)))


class Cfg:
    model_crit = "m"


class TravelTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.bb = Blackboard(GOAL, Path(self.tmp.name))

    def tearDown(self):
        self.bb.close()
        self.tmp.cleanup()

    def test_one_trial_travels_by_id_to_the_cited_claim(self):
        reg = FakeRegistry({"NCT00783718": study("NCT00783718", results=True),
                            "NCT09999999": study("NCT09999999", conditions=("Plaque Psoriasis",))})
        added = EvidenceCheck(reg).run(self.bb)
        self.assertIn("ev-NCT00783718", added)
        self.assertEqual(set(self.bb.evidence), {"ev-NCT00783718", "ev-NCT09999999"})
        self.assertTrue(self.bb.evidence["ev-NCT09999999"].scope_flags)
        # the search listing is not passed on when records were made
        self.assertFalse([a for a in self.bb.admitted() if a.title.startswith("ClinicalTrials.gov")])
        client = FakeClient(
            {"answer": "supported", "statement": "Vedolizumab met its primary endpoint (ev-NCT00783718).",
             "for": ["ev-NCT00783718"], "against": [], "blocking": "none"},
            {"verdict": "admit", "reason": "the record shows the endpoint was met"})
        c = Concluder(client, Cfg()).conclude(self.bb)
        self.assertEqual((c["answer"], c["for"]), ("supported", ["ev-NCT00783718"]))
        self.assertIn("[ev-NCT00783718]", client.sent[0][1]["content"])
        self.assertIn("ev-NCT00783718", client.sent[1][1]["content"])
        self.bb.set_conclusion(c)
        md = "\n".join(__import__("mycelia.blackboard", fromlist=["x"]).evidence_markdown(self.bb.evidence, c))
        self.assertIn("**`ev-NCT00783718`** (cited)", md)
        events = [json.loads(l) for l in (Path(self.tmp.name) / "events.jsonl").read_text(encoding="utf-8").splitlines()
                  if l.strip()] if (Path(self.tmp.name) / "events.jsonl").exists() else []
        if events:
            self.assertIn("ev-NCT00783718", [e.get("id") for e in events if e["kind"] == "evidence_record"])

    def test_citing_an_out_of_scope_record_downgrades(self):
        reg = FakeRegistry({"NCT09999999": study("NCT09999999", conditions=("Plaque Psoriasis",))})
        EvidenceCheck(reg).run(self.bb)
        client = FakeClient({"answer": "supported", "statement": "It worked.",
                             "for": ["ev-NCT09999999"], "against": [], "blocking": "none"})
        c = Concluder(client, Cfg()).conclude(self.bb)
        self.assertEqual((c["answer"], c["status"]), ("unclear", "downgraded"))
        self.assertIn("does not fit the question", c["reason"])

    def test_unknown_record_ids_are_not_accepted(self):
        reg = FakeRegistry({"NCT00783718": study("NCT00783718", results=True)})
        EvidenceCheck(reg).run(self.bb)
        client = FakeClient({"answer": "supported", "statement": "x", "for": ["ev-NCT11111111"], "against": []})
        c = Concluder(client, Cfg()).conclude(self.bb)
        self.assertEqual(c["answer"], "unclear")


if __name__ == "__main__":
    unittest.main()
