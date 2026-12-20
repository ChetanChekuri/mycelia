"""Approvals, labels, mechanisms, papers; dedupe; both sides; evidence status. Offline."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mycelia.agents import Concluder, EvidenceCheck
from mycelia.blackboard import Artifact, Blackboard, Provenance, conclusion_markdown, conclusion_view
from mycelia.evidence import (EvidenceRecord, approval_records, balance, check_scope, evidence_status,
                              label_record, mechanism_record, missing_items, paper_record, strip_salts,
                              trial_record)
from mycelia.llm import Completion
from mycelia.tools import chem, http
from mycelia.tools.registry import ToolRegistry, ToolResult
from test_evidence_records import FakeClient, FakeRegistry as TrialRegistry, study

GOAL = "Is ITGB7 a valid drug target for ulcerative colitis?"


def fda(apps):
    return {"meta": {"last_updated": "2026-12-01"}, "results": apps}


def app(num="BLA125476", generic=("vedolizumab",), subs=None, brand="ENTYVIO"):
    return {"application_number": num, "sponsor_name": "TAKEDA",
            "openfda": {"generic_name": [g.upper() for g in generic], "brand_name": [brand]},
            "products": [{"brand_name": brand}],
            "submissions": subs if subs is not None else [
                {"submission_type": "SUPPL", "submission_number": "5", "submission_status": "AP",
                 "submission_status_date": "20190101"},
                {"submission_type": "ORIG", "submission_number": "1", "submission_status": "AP",
                 "submission_status_date": "20140520"},
                {"submission_type": "ORIG", "submission_number": "0", "submission_status": "TA",
                 "submission_status_date": "20130101"}]}


def label(set_id="abc-123", ind="VEDOLIZUMAB is indicated for adults with moderately to severely active "
          "ulcerative colitis. " * 12, boxed=None):
    r = {"set_id": set_id, "effective_time": "20240215", "indications_and_usage": [ind],
         "openfda": {"generic_name": ["VEDOLIZUMAB"], "brand_name": ["ENTYVIO"]}}
    if boxed:
        r["boxed_warning"] = [boxed]
    return {"meta": {"last_updated": "2026-11-30"}, "results": [r]}


def rec(id, typ, stance="for", **kw):
    return EvidenceRecord(id=id, source_type=typ, citation=id, url="u", stance=stance, **kw)


class ParseTest(unittest.TestCase):
    def test_approval_uses_earliest_ap_orig_date(self):
        [r] = approval_records(fda([app()]), ["vedolizumab"], "vedolizumab")
        self.assertEqual((r.id, r.source_type, r.version), ("ev-FDA-BLA125476", "approval", "2014-05-20"))
        self.assertEqual((r.scope["brand_name"], r.scope["sponsor"], r.scope["submission_status"]),
                         ("ENTYVIO", "TAKEDA", "AP"))
        self.assertEqual(r.scope["approval_date"], "2014-05-20")
        self.assertEqual((r.stance, r.licence, r.source_version),
                         ("for", "CC0 / public domain (openFDA)", "2026-12-01"))

    def test_two_applications_stay_two_records_with_one_drug(self):
        recs = approval_records(fda([app("BLA1"), app("BLA2")]), ["vedolizumab"], "vedolizumab")
        self.assertEqual([r.id for r in recs], ["ev-FDA-BLA1", "ev-FDA-BLA2"])
        self.assertEqual({tuple(r.entities["drugs"]) for r in recs}, {("vedolizumab",)})

    def test_no_ap_orig_is_not_an_approval(self):
        [r] = approval_records(fda([app(subs=[{"submission_type": "ORIG", "submission_status": "TA",
                                               "submission_status_date": "20130101"}])]), ["vedolizumab"])
        self.assertEqual((r.stance, r.version), ("neutral", ""))

    def test_other_drug_filtered_out(self):
        self.assertEqual(approval_records(fda([app(generic=("natalizumab",))]), ["vedolizumab"]), [])

    def test_label_with_and_without_boxed_warning(self):
        r = label_record(label(), ["vedolizumab"], "vedolizumab")
        self.assertEqual((r.id, r.excerpt_field, len(r.excerpt)), ("ev-LABEL-abc-123", "indications_and_usage", 300))
        self.assertFalse(r.details["has_boxed_warning"])
        self.assertEqual(r.scope["boxed_warning"], "no")
        b = label_record(label(boxed="WARNING: " + "x" * 400), ["vedolizumab"])
        self.assertTrue(b.details["has_boxed_warning"])
        self.assertEqual((len(b.details["boxed_warning"]), b.scope["boxed_warning"]), (200, "yes"))
        self.assertEqual(b.licence, "CC0 / public domain (openFDA)")

    def test_label_scope_flag(self):
        r = label_record(label(ind="Indicated for plaque psoriasis in adults."), ["vedolizumab"])
        self.assertEqual(check_scope(r, "ulcerative colitis"), ["label indication does not mention ulcerative colitis"])
        ok = label_record(label(), ["vedolizumab"])
        self.assertEqual(check_scope(ok, "ulcerative colitis"), [])
        self.assertEqual(check_scope(ok, "colitis gravis", aliases=["ulcerative colitis"]), [])

    def test_mechanism_record(self):
        hit = {"chembl_id": "CHEMBL1743087", "title": "VEDOLIZUMAB", "mechanism": "Integrin alpha-4/beta-7 inhibitor",
               "action": "INHIBITOR", "via": "Integrin alpha-4/beta-7", "target_chembl_id": "CHEMBL2095184",
               "target_name": "Integrin alpha-4/beta-7", "target_type": "PROTEIN COMPLEX", "max_phase": 4}
        r = mechanism_record(hit, "ChEMBL_36")
        self.assertEqual(r.id, "ev-CHEMBL-CHEMBL1743087-CHEMBL2095184")
        self.assertEqual(r.excerpt, "Integrin alpha-4/beta-7 inhibitor")
        self.assertIn("via complex", r.scope["target_type"])
        self.assertEqual((r.licence, r.source_version), ("CC BY-SA 3.0", "ChEMBL_36"))

    def test_trial_licence_and_version(self):
        r = trial_record(study(updated="2024-01-01"))
        self.assertEqual((r.licence, r.source_version), ("public domain (NLM)", "2024-01-01"))

    def test_old_record_without_new_fields_loads(self):
        old = {k: v for k, v in trial_record(study()).to_dict().items()
               if k not in ("licence", "source_version", "same_study", "details")}
        r = EvidenceRecord.from_dict(old)
        self.assertEqual((r.licence, r.source_version, r.same_study, r.details), ("", "", [], {}))


XML = """<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>34798037</PMID>
<DateRevised><Year>2022</Year><Month>01</Month><Day>05</Day></DateRevised>
<Article><ArticleTitle>Vedolizumab in UC.</ArticleTitle><Abstract>
<AbstractText Label="BACKGROUND">Background text here. It goes on.</AbstractText>
<AbstractText Label="RESULTS">Remission was higher (NCT02611830).</AbstractText>
<AbstractText Label="CONCLUSIONS">Vedolizumab induced remission. More work is needed.</AbstractText>
</Abstract><DataBankList><DataBank><AccessionNumberList><AccessionNumber>NCT02611830</AccessionNumber>
</AccessionNumberList></DataBank></DataBankList></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"""


class PaperTest(unittest.TestCase):
    def test_conclusion_sentence_and_nct_link(self):
        r = paper_record("34798037", {"title": "Vedolizumab in UC.", "pubdate": "2021 Nov 18", "source": "Gut"}, XML)
        self.assertEqual((r.id, r.version, r.excerpt, r.excerpt_field),
                         ("ev-PMID-34798037", "2021 Nov 18", "Vedolizumab induced remission.", "abstract conclusion"))
        self.assertEqual(r.same_study, ["ev-NCT02611830"])
        self.assertEqual((r.licence, r.source_version), ("NLM terms; abstract copyright belongs to the publisher", "2022-01-05"))

    def test_first_sentence_fallback_is_exact(self):
        xml = XML.replace("CONCLUSIONS", "METHODS").replace("Vedolizumab induced", "We enrolled")
        r = paper_record("34798037", {"pubdate": "2021"}, xml)
        self.assertEqual(r.excerpt, "Background text here.")
        self.assertIn(r.excerpt, " ".join(["Background text here. It goes on."]))

    def test_paper_links_to_trial_not_duplicated(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        bb = Blackboard(GOAL, Path(tmp.name))
        self.addCleanup(bb.close)
        bb.add_evidence(trial_record(study("NCT02611830", results=True)))
        bb.add_evidence(paper_record("34798037", {"pubdate": "2021"}, XML))
        self.assertEqual(len(bb.evidence), 2)
        self.assertEqual(bb.evidence["ev-PMID-34798037"].same_study, ["ev-NCT02611830"])
        self.assertEqual(bb.evidence["ev-NCT02611830"].same_study, ["ev-PMID-34798037"])


class NameTest(unittest.TestCase):
    def test_strip_salts(self):
        self.assertEqual(strip_salts("Xanomeline Tartrate"), "xanomeline")
        self.assertEqual(strip_salts("Sertraline HYDROCHLORIDE"), "sertraline")
        self.assertEqual(strip_salts("vedolizumab"), "vedolizumab")

    def test_resolve_drug_synonyms(self):
        def get_json(url, params=None, **kw):
            self.assertTrue(url.endswith("/molecule/search.json"))
            self.assertEqual(params["q"], "xanomeline")
            return {"molecules": [{"molecule_chembl_id": "CHEMBL1", "pref_name": "XANOMELINE TARTRATE",
                                   "molecule_synonyms": [{"molecule_synonym": "Xanomeline"},
                                                         {"molecule_synonym": "LY-246708 tartrate"}]}]}
        with mock.patch.object(http, "get_json", get_json):
            r = chem.resolve_drug("Xanomeline tartrate")
        self.assertEqual(r["canonical"], "xanomeline")
        self.assertIn("ly-246708", r["synonyms"])
        self.assertEqual(r["chembl_id"], "CHEMBL1")

    def test_resolve_drug_survives_failure(self):
        with mock.patch.object(http, "get_json", side_effect=RuntimeError("down")):
            self.assertEqual(chem.resolve_drug("Foo sodium")["canonical"], "foo")

    def test_chembl_release_cached(self):
        chem._RELEASE.clear()
        calls = []
        def get_json(url, params=None, **kw):
            calls.append(url)
            return {"chembl_db_version": "ChEMBL_36"}
        with mock.patch.object(http, "get_json", get_json):
            self.assertEqual((chem.chembl_release(), chem.chembl_release()), ("ChEMBL_36", "ChEMBL_36"))
        self.assertEqual(len(calls), 1)
        chem._RELEASE.clear()


class ToolTest(unittest.TestCase):
    def setUp(self):
        self.reg = ToolRegistry()
        from mycelia.tools import bio
        bio.register(self.reg)

    def fake(self, url, params=None, **kw):
        if "molecule/search" in url:
            return {"molecules": []}
        if "drugsfda" in url:
            return fda([app()])
        if "label.json" in url:
            return label()
        if "esummary" in url:
            return {"result": {"34798037": {"title": "T", "pubdate": "2021 Nov 18", "source": "Gut"}}}
        raise AssertionError(url)

    def test_tools(self):
        with mock.patch.object(http, "get_json", self.fake), mock.patch.object(http, "get_text", lambda *a, **k: XML):
            a = self.reg.call("fda_approvals", {"drug": "Vedolizumab"})
            l = self.reg.call("drug_label", {"drug": "vedolizumab"})
            p = self.reg.call("pubmed_record", {"pmid": "34798037"})
        self.assertEqual(a.data["records"][0]["id"], "ev-FDA-BLA125476")
        self.assertIn('openfda.generic_name:"vedolizumab"', a.source)
        self.assertEqual(l.data["record"]["id"], "ev-LABEL-abc-123")
        self.assertEqual(p.data["record"]["id"], "ev-PMID-34798037")

    def test_drug_label_prefers_requested_indication(self):
        payload = {"results": [
            {"set_id": "topical", "indications_and_usage": ["OPZELURA is indicated for vitiligo."],
             "openfda": {"generic_name": ["RUXOLITINIB"], "brand_name": ["OPZELURA"]}},
            {"set_id": "oral", "indications_and_usage": ["JAKAFI is indicated for myelofibrosis."],
             "openfda": {"generic_name": ["RUXOLITINIB"], "brand_name": ["JAKAFI"]}},
        ]}
        def fake(url, params=None, **kw):
            if "molecule/search" in url:
                return {"molecules": []}
            if "label.json" in url:
                return payload
            raise AssertionError(url)
        with mock.patch.object(http, "get_json", fake):
            r = self.reg.call("drug_label", {"drug": "ruxolitinib", "indication": "myelofibrosis"})
        self.assertTrue(r.ok, r.error)
        rec = r.data["record"]
        self.assertEqual(rec["id"], "ev-LABEL-oral")
        self.assertIn("JAKAFI", rec["citation"])
        self.assertIn("myelofibrosis", rec["details"]["indications"])

    def test_empty_when_openfda_has_no_match(self):
        def f(url, params=None, **kw):
            if "molecule/search" in url:
                return {"molecules": []}
            raise http.HttpError("HTTP 404 for x")
        with mock.patch.object(http, "get_json", f):
            r = self.reg.call("fda_approvals", {"drug": "nothing"})
        self.assertTrue(r.ok and r.empty)


class BalanceTest(unittest.TestCase):
    def test_ordering(self):
        trial_res = trial_record(study("NCT00000001", status="TERMINATED", why="futility", results=True))
        trial_no = trial_record(study("NCT00000002", status="TERMINATED", why="lack of efficacy"))
        paper = rec("ev-PMID-1", "paper", "against")
        self.assertEqual(trial_res.stance, "against")
        self.assertEqual(balance([trial_no, paper, trial_res])["against"].id, "ev-NCT00000001")
        self.assertEqual(balance([trial_no, paper])["against"].id, "ev-PMID-1")
        self.assertEqual(balance([trial_no])["against"].id, "ev-NCT00000002")
        lab, ap, pap = rec("ev-LABEL-1", "label"), rec("ev-FDA-1", "approval"), rec("ev-PMID-2", "paper")
        self.assertEqual(balance([pap, lab, ap])["for"].id, "ev-FDA-1")
        self.assertEqual(balance([pap, lab])["for"].id, "ev-LABEL-1")
        self.assertEqual(balance([])["for"], None)

    def test_flagged_record_does_not_count(self):
        a = rec("ev-FDA-1", "approval", scope_flags=["x"])
        self.assertIsNone(balance([a])["for"])


class StatusTest(unittest.TestCase):
    def test_each_value(self):
        art = object()
        s = evidence_status
        self.assertEqual(s([], []), "no_records")
        self.assertEqual(s([], [], errors=["x: down"]), "lookup_failed")
        self.assertEqual(s([], [art], errors=["x: down"]), "no_records")
        self.assertEqual(s([trial_record(study())], []), "no_posted_results")
        against = trial_record(study(status="TERMINATED", why="futility"))
        self.assertEqual(s([against], []), "evidence_against")
        self.assertEqual(s([against, rec("ev-FDA-1", "approval")], []), "mixed")
        ap = rec("ev-FDA-1", "approval")
        self.assertEqual(s([ap], [], blocking="clinical hold"), "benefit_with_blocker")
        self.assertEqual(s([ap], []), "supported_evidence")


class Cfg:
    model_crit = "m"


class ConcludeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.bb = Blackboard(GOAL, Path(self.tmp.name))

    def tearDown(self):
        self.bb.close()
        self.tmp.cleanup()

    def conclude(self, *replies):
        client = FakeClient(*replies)
        return Concluder(client, Cfg()).conclude(self.bb), client

    def test_supported_ignoring_against_gets_note_not_downgrade(self):
        self.bb.add_evidence(rec("ev-FDA-1", "approval"))
        self.bb.add_evidence(trial_record(study("NCT00000001", status="TERMINATED", why="futility")))
        c, client = self.conclude(
            {"answer": "supported", "statement": "Approved.", "for": ["ev-FDA-1"], "against": [], "blocking": "none"},
            {"verdict": "admit", "reason": "ok"})
        self.assertEqual((c["answer"], c["evidence_status"]), ("supported", "mixed"))
        self.assertIn("ev-NCT00000001", c["note"])
        prompt = client.sent[0][1]["content"]
        self.assertIn("for: ev-FDA-1", prompt)
        self.assertIn("against: ev-NCT00000001", prompt)
        self.assertIn("ev-NCT00000001", conclusion_view(c)["note"])

    def test_another_drugs_discontinuation_does_not_undo_an_approval(self):
        # Live ITGB7 / ulcerative colitis run: vedolizumab approved, etrolizumab
        # discontinued. The answer was downgraded to unclear for the other drug.
        self.bb.add_evidence(rec("ev-FDA-1", "approval"))
        c, _ = self.conclude(
            {"answer": "supported", "statement": "Approved; another drug was discontinued.",
             "for": ["ev-FDA-1"], "against": [], "blocking": "other drug discontinued after mixed efficacy"},
            {"verdict": "admit", "reason": "ok"})
        self.assertEqual(c["answer"], "supported")

    def test_no_note_when_against_is_cited(self):
        self.bb.add_evidence(rec("ev-FDA-1", "approval"))
        self.bb.add_evidence(trial_record(study("NCT00000001", status="TERMINATED", why="futility")))
        c, _ = self.conclude(
            {"answer": "supported", "statement": "Approved, one trial failed.", "for": ["ev-FDA-1"],
             "against": ["ev-NCT00000001"], "blocking": "none"}, {"verdict": "admit", "reason": "ok"})
        self.assertNotIn("note", c)

    def test_every_cited_id_maps_to_a_finding_or_record(self):
        art = self.bb.add(Artifact(kind="finding", title="f", data={"summary": "s"},
                                   provenance=Provenance(agent="w", tool="t", source="u", result_hash="h")))
        self.bb.set_verdict(art.id, "admit", "ok", 1.0)
        self.bb.add_evidence(rec("ev-FDA-1", "approval"))
        c, _ = self.conclude(
            {"answer": "supported", "statement": "x", "for": ["ev-FDA-1", "ev-FDA-999", "find-9999"],
             "against": [art.id, "ev-MADEUP"], "blocking": "none"}, {"verdict": "admit", "reason": "ok"})
        known = set(self.bb.evidence) | {art.id}
        self.assertTrue(set(c["for"] + c["against"]) <= known)
        self.assertEqual((c["for"], c["against"]), (["ev-FDA-1"], [art.id]))

    def test_missing_list_and_blocker_status(self):
        self.bb.add_evidence(trial_record(study("NCT00000003")))
        self.bb.add_evidence(rec("ev-FDA-1", "approval"))
        self.bb.lookup_notes.append("no label found for vedolizumab")
        c, _ = self.conclude(
            {"answer": "unclear", "statement": "Mixed.", "for": [], "against": [], "blocking": "clinical hold"})
        self.assertEqual(c["evidence_status"], "benefit_with_blocker")
        self.assertEqual(c["missing"], ["no posted results for NCT00000003", "no label found for vedolizumab"])
        self.assertEqual(c["balance"], {"for": "ev-FDA-1", "against": ""})

    def test_no_evidence_still_has_status(self):
        self.bb.lookup_errors.append("chembl_drug_mechanisms: down")
        c, _ = self.conclude()
        self.assertEqual(c["evidence_status"], "lookup_failed")
        self.assertIn("lookup failed: chembl_drug_mechanisms: down", c["missing"])


class ReportTest(unittest.TestCase):
    def test_both_sides_and_missing_in_reports(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        bb = Blackboard(GOAL, Path(tmp.name))
        self.addCleanup(bb.close)
        bb.add_evidence(approval_records(fda([app()]), ["vedolizumab"])[0])
        bb.add_evidence(trial_record(study("NCT00000001", status="TERMINATED", why="futility")))
        bb.add_evidence(label_record(label(boxed="WARNING: x"), ["vedolizumab"]))
        c = {"answer": "unclear", "statement": "Mixed.", "for": ["ev-FDA-BLA125476"], "against": [],
             "status": "accepted", "reason": "mixed", "evidence_status": "mixed",
             "balance": {"for": "ev-FDA-BLA125476", "against": "ev-NCT00000001"},
             "missing": ["no posted results for NCT00000001"]}
        bb.set_conclusion(c)
        md = bb.write_report().read_text(encoding="utf-8")
        self.assertIn("strongest evidence for: `ev-FDA-BLA125476`", md)
        self.assertIn("strongest evidence against: `ev-NCT00000001`", md)
        self.assertIn("There is evidence on both sides.", md)
        self.assertIn("missing: no posted results for NCT00000001", md)
        self.assertIn("licence: CC0 / public domain (openFDA)", md)
        self.assertIn("boxed warning", md)
        html = (Path(tmp.name) / "report.html")
        self.assertTrue(html.exists())
        h = html.read_text(encoding="utf-8")
        for part in ("Strongest evidence for", "Strongest evidence against", "ev-NCT00000001",
                     "There is evidence on both sides.", "Missing: no posted results for NCT00000001"):
            self.assertIn(part, h)

    def test_legacy_conclusion_view_unchanged(self):
        v = conclusion_view({"answer": "supported", "statement": "s"})
        self.assertEqual((v["evidence_status"], v["missing"], v["strongest_for"]), ("", [], ""))
        self.assertNotIn("strongest", "\n".join(conclusion_markdown({"answer": "supported", "statement": "s"})))


class CheckTest(unittest.TestCase):
    def test_evidence_check_adds_approval_label_and_flags(self):
        class Reg(TrialRegistry):
            def call(self, name, args):
                if name == "chembl_drug_mechanisms":
                    r = ToolResult(ok=True, summary="ChEMBL: vedolizumab approved.", source="https://x",
                                   data={"hits": [{"title": "VEDOLIZUMAB", "indication_phase": 4, "max_phase": 4},
                                                  {"title": "FOO", "indication_phase": 4, "max_phase": 4},
                                                  {"title": "BAR", "indication_phase": 4, "max_phase": 4}]})
                elif name == "fda_approvals":
                    recs = approval_records(fda([app()]), ["vedolizumab"]) if args["drug"] == "vedolizumab" else []
                    r = ToolResult(ok=True, empty=not recs, data={"records": [x.to_dict() for x in recs]})
                elif name == "drug_label":
                    ld = label_record(label(ind="Indicated for psoriasis."), ["vedolizumab"]) \
                        if args["drug"] == "vedolizumab" else None
                    r = ToolResult(ok=True, empty=ld is None, data={"record": ld.to_dict()} if ld else {})
                else:
                    return super().call(name, args)
                r.tool, r.params = name, args
                self.calls.append((name, dict(args)))
                return r
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        bb = Blackboard(GOAL, Path(tmp.name))
        self.addCleanup(bb.close)
        reg = Reg({})
        EvidenceCheck(reg).run(bb)
        fda_calls = [a["drug"] for n, a in reg.calls if n == "fda_approvals"]
        self.assertEqual(fda_calls, ["vedolizumab", "foo"])      # at most 2 approved drugs
        self.assertIn("ev-FDA-BLA125476", bb.evidence)
        lab = bb.evidence["ev-LABEL-abc-123"]
        self.assertEqual(lab.scope_flags, ["label indication does not mention ulcerative colitis"])
        self.assertIn("no FDA approval record found for foo", bb.lookup_notes)
        self.assertIn("no label found for foo", bb.lookup_notes)


if __name__ == "__main__":
    unittest.main()
