"""New translational tools: parsing, empty results, validation and role scope.

All HTTP is simulated; nothing in this file touches the network.
"""

from __future__ import annotations

import unittest
from unittest.mock import patch

from mycelia.tools import ToolRegistry, build_registry, http, translational
from mycelia.tools.registry import ROLES


def registry() -> ToolRegistry:
    reg = ToolRegistry()
    translational.register(reg)
    return reg


class FakeHTTP:
    """Route calls by URL substring and record the query parameters."""

    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def __call__(self, url, params=None, **kwargs):
        self.calls.append((url, dict(params or {}), kwargs))
        for needle, result in self.routes.items():
            if needle in url:
                if isinstance(result, Exception):
                    raise result
                return result(url, params) if callable(result) else result
        raise AssertionError(f"unexpected URL {url} {params}")


class ToolCase(unittest.TestCase):
    def setUp(self):
        self.reg = registry()

    def call(self, name, args, fake):
        with patch.object(translational.http, "get_json", side_effect=fake):
            return self.reg.call(name, args)


class MechanismTests(ToolCase):
    def test_parses_sorts_and_counts_phase4(self):
        payload = {"page_meta": {"total_count": 3}, "mechanisms": [
            {"molecule_chembl_id": "M2", "parent_molecule_chembl_id": "P2",
             "mechanism_of_action": "JAK1 inhibitor", "action_type": "INHIBITOR",
             "max_phase": 1, "disease_efficacy": 0, "direct_interaction": 1},
            {"molecule_chembl_id": "M3", "parent_molecule_chembl_id": "P3",
             "mechanism_of_action": "JAK1 inhibitor", "action_type": "INHIBITOR",
             "max_phase": 4, "disease_efficacy": 1, "direct_interaction": 1},
            {"molecule_chembl_id": "M1", "parent_molecule_chembl_id": "P1",
             "mechanism_of_action": "JAK1 antagonist", "action_type": "ANTAGONIST",
             "max_phase": 4, "disease_efficacy": 1, "direct_interaction": 1},
        ]}
        fake = FakeHTTP({"/mechanism": payload})
        r = self.call("chembl_target_mechanisms", {"target_chembl_id": "chembl2835", "limit": 2}, fake)
        self.assertTrue(r.ok, r.error)
        self.assertEqual(r.data["target"], "CHEMBL2835")
        self.assertEqual(len(r.data["mechanisms"]), 2)
        self.assertEqual(r.data["phase4_shown"], 2)
        self.assertEqual([m["parent_molecule"] for m in r.data["mechanisms"]], ["P1", "P3"])
        self.assertIn("phase 4", r.summary.lower())

    def test_drug_name_mode_links_drug_to_specific_targets(self):
        search = {"molecules": [{"molecule_chembl_id": "CHEMBL3622821", "pref_name": "UPADACITINIB", "max_phase": 4}]}

        def mech(url, params):
            if params.get("molecule_chembl_id") == "CHEMBL3622821":
                return {"mechanisms": []}
            if params.get("parent_molecule_chembl_id") == "CHEMBL3622821":
                return {"mechanisms": [
                    {"mec_id": 1, "molecule_chembl_id": "CHEMBL5315119",
                     "parent_molecule_chembl_id": "CHEMBL3622821", "target_chembl_id": "CHEMBL2835",
                     "mechanism_of_action": "Tyrosine-protein kinase JAK1 inhibitor",
                     "action_type": "INHIBITOR", "max_phase": 4, "disease_efficacy": 1},
                    {"mec_id": 2, "molecule_chembl_id": "CHEMBL5315119",
                     "parent_molecule_chembl_id": "CHEMBL3622821", "target_chembl_id": "CHEMBL3553",
                     "mechanism_of_action": "Tyrosine-protein kinase TYK2 inhibitor",
                     "action_type": "INHIBITOR", "max_phase": 4, "disease_efficacy": 1},
                ]}
            raise AssertionError(params)

        fake = FakeHTTP({"/molecule/search": search, "/mechanism": mech})
        r = self.call("chembl_target_mechanisms", {"drug": "upadacitinib", "limit": 5}, fake)
        self.assertTrue(r.ok, r.error)
        self.assertEqual(r.data["total"], 2)
        self.assertIn("JAK1", r.summary)
        self.assertIn("TYK2", r.summary)
        self.assertIn("CHEMBL2835", r.summary)
        self.assertEqual(r.source, "https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL3622821/")
        # Unknown drug
        r = self.call("chembl_target_mechanisms", {"drug": "nothinghere"},
                      FakeHTTP({"/molecule/search": {"molecules": []}}))
        self.assertFalse(r.ok)
        self.assertIn("knows no molecule", r.error)

    def test_empty_and_bad_id(self):
        r = self.call("chembl_target_mechanisms", {"target_chembl_id": "CHEMBL1"},
                      FakeHTTP({"/mechanism": {"mechanisms": []}}))
        self.assertTrue(r.ok and r.empty)
        r = self.call("chembl_target_mechanisms", {"target_chembl_id": "not-an-id"}, FakeHTTP({}))
        self.assertFalse(r.ok)
        self.assertIn("ChEMBL target id", r.error)


