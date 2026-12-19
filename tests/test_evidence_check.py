"""Direct lookups add the approval and late-phase trial records before the conclusion."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mycelia.agents import CONCLUDE_SYSTEM, Concluder, EvidenceCheck, target_and_disease
from mycelia.blackboard import Artifact, Blackboard, Provenance
from mycelia.llm import Completion
from mycelia.tools import chem, http
from mycelia.tools.registry import ToolRegistry, ToolResult

GOAL = "Is there clinical evidence that ITGB7 is a valid drug target for ulcerative colitis?"


class FakeRegistry:
    def __init__(self, results):
        self.results, self.calls = results, []

    def call(self, name, args):
        self.calls.append((name, args))
        r = self.results.get((name, args.get("intervention", "")))
        r = r or ToolResult(ok=True, empty=True)
        r.tool, r.params = name, args
        return r


class ParseTest(unittest.TestCase):
    def test_reads_target_and_disease(self):
        self.assertEqual(target_and_disease(GOAL), ("ITGB7", "ulcerative colitis"))
        self.assertEqual(target_and_disease("Is PCSK9 a good target for hypercholesterolaemia"),
                         ("PCSK9", "hypercholesterolaemia"))
        self.assertEqual(target_and_disease("Is IL23R a valid drug target for Crohn's disease?"),
                         ("IL23R", "Crohn's disease"))
        self.assertIsNone(target_and_disease("Summarise the literature on gut microbiome"))


class EvidenceCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.bb = Blackboard(GOAL, Path(self.tmp.name))

    def tearDown(self):
        self.bb.close()
        self.tmp.cleanup()

    def mech(self, hits):
        return ToolResult(ok=True, summary="ChEMBL: vedolizumab approved for ulcerative colitis.",
                          source="https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2979", data={"hits": hits})

    def test_adds_admitted_lookups_and_trials_for_lead_drugs(self):
        reg = FakeRegistry({
            ("chembl_drug_mechanisms", ""): self.mech([
                {"title": "VEDOLIZUMAB", "indication_phase": 4, "max_phase": 4},
                {"title": "ETROLIZUMAB", "indication_phase": 3, "max_phase": 3},
                {"title": "CHEMBL123", "indication_phase": 2, "max_phase": 2},
                {"title": "OLDDRUG", "indication_phase": None, "max_phase": 1}]),
            ("clinicaltrials_search", "VEDOLIZUMAB"): ToolResult(
                ok=True, summary="3 matching trials: NCT0001 [PHASE3] COMPLETED",
                source="https://clinicaltrials.gov/search")})
        added = EvidenceCheck(reg).run(self.bb)
        self.assertEqual(len(added), 2)  # ChEMBL + vedolizumab trials; etrolizumab search came back empty
        names = [a.get("intervention") for n, a in reg.calls if n == "clinicaltrials_search"]
        self.assertEqual(names, ["VEDOLIZUMAB", "ETROLIZUMAB"])  # no bare ChEMBL ids, no phase-1-only drugs
        for aid in added:
            art = self.bb.get_artifact(aid)
            self.assertEqual((art.verdict, art.provenance.agent), ("admit", "evidence_check"))
            self.assertTrue(art.provenance.grounded and art.provenance.source)

    def test_other_goals_and_failed_tools_add_nothing(self):
        self.bb.goal = "Map the structure of KRAS"
        self.assertEqual(EvidenceCheck(FakeRegistry({})).run(self.bb), [])
        self.bb.goal = GOAL
        reg = FakeRegistry({("chembl_drug_mechanisms", ""): ToolResult(ok=False, error="down")})
        self.assertEqual(EvidenceCheck(reg).run(self.bb), [])

    def test_failed_lookup_is_retried_once_and_reported(self):
        class Flaky(FakeRegistry):
            def call(self, name, args):
                self.calls.append((name, args))
                return ToolResult(ok=False, error="timed out", tool=name)

        reg = Flaky({})
        check = EvidenceCheck(reg)
        self.assertEqual(check.run(self.bb), [])
        self.assertEqual(len(reg.calls), 2)
        self.assertEqual(check.errors, ["chembl_drug_mechanisms: timed out"])

    def test_conclusion_sees_lookups_first_even_past_the_cap(self):
        for n in range(Concluder.MAX_FINDINGS + 5):
            a = self.bb.add(Artifact(kind="finding", title=f"paper {n}", data={"summary": "x"},
                                     provenance=Provenance(agent="literature", tool="pubmed_search", source="u")))
            self.bb.set_verdict(a.id, "admit", "ok")
        reg = FakeRegistry({("chembl_drug_mechanisms", ""): self.mech([])})
        (aid,) = EvidenceCheck(reg).run(self.bb)

        class Client:
            sent = []

            def complete(self, messages, **kw):
                self.sent.append(messages)
                return Completion(text=json.dumps({"answer": "unclear", "statement": "s", "for": [],
                                                   "against": [], "blocking": "none"}))

        class Cfg:
            model_crit = "m"

        client = Client()
        Concluder(client, Cfg()).conclude(self.bb)
        self.assertIn(aid, client.sent[0][-1]["content"])

    def test_prompt_treats_failed_efficacy_as_not_supported(self):
        self.assertIn("a blocking problem only matters for a drug that\nworked", CONCLUDE_SYSTEM)


class ComplexTargetsTest(unittest.TestCase):
    def test_drugs_on_a_complex_containing_the_protein_are_found(self):
        def get_json(url, params=None, **kw):
            if url.endswith("/target/search"):
                return {"targets": [{"target_chembl_id": "CHEMBL2979", "pref_name": "Integrin beta-7",
                                     "organism": "Homo sapiens", "target_type": "SINGLE PROTEIN",
                                     "target_components": [{"accession": "P26010",
                                                            "target_component_synonyms": [{"component_synonym": "ITGB7"}]}]}]}
            if url.endswith("/target.json"):
                return {"targets": [
                    {"target_chembl_id": "CHEMBL2979", "target_type": "SINGLE PROTEIN", "organism": "Homo sapiens"},
                    {"target_chembl_id": "CHEMBL2095184", "pref_name": "Integrin alpha-4/beta-7",
                     "target_type": "PROTEIN COMPLEX", "organism": "Homo sapiens"},
                    {"target_chembl_id": "CHEMBL99", "pref_name": "Integrin family",
                     "target_type": "PROTEIN FAMILY", "organism": "Homo sapiens"}]}
            if url.endswith("/mechanism.json"):
                self.assertNotEqual(params["target_chembl_id"], "CHEMBL99")  # families are too broad
                if params["target_chembl_id"] == "CHEMBL2095184":
                    return {"mechanisms": [{"molecule_chembl_id": "CHEMBL1743087",
                                            "mechanism_of_action": "Integrin alpha-4/beta-7 inhibitor"}]}
                return {"mechanisms": []}
            if url.endswith("/molecule.json"):
                return {"molecules": [{"molecule_chembl_id": "CHEMBL1743087", "pref_name": "VEDOLIZUMAB", "max_phase": "4.0"}]}
            if url.endswith("/drug_indication.json"):
                return {"drug_indications": [{"molecule_chembl_id": "CHEMBL1743087",
                                              "efo_term": "ulcerative colitis", "max_phase_for_ind": "4.0"}]}
            raise AssertionError(url)

        reg = ToolRegistry()
        chem.register(reg)
        with mock.patch.object(http, "get_json", get_json):
            r = reg.call("chembl_drug_mechanisms", {"target": "ITGB7", "disease": "ulcerative colitis"})
        self.assertTrue(r.ok, r.error)
        self.assertIn("Approved for an indication matching 'ulcerative colitis': VEDOLIZUMAB", r.summary)
        self.assertIn("acts on the complex Integrin alpha-4/beta-7", r.summary)
        self.assertEqual(r.data["hits"][0]["via"], "Integrin alpha-4/beta-7")


if __name__ == "__main__":
    unittest.main()
