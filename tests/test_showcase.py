"""Bundled public-record showcase: JAK1 in Crohn disease."""

from __future__ import annotations

import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

from mycelia import resume as resume_mod
from mycelia.blackboard import Blackboard
from mycelia.cli import main
from mycelia.evidence import build_ledger
from mycelia.showcase import build_showcase, load_case, validate_case


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.hrefs.append(dict(attrs))


class CaseTests(unittest.TestCase):
    def test_forward_challenge_reference_and_optional_initial_questions(self):
        case = {
            "case_id": "mini-forward", "snapshot_date": "2026-12-19", "goal": "Test forward refs",
            "claims": [
                {"id": "challenge", "tool": "openfda_label", "title": "Boxed warning",
                 "summary": "A sufficiently long challenge finding about a safety warning.",
                 "source": "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=x",
                 "params": {"drug": "x"}, "stance": "opposes", "confidence": 0.9,
                 "claim": {"subject": "JAK1", "predicate": "safety", "object": "Crohn disease"},
                 "challenge": "support-a"},
                {"id": "support-a", "tool": "rcsb_entry", "title": "Structure",
                 "summary": "A sufficiently long supporting finding about a protein structure.",
                 "source": "https://www.rcsb.org/structure/6DBN", "params": {"pdb_id": "6DBN"},
                 "stance": "supports", "confidence": 0.8,
                 "claim": {"subject": "JAK1", "predicate": "structure", "object": "Crohn disease"}},
                {"id": "support-b", "tool": "clinicaltrials_search", "title": "Trial",
                 "summary": "A sufficiently long supporting finding about a completed trial.",
                 "source": "https://clinicaltrials.gov/study/NCT03345836", "params": {"condition": "Crohn"},
                 "stance": "supports", "confidence": 0.8,
                 "claim": {"subject": "JAK1", "predicate": "clinical", "object": "Crohn disease"}},
            ],
            "open_questions": ["What next?"],
        }
        # No initial_questions key: validation and build must both accept it.
        self.assertEqual(validate_case(case), [])
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "case.json"
            p.write_text(json.dumps(case), encoding="utf-8")
            result = build_showcase(Path(td) / "runs", case_path=p)
            led = result["ledger"]
            self.assertEqual(led["summary"]["admitted_claims"], 3)
            self.assertEqual(led["summary"]["conflicts"], 1)
            self.assertEqual(led["summary"]["contested_groups"], 1)
            ch = next(c for c in led["claims"] if c["title"] == "Boxed warning")
            sup = next(c for c in led["claims"] if c["title"] == "Structure")
            self.assertEqual(ch["challenge_target"], sup["id"])
            self.assertTrue(ch["challenge_target"].startswith("find-"))
            self.assertEqual(led["groups"][0]["posture"], "contested")

    def test_default_case_is_valid_and_rich(self):
        case = load_case()
        self.assertEqual(validate_case(case), [])
        self.assertEqual(case["snapshot_date"], "2026-12-19")
        claims = case["claims"]
        self.assertGreaterEqual(len(claims), 12)
        stances = [c["stance"] for c in claims]
        self.assertGreaterEqual(stances.count("supports"), 8)
        self.assertGreaterEqual(stances.count("opposes"), 1)
        self.assertGreaterEqual(stances.count("qualifies"), 2)
        self.assertTrue(any(c.get("verdict") == "defer" for c in claims))
        for c in claims:
            self.assertTrue(c["source"].startswith("https://"), c["id"])
            self.assertTrue(c["summary"], c["id"])

    def test_validation_catches_bad_cases(self):
        case = load_case()
        bad = copy.deepcopy(case)
        bad["claims"][0]["source"] = "javascript:alert(1)"
        bad["claims"][1]["stance"] = "maybe"
        bad["claims"][2]["challenge"] = "missing-id"
        bad["claims"][3]["confidence"] = 2
        problems = validate_case(bad)
        self.assertTrue(any("http(s)" in p for p in problems), problems)
        self.assertTrue(any("stance" in p for p in problems), problems)
        self.assertTrue(any("challenge target" in p for p in problems), problems)
        self.assertTrue(any("confidence" in p for p in problems), problems)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.json"
            p.write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(ValueError):
                build_showcase(Path(td) / "runs", case_path=p)