class GeneticsTests(ToolCase):
    def test_clinvar_uses_properties_syntax_and_parses(self):
        search = {"esearchresult": {"count": "2", "idlist": ["11", "22"]}}
        summary = {"result": {
            "11": {"uid": "11", "accession": "VCV1", "title": "NOD2 variant one",
                   "germline_classification": {"description": "Pathogenic", "review_status": "reviewed",
                                               "trait_set": [{"trait_name": "Crohn disease"}]},
                   "genes": [{"symbol": "NOD2"}]},
            "22": {"uid": "22", "accession": "VCV2", "title": "NOD2 variant two",
                   "germline_classification": {"description": "Likely pathogenic"},
                   "genes": [{"symbol": "NOD2"}]},
        }}
        fake = FakeHTTP({"esearch.fcgi": search, "esummary.fcgi": summary})
        r = self.call("clinvar_gene_variants", {"gene": "NOD2", "limit": 2}, fake)
        self.assertTrue(r.ok, r.error)
        term = fake.calls[0][1]["term"]
        self.assertIn('clinsig pathogenic"[Properties]', term)
        self.assertIn('clinsig likely pathogenic"[Properties]', term)
        self.assertEqual(r.data["total"], 2)
        self.assertEqual(r.data["variants"][0]["classification"], "Pathogenic")
        self.assertEqual(r.data["variants"][0]["url"], "https://www.ncbi.nlm.nih.gov/clinvar/variation/11/")
        self.assertIn("not patient count", r.summary)
        self.assertIn("not medical advice", r.summary)

    def test_clinvar_empty_does_not_query_summary(self):
        fake = FakeHTTP({"esearch.fcgi": {"esearchresult": {"count": "0", "idlist": []}}})
        r = self.call("clinvar_gene_variants", {"gene": "FAKE"}, fake)
        self.assertTrue(r.ok and r.empty)
        self.assertEqual(len(fake.calls), 1)

    def test_gwas_parses_sorts_and_handles_empty(self):
        payload = {"page": {"totalElements": 42}, "_embedded": {"associations": [
            {"association_id": 1, "p_value": 1e-5, "efo_traits": [{"efo_trait": "trait A"}],
             "mapped_genes": ["G"], "snp_effect_allele": ["rs1-A"], "pubmed_id": 111},
            {"association_id": 2, "p_value": 1e-20, "reported_trait": ["trait B"],
             "mapped_genes": ["G"], "snp_effect_allele": ["rs2-C"], "pubmed_id": 222},
        ]}}
        r = self.call("gwas_catalog_associations", {"gene": "G", "limit": 2},
                      FakeHTTP({"/associations": payload}))
        self.assertTrue(r.ok, r.error)
        self.assertEqual(r.data["total"], 42)
        self.assertEqual(r.data["associations"][0]["association_id"], 2)
        self.assertEqual(r.data["associations"][0]["traits"], ["trait B"])
        self.assertIn("of the first 25 associations", r.summary)
        # No gene or trait is rejected before any HTTP call.
        fake = FakeHTTP({})
        r = self.call("gwas_catalog_associations", {}, fake)
        self.assertFalse(r.ok)
        self.assertEqual(fake.calls, [])
        r = self.call("gwas_catalog_associations", {"gene": "G"},
                      FakeHTTP({"/associations": {"page": {"totalElements": 0}, "_embedded": {"associations": []}}}))
        self.assertTrue(r.ok and r.empty)


