"""Findings from a search cite the record they name, not the database home page."""

import json
import tempfile
import unittest
from pathlib import Path

from mycelia.agents import Job, Worker, _same_site, cited_records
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

    def test_several_named(self):
        self.assertEqual(len(cited_records(TRIALS, "NCT03105128 and NCT03104413 both completed.")), 2)

    def test_nothing_named_or_not_returned(self):
        self.assertEqual(cited_records(PUBMED, "Results include 1,158 participants in 2022."), [])
        # an ID the search did not return is never cited
        self.assertEqual(cited_records(PUBMED, "See PMID 99999999."), [])
        self.assertEqual(cited_records(ToolResult(ok=True, data={"hits": "oops"}), "PMID 35644154"), [])

    def test_search_url_and_site_match(self):
        self.assertEqual(search_url("https://pubmed.ncbi.nlm.nih.gov/", term="IL23R AND Crohn"),
                         "https://pubmed.ncbi.nlm.nih.gov/?term=IL23R+AND+Crohn")
        self.assertEqual(search_url("https://clinicaltrials.gov/search", cond="", intr=""), "https://clinicaltrials.gov/search")
        self.assertTrue(_same_site("https://pubmed.ncbi.nlm.nih.gov/?term=x", PUBMED.source))
        self.assertFalse(_same_site("https://evil.example/?term=x", PUBMED.source))
        self.assertFalse(_same_site("not a url", "also not"))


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
