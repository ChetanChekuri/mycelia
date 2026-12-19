"""Retrieval-quality regressions for Europe PMC and ClinicalTrials.gov tools."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from mycelia.tools import ToolRegistry, bio


class BioToolCase(unittest.TestCase):
    def setUp(self):
        self.reg = ToolRegistry()
        bio.register(self.reg)

    def call(self, name, args, fake):
        with patch.object(bio.http, "get_json", side_effect=fake):
            return self.reg.call(name, args)


class EuropePmcTests(BioToolCase):
    def test_defaults_to_citation_sort_and_keeps_abstract_conclusion(self):
        body = ("BACKGROUND " + "x" * 820 +
                ". <h4>Conclusions</h4>Darapladib did not significantly reduce the risk "
                "of cardiovascular death, myocardial infarction, or stroke.")
        payload = {"resultList": {"result": [{
            "id": "24678955", "pmid": "24678955", "pubYear": "2014",
            "journalTitle": "N Engl J Med", "title": "Darapladib for preventing ischemic events",
            "abstractText": body, "citedByCount": 446,
        }]}}
        seen = {}

        def fake(url, params, **kwargs):
            seen.update(params)
            return payload

        result = self.call("europepmc_abstracts",
                               {"query": "TITLE_ABS:darapladib AND TITLE_ABS:coronary"}, fake)
        self.assertTrue(result.ok, result.error)
        self.assertEqual(seen["sort"], "CITED desc")
        self.assertIn("PMID 24678955", result.summary)
        self.assertIn("cited 446", result.summary)
        self.assertIn("did not significantly reduce the risk", result.summary)
        self.assertIn("…", result.summary)
        self.assertNotIn("<h4>", result.summary)
        self.assertEqual(result.data["hits"][0]["cited_by"], 446)

    def test_recent_sort_option(self):
        seen = {}

        def fake(url, params, **kwargs):
            seen.update(params)
            return {"resultList": {"result": []}}

        result = self.call("europepmc_abstracts",
                               {"query": "darapladib", "sort": "recent"}, fake)
        self.assertTrue(result.ok)
        self.assertEqual(seen["sort"], "P_PDATE_D desc")
        self.assertTrue(result.empty)


class ClinicalTrialsSearchTests(BioToolCase):
    def test_phase_and_results_filters_and_total_count(self):
        payload = {"totalCount": 12, "studies": [
            {"hasResults": True, "protocolSection": {
                "identificationModule": {"nctId": "NCT00884741", "briefTitle": "RTOG 0825"},
                "statusModule": {"overallStatus": "COMPLETED"},
                "designModule": {"phases": ["PHASE3"], "enrollmentInfo": {"count": 637}},
                "armsInterventionsModule": {"interventions": [{"name": "Bevacizumab"}]},
            }},
            {"hasResults": False, "protocolSection": {
                "identificationModule": {"nctId": "NCT02761070", "briefTitle": "Recurrent GBM"},
                "statusModule": {"overallStatus": "COMPLETED"},
                "designModule": {"phases": ["PHASE3"], "enrollmentInfo": {"count": 146}},
            }},
        ]}
        seen = {}

        def fake(url, params, **kwargs):
            seen.update(params)
            return payload

        result = self.call("clinicaltrials_search", {
            "condition": "glioblastoma", "intervention": "bevacizumab",
            "phase": "PHASE3", "has_results": True, "limit": 5,
        }, fake)
        self.assertTrue(result.ok, result.error)
        self.assertEqual(seen["aggFilters"], "results:with")
        self.assertEqual(seen["filter.advanced"], "AREA[Phase]PHASE3")
        self.assertEqual(seen["countTotal"], "true")
        self.assertIn("HasResults", seen["fields"])
        self.assertIn("12 matching trials", result.summary)
        self.assertIn("NCT00884741 [PHASE3] COMPLETED · results posted", result.summary)
        self.assertNotIn("results posted", result.summary.split("NCT02761070")[1])
        self.assertEqual([t["has_results"] for t in result.data["trials"]], [True, False])
        self.assertEqual(result.data["total"], 12)

    def test_no_filters_by_default(self):
        seen = {}

        def fake(url, params, **kwargs):
            seen.update(params)
            return {"totalCount": 0, "studies": []}

        result = self.call("clinicaltrials_search", {"intervention": "darapladib"}, fake)
        self.assertTrue(result.ok)
        self.assertNotIn("aggFilters", seen)
        self.assertNotIn("filter.advanced", seen)
        self.assertTrue(result.empty)


if __name__ == "__main__":
    unittest.main()