class ExpressionSystemsTests(ToolCase):
    def test_hpa_prefers_exact_gene_match(self):
        payload = [
            {"Gene": "JAK1", "Ensembl": "ENSG1", "RNA tissue specificity": "Low tissue specificity",
             "RNA tissue specific nTPM": None, "Subcellular main location": ["Cytosol"]},
            {"Gene": "JAK1B", "Ensembl": "ENSG2"},
        ]
        r = self.call("human_protein_atlas", {"gene": "jak1"}, FakeHTTP({"/api/search_download": payload}))
        self.assertTrue(r.ok, r.error)
        self.assertEqual(r.data["gene"], "JAK1")
        self.assertEqual(r.source, "https://www.proteinatlas.org/ENSG1-JAK1")
        r = self.call("human_protein_atlas", {"gene": "NOPE"}, FakeHTTP({"/api/search_download": [{"Gene": "OTHER"}]}))
        self.assertTrue(r.ok and r.empty)

    def test_string_parses_sorts_and_filters_self(self):
        payload = [
            {"preferredName_A": "JAK1", "preferredName_B": "STAT3", "score": 0.5, "escore": 0.1,
             "dscore": 0.9, "tscore": 0.4},
            {"preferredName_A": "JAK1", "preferredName_B": "JAK1", "score": 1.0},
            {"preferredName_A": "JAK1", "preferredName_B": "STAT1", "score": 0.99, "escore": 0.9},
        ]
        r = self.call("string_interactions", {"gene": "JAK1", "limit": 5},
                      FakeHTTP({"/interaction_partners": payload}))
        self.assertTrue(r.ok, r.error)
        self.assertEqual([p["partner"] for p in r.data["partners"]], ["STAT1", "STAT3"])
        r = self.call("string_interactions", {"gene": "JAK1"}, FakeHTTP({"/interaction_partners": []}))
        self.assertTrue(r.ok and r.empty)

    def test_reactome_maps_and_turns_404_into_empty(self):
        payload = [
            {"stId": "R-HSA-2", "displayName": "Pathway B", "isTopLevel": False},
            {"stId": "R-HSA-1", "displayName": "Pathway A", "isTopLevel": True},
            {"stId": "R-HSA-1", "displayName": "Duplicate", "isTopLevel": True},
        ]
        r = self.call("reactome_pathways", {"accession": "p23458"}, FakeHTTP({"/mapping/UniProt/": payload}))
        self.assertTrue(r.ok, r.error)
        self.assertEqual(r.data["total"], 2)
        self.assertEqual(r.data["pathways"][0]["stId"], "R-HSA-1")
        not_found = http.HttpError("HTTP 404 for https://reactome.org/x NOT_FOUND")
        r = self.call("reactome_pathways", {"accession": "P00000"}, FakeHTTP({"/mapping/UniProt/": not_found}))
        self.assertTrue(r.ok and r.empty)


