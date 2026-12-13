"""PubMed results carry abstracts, and the critic sees the cited record's text."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mycelia.agents import Job, Worker, record_excerpt
from mycelia.blackboard import Blackboard
from mycelia.tools import bio, http
from mycelia.tools.bio import parse_abstracts
from mycelia.tools.registry import ToolRegistry, ToolResult

XML = """<?xml version="1.0"?><PubmedArticleSet>
<PubmedArticle><MedlineCitation><PMID Version="1">111</PMID><Article><Abstract>
<AbstractText Label="BACKGROUND">{bg}</AbstractText>
<AbstractText Label="RESULTS">Remission at week 54 was 39% versus 21% with placebo (P=0.003).</AbstractText>
<AbstractText Label="CONCLUSIONS">Maintenance therapy was <i>effective</i>.</AbstractText>
</Abstract></Article></MedlineCitation></PubmedArticle>
<PubmedArticle><MedlineCitation><PMID Version="1">222</PMID><Article><Abstract>
<AbstractText>A plain abstract without sections.</AbstractText>
</Abstract></Article></MedlineCitation></PubmedArticle>
<PubmedArticle><MedlineCitation><PMID Version="1">333</PMID><Article></Article></MedlineCitation></PubmedArticle>
</PubmedArticleSet>"""


class ParseAbstracts(unittest.TestCase):
    def test_short_structured_abstract_keeps_order(self):
        out = parse_abstracts(XML.format(bg="Short."))
        self.assertTrue(out["111"].startswith("BACKGROUND: Short. RESULTS: Remission"))
        self.assertIn("Maintenance therapy was effective.", out["111"])  # inline tags kept as text
        self.assertEqual(out["222"], "A plain abstract without sections.")
        self.assertNotIn("333", out)  # no abstract, no entry

    def test_long_abstract_puts_findings_first(self):
        out = parse_abstracts(XML.format(bg="Background. " * 80), limit=300)
        self.assertTrue(out["111"].startswith("RESULTS: Remission at week 54 was 39%"))
        self.assertLessEqual(len(out["111"]), 300)

    def test_bad_xml_gives_nothing(self):
        self.assertEqual(parse_abstracts("<html>busy</html"), {})
        self.assertEqual(parse_abstracts(""), {})


def fake_pubmed(efetch):
    def get_json(url, params=None, **kw):
        if "esearch" in url:
            return {"esearchresult": {"idlist": ["111", "222"], "count": "2"}}
        return {"result": {"111": {"title": "Trial A", "source": "NEJM", "pubdate": "2007"},
                           "222": {"title": "Trial B", "source": "Lancet", "pubdate": "2002"}}}
    return mock.patch.multiple(http, get_json=get_json, get_text=efetch)


class PubmedSearch(unittest.TestCase):
    def setUp(self):
        self.reg = ToolRegistry()
        bio.register(self.reg)

    def test_hits_carry_abstracts(self):
        with fake_pubmed(lambda *a, **k: XML.format(bg="Short.")):
            r = self.reg.call("pubmed_search", {"query": "x"})
        self.assertTrue(r.ok)
        self.assertIn("39% versus 21%", r.data["hits"][0]["abstract"])
        self.assertIn("39% versus 21%", r.summary)
        self.assertIn("A plain abstract", r.summary)

    def test_abstract_failure_keeps_the_search(self):
        def boom(*a, **k):
            raise http.HttpError("efetch down")
        with fake_pubmed(boom):
            r = self.reg.call("pubmed_search", {"query": "x"})
        self.assertTrue(r.ok)
        self.assertEqual(len(r.data["hits"]), 2)
        self.assertNotIn("abstract", r.data["hits"][0])


class RecordExcerpt(unittest.TestCase):
    RESULT = ToolResult(ok=True, tool="pubmed_search", params={"query": "x"}, summary="2 hits",
                        source="https://pubmed.ncbi.nlm.nih.gov/?term=x", data={"hits": [
        {"pmid": "17634459", "title": "Trial A", "abstract": "Remission 39% vs 21%.",
         "url": "https://pubmed.ncbi.nlm.nih.gov/17634459/"},
        {"pmid": "11999999", "title": "Trial B", "url": "https://pubmed.ncbi.nlm.nih.gov/11999999/"},
    ]})
    TRIALS = ToolResult(ok=True, tool="clinicaltrials_search", data={"trials": [
        {"nct": "NCT01", "title": "Study", "phase": "PHASE3", "status": "TERMINATED",
         "why_stopped": "lack of efficacy", "url": "https://clinicaltrials.gov/study/NCT01"},
    ]})

    def test_only_cited_records(self):
        text = record_excerpt(self.RESULT, ["https://pubmed.ncbi.nlm.nih.gov/17634459/"])
        self.assertIn("Remission 39% vs 21%.", text)
        self.assertNotIn("Trial B", text)

    def test_trial_shows_phase_status_and_reason(self):
        text = record_excerpt(self.TRIALS, ["https://clinicaltrials.gov/study/NCT01"])
        self.assertIn("[PHASE3] TERMINATED", text)
        self.assertIn("lack of efficacy", text)

    def test_nothing_cited(self):
        self.assertEqual(record_excerpt(self.RESULT, []), "")

    def test_finding_evidence_is_the_cited_abstract(self):
        finding = {"title": "Trial A worked", "summary": "Remission 39% vs 21% (PMID 17634459).",
                   "result_index": 1}
        with tempfile.TemporaryDirectory() as tmp:
            bb = Blackboard("goal", Path(tmp))
            try:
                worker = Worker.__new__(Worker)
                [a] = [x for x in worker._harvest(Job(role="literature", objective="o", id="job-1"),
                                                  json.dumps({"findings": [finding]}), [self.RESULT], bb) if x]
            finally:
                bb.close()
        self.assertEqual(a.provenance.source, "https://pubmed.ncbi.nlm.nih.gov/17634459/")
        self.assertIn("Remission 39% vs 21%.", a.data["evidence"])
        self.assertNotIn("Trial B", a.data["evidence"])


if __name__ == "__main__":
    unittest.main()
