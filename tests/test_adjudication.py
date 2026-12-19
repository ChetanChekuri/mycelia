"""Expert adjudication of admitted counter-evidence, persistence and CLI."""

from __future__ import annotations

import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

from mycelia import resume as resume_mod
from mycelia.blackboard import Artifact, Blackboard, Provenance
from mycelia.cli import main
from mycelia.evidence import adjudicate_run, audit_run, build_ledger, render_dossier_html, render_dossier_md
from mycelia.showcase import build_showcase


def support(tool, source, *, title="Claim", summary="A sufficiently detailed, tool-grounded scientific finding.",
            stance="supports", **extra):
    return Artifact(
        kind="finding", title=title,
        data={"summary": summary, "stance": stance,
              "claim": {"subject": "JAK1", "predicate": "p", "object": "Crohn disease"}, **extra},
        provenance=Provenance(agent="redteam" if stance in ("opposes", "qualifies") else "target",
                              tool=tool, params={}, source=source, result_hash=f"h-{title}-{stance}"),
    )


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.hrefs.append(dict(attrs))


class AdjudicationCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.bb = Blackboard("Should JAK1 be pursued in Crohn disease?", self.tmp)
        self.addCleanup(self.bb.close)
        self.support_ids = []
        for tool, url in [
            ("opentargets_disease_targets", "https://platform.opentargets.org/disease/MONDO_0005011/associations"),
            ("clinicaltrials_search", "https://clinicaltrials.gov/study/NCT03345836"),
            ("openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=abc"),
            ("rcsb_entry", "https://www.rcsb.org/structure/6DBN"),
        ]:
            art = support(tool, url, title=f"Support {tool}")
            self.bb.add(art)
            self.bb.set_verdict(art.id, "admit", "grounded", 0.85)
            q, = self.bb.seed_questions([f"Try to refute {art.id}"], origin=f"falsify:{art.id}")
            self.bb.close_question(q.id, "no admitted counter-evidence")
            self.support_ids.append(art.id)
        self.challenge = support(
            "openfda_label", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=abc",
            title="Boxed warning", summary="The label carries a boxed warning that limits the safety margin.",
            stance="opposes", challenge_target=self.support_ids[2],
        )
        self.bb.add(self.challenge)
        self.bb.set_verdict(self.challenge.id, "admit", "grounded counter-evidence", 0.9)

    def advice(self, *a, **kw):
        try:
            self.bb.adjudicate(*a, **kw)
        except ValueError as exc:
            self.assertRaises(ValueError)
            return str(exc)
        raise AssertionError("expected ValueError")


