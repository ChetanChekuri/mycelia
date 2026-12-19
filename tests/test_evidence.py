"""Evidence ledger, readiness rubric, decision dossier and resume round-trip."""

from __future__ import annotations

import json
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from mycelia import resume as resume_mod
from mycelia.blackboard import Artifact, Blackboard, Provenance
from mycelia.evidence import (
    build_ledger, render_dossier_html, render_dossier_md, write_artifacts,
)

CLAIM = {"subject": "JAK1", "predicate": "p", "object": "Crohn disease"}


def support(tool, source, stance="supports", *, subject="JAK1", obj="Crohn disease",
            title="Claim", summary="A sufficiently detailed, tool-grounded scientific finding.", **extra):
    return Artifact(
        kind="finding", title=title,
        data={"summary": summary, "stance": stance,
              "claim": {"subject": subject, "predicate": "p", "object": obj}, **extra},
        provenance=Provenance(agent="redteam" if stance in ("opposes", "qualifies") else "target",
                              tool=tool, params={"q": "x"}, source=source, result_hash="h" + tool),
    )


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.hrefs.append(dict(attrs))


class LedgerCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.bb = Blackboard("Should JAK1 be pursued in Crohn disease?", self.tmp)
        self.addCleanup(self.bb.close)

    def admit(self, art, verdict="admit", score=0.8, reason="reviewed"):
        self.bb.add(art)
        self.bb.set_verdict(art.id, verdict, reason, score)
        return art.id

    def falsify_clear(self, aid):
        q, = self.bb.seed_questions([f"Try to refute {aid}"], origin=f"falsify:{aid}")
        self.bb.close_question(q.id, "no admitted counter-evidence")
        return q

    def build(self, **kw):
        return build_ledger(self.bb, **kw)


