"""Findings from a search cite the record they name, not the database home page."""

import json
import tempfile
import unittest
from pathlib import Path

from mycelia.agents import Job, Worker, _same_source, cited_records
from mycelia.blackboard import Blackboard
from mycelia.tools.bio import search_url
from mycelia.tools.registry import ToolResult

PUBMED = ToolResult(
    ok=True, tool="pubmed_search", params={"query": "risankizumab Crohn"},
    summary="2 total PubMed hits",
    data={"hits": [
        {"pmid": "35644154", "title": "Risankizumab as induction therapy for Crohn's disease: results from the phase 3 ADVANCE and MOTIVATE induction trials",
         "url": "https://pubmed.ncbi.nlm.nih.gov/35644154/"},
        {"pmid": "35644166", "title": "Risankizumab as maintenance therapy for moderately to severely active Crohn's disease: results from the multicentre FORTIFY trial",
         "url": "https://pubmed.ncbi.nlm.nih.gov/35644166/"},
    ]},
    source=search_url("https://pubmed.ncbi.nlm.nih.gov/", term="risankizumab Crohn"),
)
TRIALS = ToolResult(
    ok=True, tool="clinicaltrials_search", params={"condition": "Crohn's disease"},
    summary="2 matching trials",
    data={"trials": [{"nct": "NCT03105128", "title": "Risankizumab induction", "url": "https://clinicaltrials.gov/study/NCT03105128"},
                     {"nct": "NCT03104413", "title": "Risankizumab induction 2", "url": "https://clinicaltrials.gov/study/NCT03104413"}]},
    source=search_url("https://clinicaltrials.gov/search", cond="Crohn's disease", intr=""),
)


class CitedRecords(unittest.TestCase):
    def test_pmid_named(self):
        self.assertEqual(cited_records(PUBMED, "Phase 3 induction results (PMID 35644154)."),
                         ["https://pubmed.ncbi.nlm.nih.gov/35644154/"])

    def test_title_named(self):
        text = "PubMed lists a 2022 Lancet paper titled “Risankizumab as maintenance therapy for moderately to severely active Crohn's disease”."
        self.assertEqual(cited_records(PUBMED, text), ["https://pubmed.ncbi.nlm.nih.gov/35644166/"])

    def test_nct_named_case_insensitive(self):
        self.assertEqual(cited_records(TRIALS, "Study nct03104413 completed."),
                         ["https://clinicaltrials.gov/study/NCT03104413"])

    def test_identifiers_have_boundaries_and_distinct_types(self):
        self.assertEqual(cited_records(PUBMED, "Study NCT35644154"), [])
        for text in ("NCT031051289", "XNCT03105128", "NCT03105128A"):
            self.assertEqual(cited_records(TRIALS, text), [])
        self.assertEqual(cited_records(PUBMED, "PMID:35644154, NCT35644166"),
                         [PUBMED.data["hits"][0]["url"]])

    def test_several_named(self):
        self.assertEqual(len(cited_records(TRIALS, "NCT03105128 and NCT03104413 both completed.")), 2)

    def test_nothing_named_or_not_returned(self):
        self.assertEqual(cited_records(PUBMED, "Results include 1,158 participants in 2022."), [])
        # an ID the search did not return is never cited
        self.assertEqual(cited_records(PUBMED, "See PMID 99999999."), [])
        self.assertEqual(cited_records(ToolResult(ok=True, data={"hits": "oops"}), "PMID 35644154"), [])

    def test_search_url_and_source_match(self):
        self.assertEqual(search_url("https://pubmed.ncbi.nlm.nih.gov/", term="IL23R AND Crohn"),
                         "https://pubmed.ncbi.nlm.nih.gov/?term=IL23R+AND+Crohn")
        self.assertEqual(search_url("https://clinicaltrials.gov/search", cond="", intr=""), "https://clinicaltrials.gov/search")
        self.assertFalse(_same_source("https://pubmed.ncbi.nlm.nih.gov/?term=x", PUBMED.source))
        self.assertTrue(_same_source(PUBMED.source.replace("+", "%20"), PUBMED.source))
        self.assertTrue(_same_source("https://example.org/?a=1&b=2", "https://EXAMPLE.org/?b=2&a=1"))
        self.assertFalse(_same_source("https://evil.example/?term=x", PUBMED.source))
        self.assertFalse(_same_source("not a url", "also not"))