class OpenFDATests(ToolCase):
    def test_label_focuses_requested_indication_and_escapes_query(self):
        long_ind = ("1.1 Rheumatoid arthritis. " * 10
                    + "1.6 Crohn's Disease DrugX is indicated for adults with Crohn's disease. "
                    + "Limitations of Use: do not combine. " * 5)
        payload = {"results": [{
            "set_id": "set-1", "effective_time": "20261119", "boxed_warning": ["WARNING: serious infections"],
            "indications_and_usage": [long_ind], "warnings_and_cautions": ["warn"],
            "mechanism_of_action": ["DrugX binds the p40 subunit of IL-12 and IL-23."],
            "openfda": {"brand_name": ["BrandX"], "generic_name": ["DRUGX"],
                        "manufacturer_name": ["Maker"], "spl_set_id": ["set-1"],
                        "application_number": ["NDA1"]},
        }]}
        fake = FakeHTTP({"label.json": payload})
        r = self.call("openfda_label", {"drug": 'Drug"X', "indication": "Crohn"}, fake)
        self.assertTrue(r.ok, r.error)
        search = fake.calls[0][1]["search"]
        self.assertIn('\\"', search)       # quotes escaped
        self.assertIn("openfda.brand_name", search)
        lab = r.data["labels"][0]
        self.assertTrue(lab["indication_matched"])
        self.assertIn("1.6 Crohn's Disease", lab["indications_and_usage"])
        self.assertLess(len(lab["indications_and_usage"]), 1200, "indication excerpt must stay bounded")
        self.assertEqual(r.source, "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=set-1")
        self.assertIn("boxed warning: YES", r.summary)
        self.assertIn("mechanism: DrugX binds the p40 subunit of IL-12 and IL-23.", r.summary)

    def test_label_indication_matching_handles_possessives(self):
        """Label text uses Crohn’s/Crohn's; callers pass Crohn disease."""
        text = "1.6 Crohn’s Disease DrugX is indicated for adults with Crohn’s disease. Limitations of Use."
        payload = {"results": [{
            "set_id": "set-2", "effective_time": "20261119", "boxed_warning": ["WARNING"],
            "indications_and_usage": [text], "warnings_and_cautions": [],
            "openfda": {"brand_name": ["BrandX"], "generic_name": ["DRUGX"],
                        "spl_set_id": ["set-2"]},
        }]}
        r = self.call("openfda_label", {"drug": "DrugX", "indication": "Crohn disease"},
                      FakeHTTP({"label.json": payload}))
        self.assertTrue(r.ok, r.error)
        lab = r.data["labels"][0]
        self.assertTrue(lab["indication_matched"])
        self.assertIn("Crohn’s disease", lab["indications_and_usage"])
        self.assertIn("MATCHED in indications", r.summary)
        # A genuinely unrelated indication still reports no match.
        r = self.call("openfda_label", {"drug": "DrugX", "indication": "psoriasis"},
                      FakeHTTP({"label.json": payload}))
        self.assertFalse(r.data["labels"][0]["indication_matched"])
        self.assertIn("NOT FOUND in indications", r.summary)

    def test_label_prefers_requested_indication_across_multiple_brands(self):
        def lab(set_id, brand, ind):
            return {"set_id": set_id, "effective_time": "20260720",
                    "indications_and_usage": [ind],
                    "mechanism_of_action": ["Ruxolitinib inhibits JAK1 and JAK2."],
                    "openfda": {"brand_name": [brand], "generic_name": ["RUXOLITINIB"],
                                "spl_set_id": [set_id]}}
        payload = {"results": [
            lab("topical-set", "OPZELURA", "OPZELURA is indicated for topical treatment of vitiligo."),
            lab("oral-set", "JAKAFI", "JAKAFI is indicated for treatment of intermediate or high-risk myelofibrosis."),
        ]}
        fake = FakeHTTP({"label.json": payload})
        r = self.call("openfda_label", {"drug": "ruxolitinib", "indication": "myelofibrosis", "limit": 1}, fake)
        self.assertTrue(r.ok, r.error)
        self.assertGreaterEqual(fake.calls[0][1]["limit"], 2)
        self.assertEqual(len(r.data["labels"]), 1)
        self.assertEqual(r.data["labels"][0]["brand_name"], "JAKAFI")
        self.assertTrue(r.data["labels"][0]["indication_matched"])
        self.assertEqual(r.source, "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=oral-set")
        # Without a matching indication, return the original order/limit.
        r2 = self.call("openfda_label", {"drug": "ruxolitinib", "indication": "nonexistent disease"}, fake)
        self.assertFalse(r2.data["labels"][0]["indication_matched"])
        self.assertEqual(r2.data["labels"][0]["brand_name"], "OPZELURA")

    def test_label_no_match_is_empty_not_error(self):
        err = http.HttpError('HTTP 404 for url {"error":{"code":"NOT_FOUND","message":"No matches found!"}}')
        r = self.call("openfda_label", {"drug": "nothing"}, FakeHTTP({"label.json": err}))
        self.assertTrue(r.ok and r.empty)

    def test_adverse_events_keeps_noncausal_caveat(self):
        count = {"results": [{"term": "PAIN", "count": 5}, {"term": "NAUSEA", "count": 8}]}
        meta = {"meta": {"results": {"total": 1234}}, "results": [{}]}

        def route(url, params):
            return count if "count" in params else meta

        fake = FakeHTTP({"event.json": route})
        r = self.call("openfda_adverse_events", {"drug": "DrugX", "serious_only": True, "limit": 1}, fake)
        self.assertTrue(r.ok, r.error)
        self.assertEqual(r.data["reports_total"], 1234)
        self.assertEqual(r.data["top_reactions"][0]["term"], "NAUSEA")
        self.assertIn("serious:1", fake.calls[0][1]["search"])
        self.assertIn("not incidence", r.summary.lower())
        self.assertIn("causation", r.summary.lower())

    def test_approvals_falls_back_to_brand_and_builds_url(self):
        generic = http.HttpError("HTTP 404 NOT_FOUND")
        payload = {"results": [{
            "application_number": "NDA218347", "sponsor_name": "ABBVIE",
            "products": [{"brand_name": "RINVOQ", "active_ingredients": [{"name": "UPADACITINIB", "strength": "15MG"}],
                          "dosage_form": "TABLET", "route": "ORAL", "marketing_status": "Prescription"}],
            "submissions": [
                {"submission_type": "ORIG", "submission_status": "AP", "submission_status_date": "20190816"},
                {"submission_type": "SUPPL", "submission_status": "AP", "submission_status_date": "20240522"},
                {"submission_type": "SUPPL", "submission_status": "TA", "submission_status_date": "20250101"},
            ],
        }]}
        calls = []

        def route(url, params):
            calls.append(params["search"])
            if "active_ingredients.name" in params["search"]:
                raise generic
            return payload

        fake = FakeHTTP({"drugsfda.json": route})
        r = self.call("openfda_drug_approvals", {"drug": "Rinvoq"}, fake)
        self.assertTrue(r.ok, r.error)
        self.assertEqual(len(calls), 2)
        self.assertIn("brand_name", calls[1])
        app = r.data["applications"][0]
        self.assertEqual(app["approval_count"], 2)
        self.assertEqual(app["latest_approval_date"], "20240522")
        self.assertIn("ApplNo=218347", r.source)