class RubricTests(LedgerCase):
    def test_empty_board_is_insufficient_and_makes_no_groups(self):
        led = self.build()
        self.assertEqual(led["groups"], [])
        self.assertEqual(led["summary"]["groups"], 0)
        self.assertEqual(led["summary"]["admitted_claims"], 0)
        self.assertIn("Decision posture", render_dossier_md(led))
        self.assertIn("No admitted claim yet", render_dossier_html(led))
        self.assertTrue(led["audit_id"])

    def test_four_channels_with_falsification_passed_is_diligence_ready(self):
        arts = [
            support("opentargets_disease_targets", "https://platform.opentargets.org/disease/MONDO_0005011/associations"),
            support("clinicaltrials_search", "https://clinicaltrials.gov/study/NCT03345836"),
            support("openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=abc"),
            support("rcsb_entry", "https://www.rcsb.org/structure/6DBN"),
        ]
        ids = [self.admit(a) for a in arts]
        for aid in ids:
            self.falsify_clear(aid)
        led = self.build()
        g = led["groups"][0]
        self.assertEqual(g["readiness"], "diligence_ready")
        self.assertEqual(g["posture"], "falsification_passed")
        self.assertEqual(g["falsification_status"], "passed")
        self.assertEqual(g["support_count"], 4)
        self.assertEqual(g["blockers"], [])
        self.assertEqual(g["score"], 89)  # 24 + 20 + 15 + 20 + 10
        self.assertEqual(g["score_breakdown"], {
            "evidence_breadth": 24, "triangulation": 20, "translational": 15,
            "falsification": 20, "auditability": 10,
        })
        self.assertIn("Ready for expert diligence", g["decision"])
        self.assertEqual(led["summary"]["diligence_ready_groups"], 1)

    def test_not_run_falsification_blocks_diligence_ready(self):
        ids = [self.admit(a) for a in [
            support("opentargets_disease_targets", "https://platform.opentargets.org/disease/X"),
            support("clinicaltrials_search", "https://clinicaltrials.gov/study/NCT1"),
            support("openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=x"),
            support("rcsb_entry", "https://www.rcsb.org/structure/1ABC"),
        ]]
        led = self.build()
        g = led["groups"][0]
        self.assertEqual(g["posture"], "not_stress_tested")
        self.assertEqual(g["readiness"], "corroborated")
        self.assertIn("adversarial falsification has not run", g["blockers"])
        self.assertFalse(g["score_breakdown"]["falsification"])

    def test_admitted_opposition_contests_group_and_links_conflict(self):
        a = support("openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=x",
                    title="Indication approved")
        tid = self.admit(a)
        self.falsify_clear(tid)
        opp = support("openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=x",
                      stance="opposes", title="Boxed warning", summary="A serious boxed warning limits the safety margin.",
                      challenge_target=tid)
        oid = self.admit(opp, score=0.9, reason="grounded counter-evidence")
        led = self.build()
        g = led["groups"][0]
        self.assertEqual(g["posture"], "contested")
        self.assertEqual(g["falsification_status"], "contested")
        self.assertNotEqual(g["readiness"], "diligence_ready")
        self.assertEqual(g["oppose_ids"], [oid])
        self.assertEqual(g["qualify_ids"], [])
        self.assertEqual(g["score_breakdown"]["falsification"], 0)
        self.assertTrue(any("contradicted" in b for b in g["blockers"]))
        self.assertIn("Contested", g["decision"])
        self.assertEqual(len(led["conflicts"]), 1)
        c = led["conflicts"][0]
        self.assertEqual((c["claim_id"], c["challenge_id"], c["kind"]), (tid, oid, "opposes"))
        self.assertEqual(led["summary"]["conflicts"], 1)
        self.assertEqual(led["summary"]["contested_groups"], 1)

    def test_qualification_only_is_qualified_not_contested(self):
        tid = self.admit(support("clinicaltrials_search", "https://clinicaltrials.gov/study/NCT1"))
        self.admit(support("human_protein_atlas", "https://www.proteinatlas.org/ENSG1-G",
                           stance="qualifies", title="Broad expression",
                           summary="Expression is broad, which qualifies the safety claim.",
                           challenge_target=tid))
        led = self.build()
        g = led["groups"][0]
        self.assertEqual(g["posture"], "qualified")
        self.assertEqual(g["falsification_status"], "qualified")
        self.assertEqual(g["qualify_count"], 1)
        self.assertIn("Qualified", g["decision"])
        self.assertIn("measurable mitigation", " ".join(g["next_checks"]))

    def test_deferred_claims_excluded_and_listed(self):
        self.admit(support("opentargets_disease_targets", "https://platform.opentargets.org/disease/X"))
        d = support("gwas_catalog_associations", "https://www.ebi.ac.uk/gwas/search?q=x",
                    stance="context", title="Genetics gap",
                    summary="No curated GWAS association was found; this is a gap, not proof of absence.")
        did = self.admit(d, verdict="defer", score=0.3, reason="gap, not evidence")
        led = self.build()
        g = led["groups"][0]
        self.assertEqual(g["support_count"], 1)
        self.assertEqual(g["deferred_ids"], [did])
        self.assertEqual(led["summary"]["verdicts"], {"admit": 1, "defer": 1})
        self.assertIn("Resolve 1 deferred", " ".join(g["next_checks"]))

    def test_groups_split_by_subject_and_object_and_legacy_defaults_to_support(self):
        # Legacy artifact: no stance or claim fields; admitted -> support, unscoped.
        legacy = Artifact(kind="finding", title="Legacy finding",
                          data={"summary": "A legacy finding with no structured claim at all."},
                          provenance=Provenance(agent="literature", tool="pubmed_search",
                                                source="https://pubmed.ncbi.nlm.nih.gov/123/",
                                                result_hash="legacy"))
        self.admit(legacy)
        self.admit(support("rcsb_entry", "https://www.rcsb.org/structure/1ABC", subject="JAK1", obj="Crohn disease"))
        self.admit(support("rcsb_entry", "https://www.rcsb.org/structure/1ABD", subject="TYK2", obj="Crohn disease"))
        led = self.build()
        self.assertEqual(len(led["groups"]), 3)
        unscoped = next(g for g in led["groups"] if g["subject"] == "Unscoped")
        self.assertEqual(unscoped["support_count"], 1)
        self.assertEqual(led["summary"]["stances"]["supports"], 3)

    def test_markdown_table_pipes_and_html_escaping(self):
        evil = '<script>alert("x")</script> | [x](javascript:alert(1))'
        self.admit(support("pubmed_search", "javascript:alert(1)", title=evil, summary="S " * 30 + evil,
                           subject=evil, obj=evil))
        led = self.build()
        md = render_dossier_md(led)
        self.assertIn("\\|", md)
        self.assertNotIn("<script", md.lower())
        self.assertIn("&lt;script&gt;", md)
        doc = render_dossier_html(led)
        self.assertNotIn("<script", doc.lower())
        self.assertIn("&lt;script&gt;", doc)
        p = Anchors()
        p.feed(doc)
        for attrs in p.hrefs:
            self.assertFalse(str(attrs.get("href", "")).lower().startswith("javascript:"), attrs)
        self.assertEqual(led["groups"][0]["support_count"], 1)

    def test_sources_domains_and_channels_recorded(self):
        self.admit(support("opentargets_disease_targets", "https://platform.opentargets.org/disease/MONDO_0005011/associations"))
        self.admit(support("reactome_pathways", "https://reactome.org/content/query?q=P23458"))
        led = self.build()
        g = led["groups"][0]
        self.assertEqual(g["support_channels"], ["systems", "target_association"])
        self.assertIn("Open Targets", {s["domain"] for s in led["sources"]})
        self.assertIn("Reactome", {s["domain"] for s in led["sources"]})

    def test_audit_id_is_content_hash_and_changes_with_evidence(self):
        aid = self.admit(support("rcsb_entry", "https://www.rcsb.org/structure/1ABC"))
        one = self.build()["audit_id"]
        two = self.build()["audit_id"]
        self.assertEqual(one, two)
        self.falsify_clear(aid)
        self.assertNotEqual(one, self.build()["audit_id"])

    def test_cross_group_challenge_contests_target_group(self):
        """An explicit challenge on a support claim must count even if its own
        subject/object labels differ, so a conflict cannot coexist with readiness."""
        supports = [
            support("opentargets_disease_targets", "https://platform.opentargets.org/disease/MONDO_0005011/associations"),
            support("clinicaltrials_search", "https://clinicaltrials.gov/study/NCT03345836"),
            support("openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=abc"),
            support("rcsb_entry", "https://www.rcsb.org/structure/6DBN"),
        ]
        ids = [self.admit(a) for a in supports]
        for aid in ids:
            self.falsify_clear(aid)
        self.admit(support("openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=abc",
                           stance="opposes", title="Boxed warning", obj="Crohn's disease",
                           summary="A boxed warning covers serious infections and mortality signals.",
                           challenge_target=ids[0]))
        led = self.build()
        target = next(g for g in led["groups"] if g["subject"] == "JAK1" and g["object"] == "Crohn disease")
        self.assertEqual(target["oppose_count"], 1)
        self.assertEqual(target["posture"], "contested")
        self.assertNotEqual(target["readiness"], "diligence_ready")
        self.assertEqual(target["score_breakdown"]["falsification"], 0)
        self.assertEqual(led["summary"]["conflicts"], 1)
        self.assertEqual(led["summary"]["diligence_ready_groups"], 0)
        self.assertIn("Contested", target["decision"])

    def test_planner_retired_falsification_question_does_not_count_as_passed(self):
        supports = [
            support("opentargets_disease_targets", "https://platform.opentargets.org/disease/X"),
            support("clinicaltrials_search", "https://clinicaltrials.gov/study/NCT1"),
            support("openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=x"),
            support("rcsb_entry", "https://www.rcsb.org/structure/1ABC"),
        ]
        for a in supports:
            aid = self.admit(a)
            q, = self.bb.seed_questions([f"Try to refute {aid}"], origin=f"falsify:{aid}")
            self.bb.close_question(q.id, "retired by planner")
        g = self.build()["groups"][0]
        self.assertEqual(g["falsification_status"], "not_run")
        self.assertNotEqual(g["readiness"], "diligence_ready")
        self.assertIn("adversarial falsification has not run", g["blockers"])
        self.assertEqual(g["score_breakdown"]["falsification"], 0)

    def test_deferred_claim_content_is_rendered_in_markdown_and_html(self):
        self.admit(support("opentargets_disease_targets", "https://platform.opentargets.org/disease/X"))
        d = support("gwas_catalog_associations", "https://www.ebi.ac.uk/gwas/search?q=x",
                    stance="context", title="Genetics gap",
                    summary="No curated GWAS association was found; this is a gap, not proof of absence.")
        self.admit(d, verdict="defer", score=0.3, reason="gap, not evidence")
        led = self.build()
        g = led["groups"][0]
        md = render_dossier_md(led)
        html = render_dossier_html(led)
        for doc in (md, html):
            self.assertIn("Genetics gap", doc)
            self.assertIn("No curated GWAS association was found", doc)
            self.assertIn("Deferred evidence", doc)
            self.assertIn("gap, not evidence", doc)
        self.assertEqual(g["deferred"][0]["id"], d.id)

    def test_snapshot_and_simulation_banners(self):
        self.admit(support("rcsb_entry", "https://www.rcsb.org/structure/1ABC"))
        snap = self.build(provider="public-snapshot", budget={"snapshot": True})
        self.assertTrue(snap["snapshot"])
        self.assertFalse(snap["simulation"])
        self.assertIn("Curated public-record snapshot", render_dossier_md(snap))
        mock = self.build(provider="mock", budget={"spent_usd": 0, "calls": 1})
        self.assertTrue(mock["simulation"])
        self.assertIn("Simulation", render_dossier_md(mock))