class Harvest(unittest.TestCase):
    def harvest(self, findings, results):
        with tempfile.TemporaryDirectory() as tmp:
            bb = Blackboard("goal", Path(tmp))
            try:
                worker = Worker.__new__(Worker)
                arts = worker._harvest(Job(role="clinical", objective="o", id="job-1"),
                                       json.dumps({"findings": findings}), results, bb)
                return [a for a in arts if a]
            finally:
                bb.close()

    def test_wrong_record_or_query_cannot_borrow_grounding(self):
        for src in ("https://pubmed.ncbi.nlm.nih.gov/99999999/",
                    "https://pubmed.ncbi.nlm.nih.gov/?term=other"):
            for ref in ({}, {"result_index": 1}):
                with self.subTest(src=src, ref=ref):
                    [a] = self.harvest([dict(summary="PMID 99999999", source=src, **ref)], [PUBMED])
                    self.assertFalse(a.provenance.grounded)
                    self.assertFalse(a.provenance.result_hash)
                    self.assertFalse(a.provenance.source)

    def test_invalid_source_does_not_drop_next_finding(self):
        bad, good = self.harvest([{"summary": "Bad", "source": "https://[oops"},
                                  {"summary": "Good", "source": PUBMED.source.replace("+", "%20")}],
                                 [PUBMED])
        self.assertFalse(bad.provenance.grounded)
        self.assertTrue(good.provenance.grounded)
        self.assertEqual(good.provenance.source, PUBMED.source)

    def test_record_url_must_belong_to_selected_result(self):
        url = PUBMED.data["hits"][0]["url"]
        [a] = self.harvest([{"summary": "One paper", "source": url}], [PUBMED])
        self.assertTrue(a.provenance.grounded)
        self.assertEqual(a.provenance.source, url)
        [b] = self.harvest([{"summary": "One paper", "source": url, "result_index": 2}],
                           [PUBMED, TRIALS])
        self.assertFalse(b.provenance.grounded)

    def test_conflicting_record_and_text_are_ungrounded(self):
        [a] = self.harvest([{"summary": "PMID 35644166",
                             "source": PUBMED.data["hits"][0]["url"]}], [PUBMED])
        self.assertFalse(a.provenance.grounded)

    def test_finding_cites_the_named_record(self):
        [a] = self.harvest([{"title": "ADVANCE", "summary": "Induction results, PMID 35644154.", "result_index": 1,
                             "source": "https://pubmed.ncbi.nlm.nih.gov/?term=risankizumab%20Crohn"}], [PUBMED])
        self.assertEqual(a.provenance.source, "https://pubmed.ncbi.nlm.nih.gov/35644154/")
        self.assertEqual(a.provenance.tool, "pubmed_search")
        self.assertNotIn("records", a.data)

    def test_finding_naming_several_keeps_search_link_and_lists_them(self):
        [a] = self.harvest([{"title": "Two trials", "summary": "NCT03105128 and NCT03104413 completed.", "result_index": 1}], [TRIALS])
        self.assertEqual(a.provenance.source, TRIALS.source)
        self.assertEqual(len(a.data["records"]), 2)

    def test_finding_naming_nothing_keeps_search_link(self):
        [a] = self.harvest([{"title": "Count", "summary": "Two papers were found.", "result_index": 1}], [PUBMED])
        self.assertEqual(a.provenance.source, PUBMED.source)
        self.assertIn("term=risankizumab", a.provenance.source)


if __name__ == "__main__":
    unittest.main()
