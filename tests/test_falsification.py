"""Adversarial redteam role, falsification scheduling and structured stances."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from mycelia.agents import Critic, Job, Worker, normalize_stance, quote_in_summary
from mycelia.blackboard import Artifact, Blackboard, Provenance
from mycelia.config import Config
from mycelia.evidence import build_ledger
from mycelia.llm import Completion, ToolCall
from mycelia.loop import Harness
from mycelia.tools import ToolRegistry, ToolResult


class HarvestTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.bb = Blackboard("Is JAK1 valid for Crohn disease?", Path(tmp.name))
        self.addCleanup(self.bb.close)
        self.worker = Worker(None, Config(demo=False), ToolRegistry())
        self.target = Artifact(
            "finding", "FDA label indicates RINVOQ for Crohn disease",
            {"summary": "A sufficiently long original claim about JAK1 in Crohn disease.",
             "stance": "supports",
             "claim": {"subject": "JAK1", "predicate": "regulatory_approval", "object": "Crohn disease"}},
            Provenance(agent="clinical", tool="openfda_label", source="https://dailymed.nlm.nih.gov/x",
                       result_hash="abc"),
        )
        self.bb.add(self.target)
        self.bb.set_verdict(self.target.id, "admit", "grounded", 0.9)

    def test_redteam_finding_inherits_claim_context_and_stance(self):
        result = ToolResult(ok=True, tool="openfda_label", source="https://dailymed.nlm.nih.gov/x",
                            summary="Boxed warning: serious infections, mortality, malignancy, MACE, thrombosis.")
        text = json.dumps({"findings": [{
            "title": "Boxed warning limits safety margin",
            "summary": "The FDA label carries a boxed warning for serious infections and MACE.",
            "source": result.source, "result_index": 1, "confidence": 0.9,
        }]})
        job = Job("redteam", "Try to refute admitted claim", target_artifact=self.target.id)
        arts = self.worker._harvest(job, text, [result], self.bb)
        self.assertEqual(len(arts), 1)
        data = arts[0].data
        self.assertEqual(data["stance"], "opposes")
        self.assertEqual(data["challenge_target"], self.target.id)
        self.assertEqual(data["claim"]["subject"], "JAK1")
        self.assertEqual(data["claim"]["object"], "Crohn disease")
        self.assertEqual(data["claim"]["predicate"], "challenge")
        self.assertEqual(arts[0].provenance.agent, "redteam")
        self.assertEqual(arts[0].provenance.tool, "openfda_label")
        self.assertTrue(arts[0].provenance.grounded)

    def test_explicit_qualifies_and_claim_fields_are_preserved(self):
        result = ToolResult(ok=True, tool="human_protein_atlas",
                            source="https://www.proteinatlas.org/ENSG1-JAK1", summary="Low tissue specificity")
        text = json.dumps({"findings": [{
            "title": "Broad expression", "summary": "JAK1 expression has low tissue specificity.",
            "source": result.source, "result_index": 1, "confidence": 0.6,
            "stance": "qualifies",
            "claim": {"subject": "JAK1", "predicate": "safety_by_expression", "object": "Crohn disease"},
        }]})
        job = Job("redteam", "Try to refute", target_artifact=self.target.id)
        art, = self.worker._harvest(job, text, [result], self.bb)
        self.assertEqual(art.data["stance"], "qualifies")
        self.assertEqual(art.data["claim"]["predicate"], "safety_by_expression")
        self.assertEqual(art.data["challenge_target"], self.target.id)

    def test_redteam_no_findings_is_not_auto_harvested(self):
        result = ToolResult(ok=True, tool="openfda_label", source="https://dailymed.nlm.nih.gov/x",
                            summary="Label checked; no new counter-evidence in this excerpt.")
        text = json.dumps({
            "findings": [], "dead_end": True,
            "note": "no admitted counter-evidence found in the FDA label and trial registry",
        })
        before = len(self.bb.artifacts)
        job = Job("redteam", "Try to refute", target_artifact=self.target.id)
        job.steps = 1
        arts = self.worker._harvest(job, text, [result], self.bb)
        self.assertEqual(arts, [])
        self.assertEqual(len(self.bb.artifacts), before, "a raw redteam search result must not become a challenge")
        self.assertTrue(job.redteam_cleared)
        self.assertIn("no admitted counter-evidence", job.note)

    def test_redteam_missing_findings_after_tools_is_not_a_clean_pass(self):
        job = Job("redteam", "Try to refute", target_artifact=self.target.id)
        job.steps = 1
        arts = self.worker._harvest(job, "{}", [], self.bb)
        self.assertEqual(arts, [])
        self.assertFalse(job.redteam_cleared)
        self.assertIn("not structured JSON", job.note)

    def test_redteam_structured_empty_without_tool_calls_is_not_a_clean_pass(self):
        job = Job("redteam", "Try to refute", target_artifact=self.target.id)
        job.steps = 0
        arts = self.worker._harvest(job, json.dumps({"findings": [], "dead_end": True}), [], self.bb)
        self.assertEqual(arts, [])
        self.assertFalse(job.redteam_cleared)
        self.assertIn("no tool calls", job.note)

    def test_redteam_supports_claim_is_downgraded_to_context(self):
        result = ToolResult(ok=True, tool="pubmed_search", source="https://pubmed.ncbi.nlm.nih.gov/1/",
                            summary="A supportive background record.")
        text = json.dumps({"findings": [{
            "title": "Background", "summary": "A sufficiently long background finding from redteam.",
            "result_index": 1, "confidence": 0.8, "stance": "supports",
        }]})
        job = Job("redteam", "Try to refute", target_artifact=self.target.id)
        job.steps = 1
        art, = self.worker._harvest(job, text, [result], self.bb)
        self.assertEqual(art.data["stance"], "context")
        self.assertTrue(job.redteam_cleared)

    def test_normal_worker_structured_claim_and_legacy_default(self):
        result = ToolResult(ok=True, tool="pubmed_search", source="https://pubmed.ncbi.nlm.nih.gov/1/",
                            summary="A trial in Crohn disease.")
        text = json.dumps({"findings": [
            {"title": "Structured", "summary": "A sufficiently long finding about a clinical trial.",
             "result_index": 1, "confidence": 0.8, "stance": "supports",
             "claim": {"subject": "JAK1", "predicate": "clinical_precedent", "object": "Crohn disease"}},
            {"title": "Unstructured", "summary": "Another sufficiently long finding without extra fields.",
             "result_index": 1, "confidence": 0.6},
        ]})
        arts = self.worker._harvest(Job("literature", "Check the trial"), text, [result], self.bb)
        by_title = {a.title: a for a in arts}
        self.assertEqual(by_title["Structured"].data["claim"]["subject"], "JAK1")
        self.assertEqual(by_title["Structured"].data["stance"], "supports")
        self.assertNotIn("challenge_target", by_title["Structured"].data)
        self.assertEqual(by_title["Unstructured"].data["stance"], "supports")
        self.assertNotIn("claim", by_title["Unstructured"].data)

    def test_auto_harvest_is_context_not_support(self):
        result = ToolResult(ok=True, tool="pubmed_search", source="https://pubmed.ncbi.nlm.nih.gov/2/",
                            summary="A raw tool result the worker never summarised.")
        arts = self.worker._harvest(Job("literature", "Check the trial"), "not json", [result], self.bb)
        self.assertEqual(len(arts), 1)
        self.assertTrue(arts[0].data["auto_harvested"])
        self.assertEqual(arts[0].data["stance"], "context")
        self.assertTrue(arts[0].data["claimed_confidence"] < 0.5)

    def test_explicit_empty_findings_is_not_auto_harvested(self):
        result = ToolResult(ok=True, tool="pubmed_search", source="https://pubmed.ncbi.nlm.nih.gov/2/",
                            summary="Only titles; no outcomes were reported in the returned listing.")
        job = Job("clinical", "Find outcomes")
        text = json.dumps({"findings": [], "note": "Listings only; no outcome data", "next_questions": ["Fetch results"]})
        arts = self.worker._harvest(job, text, [result], self.bb)
        self.assertEqual(arts, [], "an explicit empty findings list must not be replaced by raw output")
        self.assertEqual(job.note, "Listings only; no outcome data")

    def test_new_tool_row_url_is_verified_as_citation(self):
        row = "https://www.ncbi.nlm.nih.gov/clinvar/variation/11/"
        result = ToolResult(ok=True, tool="clinvar_gene_variants",
                            source="https://www.ncbi.nlm.nih.gov/clinvar/?term=NOD2",
                            summary="ClinVar results", data={"variants": [{"url": row}]})
        text = json.dumps({"findings": [{
            "title": "ClinVar variant", "summary": "A sufficiently long finding citing one returned ClinVar record.",
            "source": row, "result_index": 1, "confidence": 0.7,
        }]})
        art, = self.worker._harvest(Job("target", "Check ClinVar"), text, [result], self.bb)
        self.assertEqual(art.provenance.source, row)
        self.assertEqual(art.provenance.tool, "clinvar_gene_variants")

    def test_europe_pmc_quote_cited_by_pubmed_url_is_grounded(self):
        """Europe PMC rows carry both an article URL and PMID; citing the
        equivalent PubMed URL must resolve to the returned record instead of
        being rejected as a model assertion (observed on STABILITY / PLA2G7)."""
        result = ToolResult(
            ok=True, tool="europepmc_abstracts",
            source="https://europepmc.org/search?query=TITLE_ABS%3Adarapladib+AND+TITLE_ABS%3Acoronary",
            summary=("[2014] Darapladib for preventing ischemic events in stable coronary heart disease.\n"
                     "  N Engl J Med · PMID 24678955 · cited 446\n"
                     "  Conclusions In patients with stable coronary heart disease, darapladib did not "
                     "significantly reduce the risk of the primary composite end point of cardiovascular "
                     "death, myocardial infarction, or stroke."),
            data={"hits": [{
                "pmid": "24678955", "title": "Darapladib for preventing ischemic events in stable coronary heart disease",
                "url": "https://europepmc.org/article/MED/24678955", "doi": "",
            }]},
        )
        text = json.dumps({"findings": [{
            "title": "STABILITY: no significant benefit",
            "summary": "In STABILITY, darapladib did not significantly reduce the primary composite endpoint.",
            "source": "https://pubmed.ncbi.nlm.nih.gov/24678955/", "result_index": 1,
            "confidence": 0.94, "stance": "opposes",
            "claim": {"subject": "PLA2G7", "predicate": "clinical_efficacy",
                      "object": "stable coronary heart disease"},
            "quote": "darapladib did not significantly reduce the risk of the primary composite end point",
        }]})
        art, = self.worker._harvest(Job("clinical", "Check STABILITY"), text, [result], self.bb)
        self.assertTrue(art.provenance.grounded)
        self.assertEqual(art.provenance.tool, "europepmc_abstracts")
        self.assertEqual(art.provenance.source, "https://europepmc.org/article/MED/24678955")
        self.assertTrue(art.data["quote_verified"])
        self.assertIsNone(Critic(None, None)._hard_gates(art)[0])

    def test_quote_gate_accepts_verbatim_span(self):
        result = ToolResult(ok=True, tool="opentargets_disease_targets",
                            source="https://platform.opentargets.org/disease/MONDO_0005011/associations",
                            summary="Open Targets: JAK1 ranks #14 with score 0.564 among 6,355 Crohn disease targets.")
        text = json.dumps({"findings": [{
            "title": "JAK1 rank", "summary": "JAK1 ranks 14th for Crohn disease with score 0.564.",
            "source": result.source, "result_index": 1, "confidence": 0.8,
            "quote": "JAK1 ranks #14 with score 0.564",
        }]})
        art, = self.worker._harvest(Job("target", "Check ranking"), text, [result], self.bb)
        self.assertTrue(art.data["quote_verified"])
        self.assertEqual(art.data["quote"], "JAK1 ranks #14 with score 0.564")
        self.assertIsNone(Critic(None, None)._hard_gates(art)[0])

    def test_quote_gate_rejects_fabricated_or_paraphrased_quote(self):
        result = ToolResult(ok=True, tool="opentargets_disease_targets",
                            source="https://platform.opentargets.org/disease/MONDO_0005011/associations",
                            summary="Open Targets: JAK1 ranks #14 with score 0.564 among 6,355 Crohn disease targets.")
        for quote in ["JAK1 is the number one approved target", "JAK1 ranks #1", "JAK1 ranks 14th", "short"]:
            with self.subTest(quote=quote):
                text = json.dumps({"findings": [{
                    "title": "JAK1 rank", "summary": "A sufficiently long finding about the JAK1 ranking.",
                    "source": result.source, "result_index": 1, "confidence": 0.8, "quote": quote,
                }]})
                art, = self.worker._harvest(Job("target", "Check ranking"), text, [result], self.bb)
                self.assertFalse(art.data["quote_verified"], quote)
                verdict, score, reason = Critic(None, None)._hard_gates(art)
                self.assertEqual(verdict, "reject")
                self.assertEqual(score, 0.0)
                self.assertIn("quoted text does not appear", reason)

    def test_quote_normalization_and_optional_legacy(self):
        self.assertTrue(quote_in_summary("Crohn’s   disease (CD)", "RINVOQ for Crohn's disease (CD) in adults"))
        self.assertFalse(quote_in_summary("Crohn disease", "Crohn’s disease"))
        self.assertFalse(quote_in_summary("short", "short"))
        result = ToolResult(ok=True, tool="pubmed_search", source="https://pubmed.ncbi.nlm.nih.gov/1/",
                            summary="A sufficiently informative trial result summary.")
        text = json.dumps({"findings": [{
            "title": "No quote", "summary": "A sufficiently long legacy-style finding without a quote field.",
            "source": result.source, "result_index": 1, "confidence": 0.7,
        }]})
        art, = self.worker._harvest(Job("literature", "Check"), text, [result], self.bb)
        self.assertNotIn("quote_verified", art.data)
        self.assertIsNone(Critic(None, None)._hard_gates(art)[0])

    def test_invalid_citation_is_rejected(self):
        result = ToolResult(ok=True, tool="clinvar_gene_variants",
                            source="https://www.ncbi.nlm.nih.gov/clinvar/?term=NOD2",
                            summary="ClinVar results", data={"variants": [{"url": "https://www.ncbi.nlm.nih.gov/clinvar/variation/11/"}]})
        text = json.dumps({"findings": [{
            "title": "Bad citation", "summary": "A sufficiently long finding citing an invented record URL.",
            "source": "https://www.ncbi.nlm.nih.gov/clinvar/variation/999/", "result_index": 1,
        }]})
        art, = self.worker._harvest(Job("target", "Check ClinVar"), text, [result], self.bb)
        self.assertEqual(art.provenance.tool, "model_assertion")
        self.assertFalse(art.provenance.grounded)


class WorkerClosingTurnTests(unittest.TestCase):
    def test_worker_gets_a_final_no_tool_turn_after_last_tool_call(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        bb = Blackboard("Check a record", Path(tmp.name))
        self.addCleanup(bb.close)
        reg = ToolRegistry()

        @reg.add("lookup", "test", ("literature",), "Look up a record.",
                 {"type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]})
        def lookup(q: str) -> ToolResult:
            return ToolResult(ok=True, summary="alpha beta result confirmed", source="test://record/1")

        calls = []

        class Client:
            def complete(self, messages, *, model=None, tools=None, max_tokens=None, **kw):
                calls.append({"tools": tools, "messages": list(messages)})
                if len(calls) == 1:
                    assert tools is not None, "tool definitions must be offered before the budget is spent"
                    return Completion(tool_calls=[ToolCall("lookup", {"q": "record"})])
                # Closing synthesis turn: no tools may be offered.
                self.assert_closing(tools, messages)
                return Completion(text=json.dumps({"findings": [{
                    "title": "Confirmed record",
                    "summary": "The record was confirmed as alpha beta result.",
                    "source": "test://record/1", "result_index": 1, "confidence": 0.8,
                    "quote": "alpha beta result confirmed", "stance": "supports",
                    "claim": {"subject": "JAK1", "predicate": "valid_target", "object": "Crohn disease"},
                }]}))

            @staticmethod
            def assert_closing(tools, messages):
                assert tools is None, "closing turn must not offer tools"
                assert "Tool-call budget reached" in messages[-1]["content"]

        cfg = Config(provider="mock", max_job_steps=1)
        worker = Worker(Client(), cfg, reg)
        job = Job("literature", "Check the record")
        arts = worker.run(job, bb)
        self.assertEqual(len(calls), 2)
        self.assertEqual(job.steps, 1, "exactly one tool call was made")
        self.assertEqual(len(arts), 1)
        art = arts[0]
        self.assertEqual(art.title, "Confirmed record")
        self.assertTrue(art.data["quote_verified"])
        self.assertEqual(art.data["stance"], "supports")
        self.assertEqual(art.data["claim"]["subject"], "JAK1")
        self.assertFalse(art.data.get("auto_harvested", False))
        self.assertEqual(job.note, "1 artifact")

    def test_worker_that_claims_tools_unavailable_without_calling_is_nudged_once(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        bb = Blackboard("Check a record", Path(tmp.name))
        self.addCleanup(bb.close)
        reg = ToolRegistry()

        @reg.add("lookup", "test", ("clinical",), "Look up a record.",
                 {"type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]})
        def lookup(q: str) -> ToolResult:
            return ToolResult(ok=True, summary="alpha beta result confirmed", source="test://record/1")

        calls = []

        class Client:
            def complete(self, messages, *, model=None, tools=None, max_tokens=None, **kw):
                calls.append(list(messages))
                if len(calls) == 1:
                    return Completion(text="The listed clinical tools are unavailable in this run.")
                if len(calls) == 2:
                    assert tools is not None
                    return Completion(tool_calls=[ToolCall("lookup", {"q": "record"})])
                assert tools is None
                return Completion(text=json.dumps({"findings": [{
                    "title": "Confirmed record",
                    "summary": "The record was confirmed as alpha beta result.",
                    "source": "test://record/1", "result_index": 1, "confidence": 0.8,
                    "quote": "alpha beta result confirmed", "stance": "supports",
                    "claim": {"subject": "JAK1", "predicate": "valid_target", "object": "Crohn disease"},
                }]}))

        worker = Worker(Client(), Config(provider="mock", max_job_steps=1), reg)
        job = Job("clinical", "Check the record")
        arts = worker.run(job, bb)
        self.assertEqual(len(calls), 3, "one nudge, one tool call, one closing turn")
        self.assertIn("made no tool call", calls[1][-1]["content"])
        self.assertIn("are live and available", calls[1][-1]["content"])
        self.assertEqual(job.steps, 1)
        self.assertEqual(len(arts), 1)
        self.assertTrue(arts[0].data["quote_verified"])
        self.assertFalse(arts[0].data.get("auto_harvested", False))


class StanceTests(unittest.TestCase):
    def test_aliases(self):
        self.assertEqual(normalize_stance("Contradicting"), "opposes")
        self.assertEqual(normalize_stance("supporting"), "supports")
        self.assertEqual(normalize_stance("mixed"), "qualifies")
        self.assertEqual(normalize_stance("neutral"), "context")
        self.assertEqual(normalize_stance("nonsense", default="opposes"), "opposes")
        self.assertEqual(normalize_stance(None), "supports")

    def test_worker_prompt_requests_stance_and_claim_for_both_roles(self):
        from mycelia.agents import WORKER_SYSTEM, REDTEAM_RULES, CHALLENGE_RULES, ORCH_SYSTEM, CRITIC_SYSTEM
        self.assertIn('"stance"', WORKER_SYSTEM)
        self.assertIn('"claim"', WORKER_SYSTEM)
        self.assertIn("CLAIM CALIBRATION", WORKER_SYSTEM)
        self.assertIn("target gene symbol", WORKER_SYSTEM)
        self.assertIn("bookkeeping", WORKER_SYSTEM.lower())
        self.assertIn("target gene symbol", ORCH_SYSTEM)
        self.assertIn("bookkeeping", CRITIC_SYSTEM.lower())
        self.assertIn("REDTEAM", REDTEAM_RULES)
        self.assertIn("challenge", CHALLENGE_RULES.lower())


class LoopFalsificationTests(unittest.TestCase):
    def make_harness(self, tmp, *, max_cycles=2, jobs_per_cycle=1):
        cfg = Config(provider="mock", run_dir=Path(tmp), falsify=True, max_workers=1,
                     jobs_per_cycle=jobs_per_cycle, max_cycles=max_cycles, stall_cycles=0,
                     induce_every=99, max_challenges_per_cycle=1)
        h = Harness("Is JAK1 valid for Crohn disease?", cfg)
        self.addCleanup(h.bb.close)
        h.orch.seed = Mock(return_value=["Is JAK1 valid for Crohn disease?"])
        h.orch.plan = Mock(return_value=([], "", [], []))
        h.critic.judge = Mock(return_value=("admit", 0.9, "grounded in returned record"))
        self.support_ids = []
        self.challenge_ids = []

        def fake_run(job, bb, on_event=None, stopped=None):
            job.steps = 1
            if job.role == "redteam":
                art = Artifact(
                    "finding", "Boxed warning limits safety margin",
                    {"summary": "The FDA label carries a boxed warning for serious infections, MACE and thrombosis.",
                     "stance": "opposes", "challenge_target": job.target_artifact,
                     "claim": {"subject": "JAK1", "predicate": "safety_margin", "object": "Crohn disease"}},
                    Provenance(agent="redteam", tool="openfda_label", source="https://dailymed.nlm.nih.gov/x",
                               result_hash="opp"),
                )
                bb.add(art)
                job.artifacts = [art.id]
                self.challenge_ids.append(art.id)
                return [art]
            art = Artifact(
                "finding", "JAK1 ranks in Crohn disease targets",
                {"summary": "JAK1 is associated with Crohn disease with a strong Open Targets score.",
                 "stance": "supports",
                 "claim": {"subject": "JAK1", "predicate": "target_association", "object": "Crohn disease"}},
                Provenance(agent="target", tool="opentargets_disease_targets",
                           source="https://platform.opentargets.org/disease/MONDO_0005011/associations",
                           result_hash="sup"),
            )
            bb.add(art)
            job.artifacts = [art.id]
            self.support_ids.append(art.id)
            return [art]

        h.worker.run = fake_run
        return h

    def events(self, h):
        return [json.loads(line) for line in (h.run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()]

    def test_admitted_support_queues_falsification_and_challenge_contests_dossier(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        h = self.make_harness(tmp.name)
        h.start()
        h.join(5)
        self.assertFalse(h.running)
        self.assertFalse(h.failed, h.stop_reason)
        self.assertEqual(h.bb.cycle, 2)
        self.assertEqual(len(self.support_ids), 1)
        self.assertEqual(len(self.challenge_ids), 1)
        # Cycle 2 ran a redteam job targeting the admitted claim, without a planner request.
        red_jobs = [j for j in h.history if j.role == "redteam"]
        self.assertEqual(len(red_jobs), 1)
        self.assertEqual(red_jobs[0].target_artifact, self.support_ids[0])
        q = next(q for q in h.bb.frontier.values() if q.origin == f"falsify:{self.support_ids[0]}")
        self.assertEqual(q.status, "closed")
        self.assertIn("challenged by", q.closed_reason)
        evs = self.events(h)
        self.assertEqual(len([e for e in evs if e["kind"] == "falsification_challenge"]), 1)
        self.assertEqual(len([e for e in evs if e["kind"] == "cycle_end"]), 2)
        led = build_ledger(h.bb)
        g = led["groups"][0]
        self.assertEqual(g["posture"], "contested")
        self.assertEqual(g["support_count"], 1)
        self.assertEqual(g["oppose_count"], 1)
        self.assertEqual(g["oppose_ids"], self.challenge_ids)
        self.assertEqual(len(led["conflicts"]), 1)
        self.assertTrue(g["next_checks"])

    def test_final_cycle_support_gets_redteam_grace_cycle(self):
        """A support admitted in the final allowed cycle still gets challenged:
        the loop grants one falsification cycle instead of silently stopping
        before redteam can run."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        h = self.make_harness(tmp.name, max_cycles=1)
        h.start()
        h.join(5)
        self.assertFalse(h.running)
        self.assertFalse(h.failed, h.stop_reason)
        self.assertEqual(h.bb.cycle, 2, "one grace falsification cycle should run")
        self.assertEqual(h.stop_reason, "cycle limit reached")
        red = [j for j in h.history if j.role == "redteam"]
        self.assertEqual(len(red), 1)
        self.assertEqual(red[0].target_artifact, self.support_ids[0])
        q = next(q for q in h.bb.frontier.values() if q.origin == f"falsify:{self.support_ids[0]}")
        self.assertEqual(q.status, "closed")
        self.assertIn("challenged by", q.closed_reason)
        evs = self.events(h)
        self.assertEqual(len([e for e in evs if e["kind"] == "falsify_grace"]), 1)
        self.assertEqual(len([e for e in evs if e["kind"] == "falsification_challenge"]), 1)
        self.assertEqual(len([e for e in evs if e["kind"] == "cycle_end"]), 2)

    def test_redteam_without_counterevidence_closes_clear_and_survives(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        h = self.make_harness(tmp.name)
        support_job = h.worker.run

        def fake_run(job, bb, on_event=None, stopped=None):
            if job.role == "redteam":
                job.steps = 1
                job.note = "no admitted counter-evidence found in FDA label and trial registry"
                job.redteam_cleared = True
                job.artifacts = []
                return []
            return support_job(job, bb, on_event=on_event, stopped=stopped)

        h.worker.run = fake_run
        h.start()
        h.join(5)
        self.assertFalse(h.running)
        self.assertFalse(h.failed, h.stop_reason)
        q = next(q for q in h.bb.frontier.values() if q.origin == f"falsify:{self.support_ids[0]}")
        self.assertEqual(q.status, "closed")
        self.assertIn("no admitted counter-evidence", q.closed_reason)
        evs = self.events(h)
        clear = [e for e in evs if e["kind"] == "falsification_clear"]
        self.assertEqual(len(clear), 1)
        self.assertEqual(clear[0]["target"], self.support_ids[0])
        led = build_ledger(h.bb)
        g = led["groups"][0]
        self.assertEqual(g["falsification_status"], "passed")
        self.assertEqual(g["posture"], "falsification_passed")
        self.assertEqual(g["oppose_count"], 0)
        self.assertEqual(g["score_breakdown"]["falsification"], 20)
        self.assertEqual(led["summary"]["falsification_closed"], 1)

    def test_zero_tool_or_malformed_redteam_job_does_not_count_as_passed(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        h = self.make_harness(tmp.name)
        support_job = h.worker.run

        def fake_run(job, bb, on_event=None, stopped=None):
            if job.role == "redteam":
                job.steps = 0          # model never called a tool
                job.redteam_cleared = False
                job.note = "redteam made no tool calls; check not counted"
                job.artifacts = []
                return []
            return support_job(job, bb, on_event=on_event, stopped=stopped)

        h.worker.run = fake_run
        h.start()
        h.join(5)
        self.assertFalse(h.running)
        q = next(q for q in h.bb.frontier.values() if q.origin == f"falsify:{self.support_ids[0]}")
        self.assertEqual(q.status, "open", "an invalid check must reopen the question, not pass it")
        evs = self.events(h)
        self.assertEqual([e for e in evs if e["kind"] == "falsification_clear"], [])
        # Two invalid attempts: cycle 2 and the single grace cycle 3.
        self.assertEqual(len([e for e in evs if e["kind"] == "falsification_invalid"]), 2)
        self.assertEqual(len([e for e in evs if e["kind"] == "falsify_grace"]), 1)
        led = build_ledger(h.bb)
        g = led["groups"][0]
        self.assertNotEqual(g["posture"], "falsification_passed")
        self.assertEqual(g["falsification_status"], "running")
        self.assertEqual(g["blockers"][0] if g["blockers"] else "", "falsification checks are still open")
        self.assertEqual(g["score_breakdown"]["falsification"], 0)

    def test_failed_redteam_job_releases_question_for_retry(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        h = self.make_harness(tmp.name, max_cycles=1)
        # Only one cycle, so no redteam job runs yet; emulate a failed redteam job
        # by running one batch with a failing worker on a pre-seeded falsify question.
        q, = h.bb.seed_questions(["Try to refute find-0001"], origin="falsify:find-0001")
        h.cfg.max_cycles = None

        def fail_red(job, bb, on_event=None, stopped=None):
            if job.role == "redteam":
                job.status = "failed"
                job.note = "worker failed"
                return []
            return []

        h.worker.run = fail_red
        h.orch.plan = Mock(return_value=([Job("redteam", q.text, question_id=q.id, target_artifact="find-0001")], "", [], []))
        h._cycle()
        self.assertEqual(q.status, "open", "a failed redteam job must release its question for retry")

    def test_inject_falsification_replaces_unassigned_job_and_normalises_role(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        cfg = Config(provider="mock", run_dir=Path(tmp.name), falsify=True, jobs_per_cycle=2)
        h = Harness("Goal", cfg)
        self.addCleanup(h.bb.close)
        q, = h.bb.seed_questions(["Try to refute find-0001"], origin="falsify:find-0001")
        jobs = [Job("literature", "A"), Job("chem", "B")]
        h._inject_falsification(jobs)
        self.assertEqual(len(jobs), 2)
        self.assertEqual(sum(1 for j in jobs if j.role == "redteam"), 1)
        red = next(j for j in jobs if j.role == "redteam")
        self.assertEqual(red.question_id, q.id)
        self.assertEqual(red.target_artifact, "find-0001")
        # A planner job assigned to the falsify question is corrected, not duplicated.
        assigned = [Job("literature", "wrong role", question_id=q.id)]
        h._inject_falsification(assigned)
        self.assertEqual(len(assigned), 1)
        self.assertEqual(assigned[0].role, "redteam")
        self.assertEqual(assigned[0].target_artifact, "find-0001")
        self.assertEqual(assigned[0].question_id, q.id)

    def test_demo_disables_queue(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        cfg = Config(run_dir=Path(tmp.name), demo=True, max_cycles=1)
        h = Harness("Demo", cfg)
        self.addCleanup(h.bb.close)
        self.assertEqual(h._queue_falsification(1), [])
        jobs = [Job("literature", "A")]
        h._inject_falsification(jobs)
        self.assertEqual([j.role for j in jobs], ["literature"])


if __name__ == "__main__":
    unittest.main()