class ReportArtifactTests(LedgerCase):
    def test_write_report_creates_all_three_dossier_artifacts(self):
        self.admit(support("rcsb_entry", "https://www.rcsb.org/structure/1ABC"))
        path = self.bb.write_report(provider="public-snapshot",
                                    budget={"spent_usd": 0, "calls": 0, "snapshot": True},
                                    reason="curated snapshot")
        self.assertTrue(path.exists())
        for name in ("report.md", "report.html", "evidence.json", "dossier.md", "dossier.html"):
            self.assertTrue((self.tmp / name).is_file(), name)
        report_md = (self.tmp / "report.md").read_text(encoding="utf-8")
        self.assertIn("dossier.html", report_md)
        report_html = (self.tmp / "report.html").read_text(encoding="utf-8")
        self.assertIn("Curated public-record snapshot", report_html)
        self.assertIn('href="dossier.html"', report_html)
        led = json.loads((self.tmp / "evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(led["summary"]["admitted_claims"], 1)
        self.assertIn("JAK1", (self.tmp / "dossier.html").read_text(encoding="utf-8"))

    def test_write_artifacts_atomic_and_valid(self):
        self.admit(support("rcsb_entry", "https://www.rcsb.org/structure/1ABC"))
        led = write_artifacts(self.bb, provider="mock", budget={"spent_usd": 0, "calls": 0}, reason="snapshot")
        self.assertEqual(led["summary"]["groups"], 1)
        self.assertEqual(list(self.tmp.glob("*.tmp")), [])


class ResumeRoundTripTests(unittest.TestCase):
    def test_structured_fields_and_falsification_origin_survive_resume(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        run = Path(tmp.name) / "run"
        bb = Blackboard("Resume goal", run)
        art = support("openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=x",
                      title="Persisted claim")
        bb.add(art)
        bb.set_verdict(art.id, "admit", "grounded", 0.88)
        q, = bb.seed_questions(["Try to refute"], origin=f"falsify:{art.id}")
        bb.close_question(q.id, "no admitted counter-evidence")
        bb.write_report(provider="public-snapshot", budget={"spent_usd": 0, "calls": 0, "snapshot": True},
                        reason="snapshot")
        original_ledger = json.loads((run / "evidence.json").read_text(encoding="utf-8"))
        bb.close()

        state = resume_mod.load(run)
        self.assertEqual(state.questions[q.id].origin, f"falsify:{art.id}")
        self.assertEqual(state.questions[q.id].status, "closed")
        replayed = Blackboard("", run, resume=True)
        self.addCleanup(replayed.close)
        resume_mod.restore_board(replayed, state)
        restored = replayed.get_artifact(art.id)
        self.assertEqual(restored.data["stance"], "supports")
        self.assertEqual(restored.data["claim"], CLAIM)
        ledger = build_ledger(replayed, provider="public-snapshot",
                              budget={"snapshot": True, "calls": 0, "spent_usd": 0})
        self.assertEqual(ledger["groups"][0]["falsification_status"], "passed")
        self.assertEqual(ledger["audit_id"], original_ledger["audit_id"])

    def test_open_question_order_is_stable_across_resume_and_priority_changes(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        run = Path(tmp.name) / "run"
        bb = Blackboard("Order goal", run)
        qs = bb.seed_questions(["First question?", "Second question?", "Third question?"])
        # Mutate volatile priority without writing it to the log (resume resets it).
        qs[0].priority = 0.4
        qs[2].priority = 9.0
        bb.write_report(provider="mock", budget={"spent_usd": 0, "calls": 1}, reason="snapshot")
        stored = json.loads((run / "evidence.json").read_text(encoding="utf-8"))
        bb.close()
        state = resume_mod.load(run)
        replayed = Blackboard("", run, resume=True)
        self.addCleanup(replayed.close)
        resume_mod.restore_board(replayed, state)
        ledger = build_ledger(replayed, provider="mock", budget={"spent_usd": 0, "calls": 1})
        self.assertEqual(ledger["open_questions"], stored["open_questions"])
        self.assertEqual([q["id"] for q in ledger["open_questions"]], [q.id for q in qs])

    def test_challenge_target_survives_resume(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        run = Path(tmp.name) / "run"
        bb = Blackboard("Resume goal", run)
        t = support("openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=x")
        bb.add(t)
        bb.set_verdict(t.id, "admit", "ok", 0.8)
        c = support("openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=x",
                    stance="opposes", challenge_target=t.id, title="Challenge")
        bb.add(c)
        bb.set_verdict(c.id, "admit", "counter-evidence", 0.9)
        bb.close()
        state = resume_mod.load(run)
        replayed = Blackboard("", run, resume=True)
        self.addCleanup(replayed.close)
        resume_mod.restore_board(replayed, state)
        ledger = build_ledger(replayed)
        self.assertEqual(ledger["groups"][0]["posture"], "contested")
        self.assertEqual(ledger["groups"][0]["oppose_ids"], [c.id])


if __name__ == "__main__":
    unittest.main()