class RulingTests(AdjudicationCase):
    def before(self):
        led = build_ledger(self.bb)
        g = led["groups"][0]
        self.assertEqual(g["posture"], "contested")
        self.assertEqual(g["oppose_count"], 1)
        self.assertEqual(len(led["conflicts"]), 1)
        self.assertNotEqual(g["readiness"], "diligence_ready")
        return led

    def test_uphold_keeps_contest_and_records_review(self):
        self.before()
        adj = self.bb.adjudicate(self.challenge.id, "uphold",
                                 "Boxed warning applies to any systemic JAK1 programme.", "Dr. A. Reviewer")
        self.assertEqual(adj["ruling"], "uphold")
        self.assertEqual(adj["reviewer"], "Dr. A. Reviewer")
        self.assertTrue(adj["id"].startswith("adj-"))
        ev = [json.loads(l) for l in (self.tmp / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(ev[-1]["kind"], "adjudication")
        self.assertEqual(ev[-1]["challenge"], self.challenge.id)
        led = build_ledger(self.bb)
        g = led["groups"][0]
        self.assertEqual(g["posture"], "contested")
        self.assertEqual(g["oppose_count"], 1)
        self.assertEqual(g["blockers"], ["counter-evidence upheld by expert adjudication"])
        self.assertIn("upheld by expert adjudication", g["decision"])
        self.assertNotIn("Convene an expert review", " ".join(g["next_checks"]))
        self.assertIn("upheld by expert adjudication", " ".join(g["next_checks"]))
        self.assertEqual(len(led["conflicts"]), 1)
        self.assertEqual(led["conflicts"][0]["adjudication"]["ruling"], "uphold")
        self.assertEqual(led["summary"]["adjudications"], 1)
        self.assertEqual(led["summary"]["rulings"], {"uphold": 1, "reject": 0, "narrow": 0})
        self.assertEqual(led["summary"]["unadjudicated_challenges"], 0)
        self.assertEqual(led["adjudications"][0]["challenge"], self.challenge.id)
        self.assertEqual(len(g["adjudications"]), 1)
        self.assertEqual(g["adjudications"][0]["reviewer"], "Dr. A. Reviewer")
        # Artifact is still admitted; the ruling is additive, never destructive.
        self.assertEqual(self.bb.get_artifact(self.challenge.id).verdict, "admit")
        md = render_dossier_md(led)
        self.assertIn("Expert adjudications", md)
        self.assertIn("UPHOLD", md)
        self.assertIn("Dr. A. Reviewer", md)
        html = render_dossier_html(led)
        self.assertIn("Expert adjudications", html)
        self.assertIn("UPHOLD", html)
        self.assertNotIn("<script", html.lower())

    def test_reject_excludes_challenge_and_unblocks_diligence_ready(self):
        self.before()
        self.bb.adjudicate(self.challenge.id, "reject",
                           "The warning concerns a different posology; it does not contradict this claim.", "Reviewer B")
        led = build_ledger(self.bb)
        g = led["groups"][0]
        self.assertEqual(g["posture"], "falsification_passed")
        self.assertEqual(g["falsification_status"], "passed")
        self.assertEqual(g["oppose_count"], 0)
        self.assertEqual(g["qualify_count"], 0)
        self.assertEqual(g["excluded_ids"], [self.challenge.id])
        self.assertEqual(g["score_breakdown"]["falsification"], 20)
        self.assertEqual(g["readiness"], "diligence_ready")
        self.assertEqual(g["blockers"], [])
        self.assertEqual(len(led["conflicts"]), 0)
        self.assertIn("rejected by expert adjudication", g["decision"])
        self.assertEqual(led["summary"]["diligence_ready_groups"], 1)
        self.assertEqual(led["summary"]["contested_groups"], 0)
        self.assertEqual(led["summary"]["conflicts"], 0)
        self.assertEqual(led["summary"]["unadjudicated_challenges"], 0)
        # Still visible in the claim list and adjudications, with full provenance.
        claim = next(c for c in led["claims"] if c["id"] == self.challenge.id)
        self.assertEqual(claim["verdict"], "admit")
        self.assertEqual(claim["adjudication"]["ruling"], "reject")
        self.assertEqual(g["adjudications"][0]["effective_stance"], None)
        md = render_dossier_md(led)
        self.assertIn("REJECT", md)
        self.assertIn("excluded from score", md)
        html = render_dossier_html(led)
        self.assertIn("REJECT", html)
        self.assertIn("excluded from score", html)

    def test_narrow_turns_opposition_into_qualification(self):
        self.before()
        self.bb.adjudicate(self.challenge.id, "narrow",
                           "Narrow the claim to a differentiated safety-margin strategy, not clean safety.", "Reviewer C")
        led = build_ledger(self.bb)
        g = led["groups"][0]
        self.assertEqual(g["posture"], "qualified")
        self.assertEqual(g["falsification_status"], "qualified")
        self.assertEqual(g["oppose_count"], 0)
        self.assertEqual(g["qualify_ids"], [self.challenge.id])
        self.assertEqual(g["qualify_count"], 1)
        self.assertEqual(g["score_breakdown"]["falsification"], 5)
        self.assertEqual(g["readiness"], "corroborated")
        self.assertEqual(g["blockers"], ["materially qualified (narrowed by expert adjudication)"])
        self.assertIn("Narrowed by expert adjudication", g["decision"])
        self.assertEqual(len(led["conflicts"]), 1)
        self.assertEqual(led["conflicts"][0]["kind"], "qualifies")
        self.assertEqual(led["conflicts"][0]["adjudication"]["ruling"], "narrow")
        self.assertEqual(led["summary"]["rulings"], {"uphold": 0, "reject": 0, "narrow": 1})
        self.assertEqual(led["summary"]["conflicts"], 1)

    def test_latest_ruling_wins_and_history_is_kept(self):
        self.before()
        first = self.bb.adjudicate(self.challenge.id, "uphold", "Initial review upholds the objection.", "Rev 1")
        second = self.bb.adjudicate(self.challenge.id, "reject", "Second review rejects it after source review.", "Rev 2")
        self.assertGreater(second["id"], first["id"])
        self.assertEqual(len(self.bb.adjudications), 2)
        led = build_ledger(self.bb)
        g = led["groups"][0]
        self.assertEqual(g["posture"], "falsification_passed")
        self.assertEqual(led["summary"]["adjudications"], 1)
        self.assertEqual(led["summary"]["rulings"], {"uphold": 0, "reject": 1, "narrow": 0})
        self.assertEqual(led["adjudications"][0]["id"], second["id"])
        self.assertEqual(led["adjudications"][0]["reviewer"], "Rev 2")
        self.assertEqual(len(g["adjudications"]), 1)

    def test_validation_errors_do_not_mutate_state(self):
        self.before()
        for args in [
            ("find-9999", "uphold", "A sufficiently long rationale for this ruling."),
            (self.support_ids[0], "uphold", "A sufficiently long rationale for this ruling."),
            (self.challenge.id, "maybe", "A sufficiently long rationale for this ruling."),
            (self.challenge.id, "uphold", "too short"),
            (self.challenge.id, "uphold", ""),
        ]:
            before = len(self.bb.adjudications)
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.bb.adjudicate(*args)
            self.assertEqual(len(self.bb.adjudications), before)
        deferred = support("gwas_catalog_associations", "https://www.ebi.ac.uk/gwas/search?q=x", stance="opposes")
        self.bb.add(deferred)
        self.bb.set_verdict(deferred.id, "defer", "not admitted", 0.2)
        with self.assertRaises(ValueError):
            self.bb.adjudicate(deferred.id, "uphold", "A sufficiently long rationale for this ruling.")

    def test_adjudication_fields_are_escaped_in_html_and_markdown(self):
        evil = "<script>alert(1)</script> | **bold**"
        self.bb.adjudicate(self.challenge.id, "uphold", f"Rationale with {evil} and enough length.", evil)
        led = build_ledger(self.bb)
        md = render_dossier_md(led)
        self.assertIn("\\|", md)
        doc = render_dossier_html(led)
        self.assertNotIn("<script", doc.lower())
        self.assertIn("&lt;script&gt;", doc)
        p = Anchors()
        p.feed(doc)
        for attrs in p.hrefs:
            self.assertFalse(str(attrs.get("href", "")).lower().startswith("javascript:"), attrs)


class PersistenceTests(AdjudicationCase):
    def test_resume_round_trip_retains_rulings_and_audit_id(self):
        self.bb.adjudicate(self.challenge.id, "narrow",
                           "Narrow the claim to a differentiated safety strategy.", "Rev X")
        self.bb.write_report(provider="mock", budget={"spent_usd": 0, "calls": 1}, reason="snapshot")
        before = json.loads((self.tmp / "evidence.json").read_text(encoding="utf-8"))
        self.bb.close()
        state = resume_mod.load(self.tmp)
        self.assertEqual(len(state.adjudications), 1)
        self.assertEqual(state.adjudications[0]["ruling"], "narrow")
        replayed = Blackboard("", self.tmp, resume=True)
        self.addCleanup(replayed.close)
        resume_mod.restore_board(replayed, state)
        self.assertEqual(len(replayed.adjudications), 1)
        led = build_ledger(replayed)
        self.assertEqual(led["audit_id"], before["audit_id"])
        self.assertEqual(led["groups"][0]["posture"], "qualified")
        # A new ruling after resume gets a fresh id above the previous ones.
        adj = replayed.adjudicate(self.challenge.id, "uphold", "Second review upholds the narrowing.", "Rev Y")
        self.assertGreater(adj["id"], state.adjudications[0]["id"])

    def test_showcase_adjudicate_run_rewrites_and_audits(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        result = build_showcase(Path(tmp.name) / "runs")
        run = Path(result["run_dir"])
        opp_id = result["ledger"]["groups"][0]["oppose_ids"][0]
        out = adjudicate_run(run, opp_id, "narrow",
                             "Narrow to a differentiated safety-margin strategy with a measurable assay.",
                             "External reviewer")
        self.assertEqual(out["adjudication"]["ruling"], "narrow")
        g = out["group"]
        self.assertEqual(g["posture"], "qualified")
        self.assertEqual(g["readiness"], "corroborated")
        self.assertEqual(g["score"], 80)  # 30+20+15+5+10
        self.assertEqual(len(out["ledger"]["conflicts"]), 1)
        self.assertEqual(out["ledger"]["conflicts"][0]["kind"], "qualifies")
        self.assertIn("Narrowed by expert adjudication", g["decision"])
        # Files rewritten and the audit still passes.
        self.assertIn("Expert adjudications", (run / "dossier.md").read_text(encoding="utf-8"))
        self.assertIn("External reviewer", (run / "dossier.html").read_text(encoding="utf-8"))
        self.assertIn("Expert adjudications", (run / "report.md").read_text(encoding="utf-8"))
        audit = audit_run(run)
        self.assertTrue(audit["ok"], audit["problems"])
        # Snapshot labelling is preserved after adjudication.
        self.assertIn("Curated public-record snapshot", (run / "dossier.html").read_text(encoding="utf-8"))
        self.assertIn("Curated public-record snapshot", (run / "report.md").read_text(encoding="utf-8"))
        # Re-running with another ruling keeps the append-only history and updates the latest.
        again = adjudicate_run(run, opp_id, "uphold", "On reflection the objection is upheld in full.", "Second panel")
        self.assertGreater(again["adjudication"]["id"], out["adjudication"]["id"])
        self.assertEqual(again["group"]["posture"], "contested")
        self.assertEqual(again["ledger"]["summary"]["adjudications"], 1)
        self.assertEqual(again["ledger"]["summary"]["rulings"], {"uphold": 1, "reject": 0, "narrow": 0})
        self.assertTrue(audit_run(run)["ok"])
        events = [json.loads(l) for l in (run / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([e["kind"] for e in events if e["kind"] == "adjudication"],
                         ["adjudication", "adjudication"])

    def test_cli_adjudicate_and_audit(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        result = build_showcase(Path(tmp.name) / "runs")
        run = Path(result["run_dir"])
        opp_id = result["ledger"]["groups"][0]["oppose_ids"][0]
        out = io.StringIO()
        with redirect_stdout(out):
            rc = main(["--adjudicate", str(run), "--challenge", opp_id, "--ruling", "uphold",
                       "--note", "Safety objection upheld after expert review.", "--reviewer", "Dr. R",
                       "--no-color"])
        self.assertEqual(rc, 0, out.getvalue())
        text = out.getvalue()
        self.assertIn("adjudication", text)
        self.assertIn("UPHOLD".lower() in text.lower() and "upheld" or "uphold", text)
        self.assertIn("contested", text)
        self.assertIn("Dr. R", text)
        led = json.loads((run / "evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(led["summary"]["rulings"], {"uphold": 1, "reject": 0, "narrow": 0})
        self.assertEqual(led["groups"][0]["posture"], "contested")
        out = io.StringIO()
        with redirect_stdout(out):
            rc = main(["--audit", str(run), "--no-color"])
        self.assertEqual(rc, 0, out.getvalue())
        self.assertIn("expert rulings", out.getvalue())

    def test_cli_adjudicate_validation_and_errors(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        result = build_showcase(Path(tmp.name) / "runs")
        run = Path(result["run_dir"])
        opp_id = result["ledger"]["groups"][0]["oppose_ids"][0]
        for argv in [
            ["--adjudicate", str(run)],
            ["--adjudicate", str(run), "--challenge", opp_id, "--ruling", "maybe", "--note", "A long enough note."],
            ["--challenge", opp_id],
            ["--adjudicate", str(run), "--challenge", opp_id, "--ruling", "uphold", "--note", "A long enough note.", "goal"],
            ["--adjudicate", str(run), "--challenge", opp_id, "--ruling", "uphold", "--note", "A long enough note.", "--demo"],
        ]:
            with self.subTest(argv=argv), redirect_stdout(io.StringIO()), patch("sys.stderr", io.StringIO()):
                with self.assertRaises(SystemExit):
                    main(argv)
        # Semantic error: nonexistent challenge -> exit 2, files untouched.
        before = (run / "evidence.json").read_text(encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with patch("sys.stderr", err), redirect_stdout(out):
            rc = main(["--adjudicate", str(run), "--challenge", "find-9999", "--ruling", "uphold",
                       "--note", "A sufficiently long rationale.", "--no-color"])
        self.assertEqual(rc, 2)
        self.assertIn("cannot adjudicate", err.getvalue())
        self.assertEqual((run / "evidence.json").read_text(encoding="utf-8"), before)


if __name__ == "__main__":
    unittest.main()