class TrialResultsTests(unittest.TestCase):
    def test_parses_posted_outcome_values_and_empty_results(self):
        from mycelia.tools import bio
        reg = build_registry(http_cache=False)
        payload = {
            "hasResults": True,
            "protocolSection": {
                "identificationModule": {"nctId": "NCT03345836", "briefTitle": "Upadacitinib in Crohn disease"},
                "statusModule": {"overallStatus": "COMPLETED"},
                "designModule": {"phases": ["PHASE3"], "enrollmentInfo": {"count": 495}},
                "armsInterventionsModule": {"interventions": [{"name": "Upadacitinib"}]},
            },
            "resultsSection": {"outcomeMeasuresModule": {"outcomeMeasures": [{
                "type": "PRIMARY", "title": "Clinical remission at week 12", "unitOfMeasure": "percent",
                "description": "CDAI < 150", "timeFrame": "Week 12",
                "groups": [{"id": "OG0", "title": "Placebo"}, {"id": "OG1", "title": "Upadacitinib 45 mg"}],
                "denoms": [{"units": "Participants", "counts": [{"groupId": "OG0", "value": "171"}, {"groupId": "OG1", "value": "324"}]}],
                "classes": [{"categories": [{"measurements": [
                    {"groupId": "OG0", "value": "21.1", "lowerLimit": "14.9", "upperLimit": "27.2"},
                    {"groupId": "OG1", "value": "38.9", "lowerLimit": "33.6", "upperLimit": "44.2"},
                ]}]}],
            }]}, "adverseEventsModule": {"timeFrame": "12 weeks", "seriousEvents": [{"term": "Infection"}], "otherEvents": []}},
        }
        with patch.object(bio.http, "get_json", return_value=payload) as get:
            r = reg.call("clinicaltrials_results", {"nct_id": "nct03345836"})
        self.assertTrue(r.ok, r.error)
        self.assertFalse(r.empty)
        self.assertIn("Placebo n=171: 21.1 (95% CI 14.9–27.2)", r.summary)
        self.assertIn("Upadacitinib 45 mg n=324: 38.9 (95% CI 33.6–44.2)", r.summary)
        self.assertIn("1 serious event term(s), 0 other event term(s)", r.summary)
        self.assertIn("TITLE_ABS:<drug> AND TITLE_ABS:<disease>", r.summary)
        self.assertEqual(r.data["nct"], "NCT03345836")
        self.assertEqual(len(r.data["outcomes"]), 1)
        self.assertEqual(r.source, "https://clinicaltrials.gov/study/NCT03345836")
        no_results = {
            "hasResults": False,
            "protocolSection": {"identificationModule": {"nctId": "NCT00000001", "briefTitle": "No results study"},
                                "statusModule": {"overallStatus": "TERMINATED", "whyStopped": "Futility"},
                                "designModule": {"phases": ["PHASE2"]}},
        }
        with patch.object(bio.http, "get_json", return_value=no_results):
            r = reg.call("clinicaltrials_results", {"nct_id": "NCT00000001"})
        self.assertTrue(r.ok, r.error)
        self.assertTrue(r.empty)
        self.assertIn("posted results: NO", r.summary)
        self.assertIn("Futility", r.summary)
        self.assertEqual(r.data["outcomes"], [])

    def test_multi_timepoint_outcome_uses_final_timepoint_and_analysis(self):
        from mycelia.tools import bio
        reg = build_registry(http_cache=False)
        payload = {
            "hasResults": True,
            "protocolSection": {
                "identificationModule": {"nctId": "NCT04592874", "briefTitle": "AL002 in early AD"},
                "statusModule": {"overallStatus": "COMPLETED"},
                "designModule": {"phases": ["PHASE2"], "enrollmentInfo": {"count": 356}},
                "armsInterventionsModule": {"interventions": [{"name": "AL002"}]},
            },
            "resultsSection": {"outcomeMeasuresModule": {"outcomeMeasures": [{
                "type": "PRIMARY", "title": "CDR-SB change", "unitOfMeasure": "score",
                "groups": [{"id": "OG0", "title": "Placebo"}, {"id": "OG1", "title": "AL002 40 mg/kg"}],
                "classes": [
                    {"title": "Week 24 Change from Baseline", "categories": [{"measurements": [
                        {"groupId": "OG0", "value": "1.15"}, {"groupId": "OG1", "value": "0.80"}]}]},
                    {"title": "Week 96 Change from Baseline", "categories": [{"measurements": [
                        {"groupId": "OG0", "value": "3.48"}, {"groupId": "OG1", "value": "3.61"}]}]},
                ],
                "analyses": [{
                    "groupIds": ["OG1", "OG0"], "groupDescription": "Week 96 timepoint",
                    "pValue": "0.8489", "paramValue": "0.13",
                    "ciLowerLimit": "-1.18", "ciUpperLimit": "1.43", "ciPctValue": "95",
                }],
            }]}},
        }
        with patch.object(bio.http, "get_json", return_value=payload):
            r = reg.call("clinicaltrials_results", {"nct_id": "NCT04592874"})
        self.assertTrue(r.ok, r.error)
        self.assertIn("timepoint: Week 96 Change from Baseline", r.summary)
        self.assertIn("Placebo: 3.48 vs AL002 40 mg/kg: 3.61", r.summary)
        self.assertNotIn("Week 24", r.summary)
        self.assertIn("p=0.8489", r.summary)
        self.assertIn("difference 0.13", r.summary)
        self.assertEqual(r.data["outcomes"][0]["timepoint"], "Week 96 Change from Baseline")
        self.assertEqual(r.data["outcomes"][0]["analyses"][0]["p_value"], "0.8489")

    def test_rejects_bad_nct_id(self):
        reg = build_registry(http_cache=False)
        r = reg.call("clinicaltrials_results", {"nct_id": "12345"})
        self.assertFalse(r.ok)
        self.assertIn("NCT id", r.error)