class BuildTests(unittest.TestCase):
    def build(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        with patch("urllib.request.urlopen", side_effect=AssertionError("showcase must be offline")):
            result = build_showcase(Path(tmp.name) / "runs")
        return result

    def test_outputs_and_ledger(self):
        result = self.build()
        for key in ("report_md", "report_html", "dossier_md", "dossier_html", "evidence_json"):
            self.assertTrue(Path(result[key]).is_file(), key)
        led = result["ledger"]
        s = led["summary"]
        self.assertEqual(s["admitted_claims"], 13)
        self.assertEqual(s["stances"], {"supports": 10, "opposes": 1, "qualifies": 2, "context": 0})
        self.assertEqual(s["groups"], 1)
        self.assertEqual(s["conflicts"], 1)
        self.assertEqual(s["contested_groups"], 1)
        self.assertEqual(s["diligence_ready_groups"], 0)
        self.assertEqual(s["falsification_questions"], 10)
        self.assertEqual(s["falsification_closed"], 10)
        self.assertEqual(s["verdicts"], {"admit": 13, "defer": 1})
        self.assertGreaterEqual(s["sources"], 10)
        g = led["groups"][0]
        self.assertEqual((g["subject"], g["object"]), ("JAK1", "Crohn disease"))
        self.assertEqual(g["readiness"], "corroborated")
        self.assertEqual(g["posture"], "contested")
        self.assertEqual(g["falsification_status"], "contested")
        self.assertEqual(g["score"], 75)
        self.assertEqual(g["score_breakdown"], {
            "evidence_breadth": 30, "triangulation": 20, "translational": 15,
            "falsification": 0, "auditability": 10,
        })
        self.assertEqual(g["support_count"], 10)
        self.assertEqual(g["oppose_count"], 1)
        self.assertEqual(g["qualify_count"], 2)
        self.assertEqual(len(g["deferred_ids"]), 1)
        self.assertIn("Contested", g["decision"])
        self.assertGreaterEqual(len(g["support_channels"]), 6)
        self.assertTrue(any("adjudicate" in x for x in g["next_checks"]))
        self.assertFalse(any("Human Protein Atlas" in x for x in g["next_checks"]),
                         "HPA evidence was already observed as a qualification")
        self.assertTrue(led["snapshot"])
        self.assertFalse(led["simulation"])
        self.assertEqual(len(led["open_questions"]), 4)
        self.assertEqual(led["conflicts"][0]["kind"], "opposes")
        self.assertTrue(led["audit_id"])

    def test_events_are_a_consistent_run_log(self):
        result = self.build()
        run = Path(result["run_dir"])
        events = [json.loads(l) for l in (run / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(events[0]["kind"], "run_start")
        self.assertEqual(events[-1]["kind"], "run_stop")
        conf = next(e for e in events if e["kind"] == "configuration")
        self.assertEqual(conf["provider"], "public-snapshot")
        self.assertTrue(conf["showcase"])
        arts = [e for e in events if e["kind"] == "artifact"]
        self.assertEqual(len(arts), 14)
        self.assertTrue(all(a["provenance"]["grounded"] for a in arts))
        self.assertEqual(len([e for e in events if e["kind"] == "falsification_clear"]), 10)
        self.assertEqual(len([e for e in events if e["kind"] == "falsification_challenge"]), 1)
        closed = {e["id"]: e["reason"] for e in events if e["kind"] == "question_close"}
        opened = [e["id"] for e in events if e["kind"] == "question_open"]
        open_ids = [q for q in opened if q not in closed]
        self.assertEqual(len(open_ids), 4)
        self.assertEqual(len([e for e in events if e["kind"] == "cycle_end"]), 2)
        self.assertEqual(len([e for e in events if e["kind"] == "job_end"]), 14)

    def test_report_and_dossier_html_are_safe_and_explicit(self):
        result = self.build()
        dossier = Path(result["dossier_html"]).read_text(encoding="utf-8")
        self.assertNotIn("<script", dossier.lower())
        self.assertNotIn("<link", dossier.lower())
        self.assertIn("Curated public-record snapshot", dossier)
        self.assertIn("Contested", dossier)
        self.assertIn("BOXED WARNING", dossier)
        self.assertIn("Method, rubric and limits", dossier)
        self.assertIn("https://dailymed.nlm.nih.gov", dossier)
        p = Anchors()
        p.feed(dossier)
        self.assertTrue(p.hrefs)
        for attrs in p.hrefs:
            href = attrs.get("href", "")
            self.assertFalse(href.lower().startswith("javascript:"), href)
        report = Path(result["report_html"]).read_text(encoding="utf-8")
        self.assertIn("Curated public-record snapshot", report)
        self.assertIn('href="dossier.html"', report)
        md = Path(result["report_md"]).read_text(encoding="utf-8")
        self.assertIn("dossier.html", md)
        self.assertNotIn("Simulation", md)  # snapshot is not mock simulation
        self.assertIn("Curated public-record snapshot", md)
        dossier_md = Path(result["dossier_md"]).read_text(encoding="utf-8")
        self.assertIn("Contested", dossier_md)
        self.assertIn("Unresolved conflicts", dossier_md)
        self.assertIn("What would change our mind", dossier_md)

    def test_showcase_resumes_and_rebuilds_same_audit_id(self):
        result = self.build()
        run = Path(result["run_dir"])
        state = resume_mod.load(run)
        self.assertEqual(state.provider, "public-snapshot")
        self.assertEqual(state.cycle, 2)
        replayed = Blackboard("", run, resume=True)
        self.addCleanup(replayed.close)
        resume_mod.restore_board(replayed, state)
        led = build_ledger(replayed, provider="public-snapshot",
                           budget={"snapshot": True, "calls": 0, "spent_usd": 0})
        self.assertEqual(led["summary"], result["ledger"]["summary"])
        self.assertEqual(led["groups"][0]["score"], 75)
        self.assertEqual(led["audit_id"], result["ledger"]["audit_id"])

    def test_cli_showcase(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = io.StringIO()
        with patch("urllib.request.urlopen", side_effect=AssertionError("offline")), redirect_stdout(out):
            rc = main(["--showcase", "--run-dir", str(Path(tmp.name) / "runs"), "--no-color"])
        self.assertEqual(rc, 0)
        text = out.getvalue()
        self.assertIn("Mycelia showcase", text)
        self.assertIn("corroborated · contested · 75/100", text)
        self.assertIn("no model calls", text)
        self.assertTrue(any((Path(tmp.name) / "runs").glob("*/dossier.html")))

    def test_cli_showcase_rejects_mixed_flags(self):
        with redirect_stdout(io.StringIO()), patch("sys.stderr", io.StringIO()):
            with self.assertRaises(SystemExit):
                main(["--showcase", "--demo"])
            with self.assertRaises(SystemExit):
                main(["--showcase", "some goal"])


class AuditTests(unittest.TestCase):
    def test_audit_verifies_clean_run_and_detects_tampering(self):
        from mycelia.evidence import audit_run

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        result = build_showcase(Path(tmp.name) / "runs")
        run = Path(result["run_dir"])
        good = audit_run(run)
        self.assertTrue(good["ok"], good["problems"])
        self.assertEqual(good["stored_audit_id"], good["recomputed_audit_id"])
        self.assertEqual(good["recomputed_audit_id"], result["ledger"]["audit_id"])
        self.assertTrue(all(good["files"].values()))

        # Tamper with an admitted claim's title in the log: evidence.json is now stale.
        log = run / "events.jsonl"
        lines = log.read_text(encoding="utf-8").splitlines()
        changed = False
        for i, line in enumerate(lines):
            ev = json.loads(line)
            if ev.get("kind") == "artifact" and ev.get("artifact_kind") == "finding":
                ev["title"] = "TAMPERED TITLE"
                lines[i] = json.dumps(ev)
                changed = True
                break
        self.assertTrue(changed)
        log.write_text("\n".join(lines) + "\n", encoding="utf-8")
        bad = audit_run(run)
        self.assertFalse(bad["ok"])
        self.assertFalse(bad["hash_match"])
        self.assertTrue(any("audit_id mismatch" in p for p in bad["problems"]))

        # Missing evidence.json is reported, not silently repaired.
        (run / "evidence.json").unlink()
        missing = audit_run(run)
        self.assertFalse(missing["ok"])
        self.assertTrue(any("evidence.json is missing" in p for p in missing["problems"]))

    def test_audit_detects_dossier_edit_and_evidence_field_tamper(self):
        from mycelia.evidence import audit_run

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        result = build_showcase(Path(tmp.name) / "runs")
        run = Path(result["run_dir"])
        self.assertTrue(audit_run(run)["ok"])

        # Appending prose to dossier.md must fail the deliverables manifest.
        dossier = run / "dossier.md"
        original_md = dossier.read_text(encoding="utf-8")
        dossier.write_text(original_md + "\nAppended unverified claim.\n", encoding="utf-8")
        bad = audit_run(run)
        self.assertFalse(bad["ok"])
        self.assertFalse(bad["deliverables_match"])
        self.assertTrue(any("dossier.md content does not match" in p for p in bad["problems"]), bad["problems"])
        dossier.write_text(original_md, encoding="utf-8")
        self.assertTrue(audit_run(run)["ok"])

        # Editing a decision field in evidence.json while keeping audit_id/summary fails.
        ev_path = run / "evidence.json"
        original = json.loads(ev_path.read_text(encoding="utf-8"))
        tampered = json.loads(json.dumps(original))
        tampered["conflicts"] = []
        ev_path.write_text(json.dumps(tampered), encoding="utf-8")
        bad = audit_run(run)
        self.assertFalse(bad["ok"])
        self.assertIn("conflicts", bad["mismatched_fields"])
        self.assertTrue(any("'conflicts' does not match" in p for p in bad["problems"]), bad["problems"])

        # A non-object evidence.json is reported cleanly, not raised.
        ev_path.write_text("[1, 2, 3]\n", encoding="utf-8")
        bad = audit_run(run)
        self.assertFalse(bad["ok"])
        self.assertTrue(any("not a JSON object" in p for p in bad["problems"]), bad["problems"])

    def test_cli_audit_success_and_failure(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        result = build_showcase(Path(tmp.name) / "runs")
        run = Path(result["run_dir"])
        out = io.StringIO()
        with redirect_stdout(out):
            rc = main(["--audit", str(run), "--no-color"])
        self.assertEqual(rc, 0, out.getvalue())
        self.assertIn("verified", out.getvalue())
        self.assertIn("not a signature", out.getvalue())

        (run / "dossier.html").unlink()
        out = io.StringIO()
        with redirect_stdout(out):
            rc = main(["--audit", str(run), "--no-color"])
        self.assertEqual(rc, 1)
        self.assertIn("audit failed", out.getvalue())
        self.assertIn("dossier.html MISSING", out.getvalue())

    def test_cli_audit_rejects_mixed_flags(self):
        with redirect_stdout(io.StringIO()), patch("sys.stderr", io.StringIO()):
            with self.assertRaises(SystemExit):
                main(["--audit", "latest", "goal"])
            with self.assertRaises(SystemExit):
                main(["--audit", "latest", "--demo"])


if __name__ == "__main__":
    unittest.main()
