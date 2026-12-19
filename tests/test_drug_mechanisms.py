"""chembl_drug_mechanisms links drugs to a target and to a disease indication."""

import unittest
from unittest import mock

from mycelia.tools import chem, http
from mycelia.tools.chem import _disease_terms
from mycelia.tools.registry import ToolRegistry


def fake(indications):
    def get_json(url, params=None, **kw):
        if url.endswith("/target/search"):
            return {"targets": [
                {"target_chembl_id": "CHEMBL9", "pref_name": "Tumor necrosis factor", "organism": "Mus musculus",
                 "target_type": "SINGLE PROTEIN", "target_components": [{"target_component_synonyms": [{"component_synonym": "TNF"}]}]},
                {"target_chembl_id": "CHEMBL1825", "pref_name": "Tumor necrosis factor", "organism": "Homo sapiens",
                 "target_type": "SINGLE PROTEIN", "target_components": [{"target_component_synonyms": [{"component_synonym": "TNF"}]}]}]}
        if url.endswith("/mechanism.json"):
            assert params["target_chembl_id"] == "CHEMBL1825"
            return {"mechanisms": [
                {"molecule_chembl_id": "CHEMBL1201581", "mechanism_of_action": "TNF-alpha inhibitor", "max_phase": 4},
                {"molecule_chembl_id": "CHEMBL2", "mechanism_of_action": "TNF-alpha inhibitor", "max_phase": 2}]}
        if url.endswith("/molecule.json"):
            return {"molecules": [{"molecule_chembl_id": "CHEMBL1201581", "pref_name": "INFLIXIMAB", "max_phase": "4.0"},
                                  {"molecule_chembl_id": "CHEMBL2", "pref_name": "PLACULUMAB", "max_phase": "2.0"}]}
        if url.endswith("/drug_indication.json"):
            return {"drug_indications": indications if "crohn" in params["efo_term__icontains"].lower() else []}
        raise AssertionError(url)
    return mock.patch.object(http, "get_json", get_json)


class DrugMechanisms(unittest.TestCase):
    def setUp(self):
        self.reg = ToolRegistry()
        chem.register(self.reg)

    def test_approved_for_matching_indication(self):
        with fake([{"molecule_chembl_id": "CHEMBL1201581", "efo_term": "Crohn's disease", "max_phase_for_ind": "4.0"}]):
            r = self.reg.call("chembl_drug_mechanisms", {"target": "TNF", "disease": "Crohn disease"})
        self.assertTrue(r.ok)
        self.assertIn("INFLIXIMAB (Crohn's disease)", r.summary.splitlines()[0])
        self.assertEqual(r.data["hits"][0]["title"], "INFLIXIMAB")  # approved for the disease sorts first
        self.assertEqual(r.data["hits"][0]["url"], "https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1201581")
        self.assertEqual(r.source, "https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1825")

    def test_none_approved_is_said_plainly(self):
        with fake([{"molecule_chembl_id": "CHEMBL2", "efo_term": "Crohn's disease", "max_phase_for_ind": "2.0"}]):
            r = self.reg.call("chembl_drug_mechanisms", {"target": "TNF", "disease": "Crohn disease"})
        self.assertIn("None is recorded as approved", r.summary)
        self.assertIn("PLACULUMAB (CHEMBL2): TNF-alpha inhibitor; highest phase 2; for Crohn's disease: 2", r.summary)

    def test_disease_terms(self):
        self.assertEqual(_disease_terms("Crohn's disease")[0], "Crohn disease")
        self.assertIn("hyperch", _disease_terms("hypercholesterolaemia"))
        self.assertEqual(_disease_terms(""), [])


if __name__ == "__main__":
    unittest.main()