class RegistryTests(unittest.TestCase):
    def test_new_tools_registered_and_role_scoped(self):
        reg = build_registry(http_cache=False)
        names = {t.name for t in reg.all()}
        expected = {
            "chembl_target_mechanisms", "clinvar_gene_variants", "gwas_catalog_associations",
            "human_protein_atlas", "string_interactions", "reactome_pathways",
            "openfda_label", "openfda_adverse_events", "openfda_drug_approvals",
            "clinicaltrials_results",
        }
        self.assertTrue(expected <= names, expected - names)
        self.assertIn("redteam", ROLES)
        red = reg.names_for_role("redteam")
        self.assertTrue(red)
        self.assertLessEqual(len(red), 15, "redteam sees a focused registry, not all tools")
        self.assertIn("openfda_label", red)
        self.assertIn("clinicaltrials_search", red)
        self.assertNotIn("uniprot_entry", red)
        self.assertIn("openfda_label", reg.names_for_role("clinical"))
        self.assertNotIn("openfda_label", reg.names_for_role("literature"))
        # Schema validation still rejects missing required arguments before any tool runs.
        r = reg.call("openfda_label", {})
        self.assertFalse(r.ok)
        self.assertIn("missing required parameter", r.error)


if __name__ == "__main__":
    unittest.main()
