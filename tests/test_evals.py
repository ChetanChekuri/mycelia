import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))

import run_eval  # noqa: E402
import score  # noqa: E402

ITEMS = ROOT / "evals" / "target_id_v1.jsonl"


def item(i, expected, sym="TNF", disease="Crohn disease", **kw):
    d = {"id": i, "goal": f"goal {i}", "disease": disease,
         "target": {"symbol": sym, "uniprot": "P01375"}, "expected": expected,
         "target_aliases": [], "disease_aliases": []}
    d.update(kw)
    return d


def write_run(runs, iid, goal, findings, spend=0.01, stop=True, provider="anthropic", failed=False):
    d = Path(runs) / iid / "20260101-000000-abc"
    d.mkdir(parents=True)
    ev = [{"kind": "run_start", "goal": goal},
          {"kind": "configuration", "provider": provider}]
    for n, (text, verdict, grounded) in enumerate(findings):
        aid = f"find-{n}"
        ev.append({"kind": "artifact", "id": aid, "artifact_kind": "finding", "title": "t",
                   "data": {"summary": text}, "verdict": "pending",
                   "provenance": {"grounded": grounded}})
        ev.append({"kind": "verdict", "id": aid, "verdict": verdict})
    ev.append({"kind": "cycle_end", "cycle": 1, "budget": {"spent_usd": spend / 2}})
    if stop:
        ev.append({"kind": "run_stop", "budget": {"spent_usd": spend}, "failed": failed})
    (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev) + "\ntorn{", encoding="utf-8")


class ItemFileTest(unittest.TestCase):
    def load(self, name):
        return [json.loads(l) for l in (ROOT / "evals" / name).read_text(encoding="utf-8").splitlines() if l.strip()]

    def test_item_files_are_well_formed(self):
        for name in ("target_id_v1.jsonl", "target_id_v2_holdout.jsonl"):
            items = self.load(name)
            self.assertEqual(len({i["id"] for i in items}), len(items), name)
            for i in items:
                self.assertIn(i["expected"], ("supported", "not_supported", "unclear"), i["id"])
                self.assertTrue(i["goal"] and i["disease"] and i["target"]["symbol"] and i["evidence"], i["id"])

    def test_v2_is_new_and_balanced(self):
        v1, v2 = self.load("target_id_v1.jsonl"), self.load("target_id_v2_holdout.jsonl")
        pairs = {(i["target"]["symbol"], i["disease"].lower()) for i in v1}
        self.assertFalse([i["id"] for i in v2 if (i["target"]["symbol"], i["disease"].lower()) in pairs])
        self.assertFalse({i["id"] for i in v1} & {i["id"] for i in v2})
        self.assertTrue(all(i["source_checked"] for i in v2))
        counts = {k: sum(i["expected"] == k for i in v2) for k in ("supported", "not_supported", "unclear")}
        self.assertEqual(counts, {"supported": 7, "not_supported": 7, "unclear": 6})


class ClassifyTest(unittest.TestCase):
    def test_stances(self):
        it = item("a", "supported")
        self.assertEqual(score.classify_finding("Infliximab is approved for Crohn disease; TNF inhibitor", it), "supporting")
        self.assertEqual(score.classify_finding("TNF blockade failed in Crohn disease", it), "contradicting")
        self.assertEqual(score.classify_finding("TNF is not approved for Crohn disease", it), "contradicting")
        self.assertEqual(score.classify_finding("TNF expression noted in Crohn disease", it), "neutral")
        self.assertEqual(score.classify_finding("TNF approved for psoriasis", it), "irrelevant")
        self.assertEqual(score.classify_finding("Crohn disease approved drugs", it), "irrelevant")
        # word boundary: TNFSF11 is not TNF
        self.assertEqual(score.classify_finding("TNFSF11 approved for Crohn disease", it), "irrelevant")

    def test_structured_stance_overrides_keyword_heuristic(self):
        it = item("a", "supported")
        text = "TNF in Crohn disease: a clinical trial report"
        self.assertEqual(score.classify_finding(text, it, stance="opposes"), "contradicting")
        self.assertEqual(score.classify_finding(text, it, stance="supports"), "supporting")
        self.assertEqual(score.classify_finding(text, it, stance="qualifies"), "neutral")
        self.assertEqual(score.classify_finding(text, it, stance="context"), "neutral")
        # A structured stance does not override relevance.
        self.assertEqual(score.classify_finding("TNF in psoriasis", it, stance="supports"), "irrelevant")
        # Unknown/missing stance falls back to keywords.
        self.assertEqual(
            score.classify_finding("TNF blockade failed in Crohn disease", it, stance="unrecognised"),
            "contradicting",
        )
        # Structured claim fields can establish relevance for a short summary.
        art = {"title": "Clinical precedent", "data": {
            "summary": "Completed phase 3 trial with posted results.",
            "stance": "supports",
            "claim": {"subject": "TNF", "predicate": "clinical_precedent", "object": "Crohn disease"},
        }}
        self.assertIn("TNF", score.claim_text(art))
        self.assertEqual(score.classify_finding(score.claim_text(art), it, stance="supports"), "supporting")


class ScoreTest(unittest.TestCase):
    def test_end_to_end(self):
        items = [item("s", "supported"), item("n", "not_supported"), item("u", "unclear"),
                 item("fa", "not_supported"), item("x", "supported"), item("m", "supported"),
                 item("inc", "supported")]
        with tempfile.TemporaryDirectory() as td:
            ok = ("TNF inhibitors are approved for Crohn disease", "admit", True)
            bad = ("TNF trial in Crohn disease failed, no efficacy", "admit", True)
            write_run(td, "s", "goal s", [ok])
            write_run(td, "n", "goal n", [bad], spend=0.03)
            write_run(td, "u", "goal u", [])
            write_run(td, "fa", "goal fa", [ok, ("TNF Crohn disease approved for use", "reject", True)])
            write_run(td, "m", "WRONG GOAL", [ok])
            write_run(td, "inc", "goal inc", [ok], stop=False)
            # ungrounded admit must not count; deferred must not count
            write_run(td, "x", "goal x", [(ok[0], "admit", False), (ok[0], "defer", True)])
            r = score.score(items, Path(td))
        by = {x["id"]: x for x in r["rows"]}
        self.assertEqual(by["s"]["verdict"], "supported")
        self.assertEqual(by["n"]["verdict"], "not_supported")
        self.assertEqual(by["u"]["verdict"], "unclear")
        self.assertEqual(by["fa"]["verdict"], "supported")
        self.assertEqual(by["x"]["verdict"], "unclear")
        self.assertEqual(by["m"]["status"], "goal_mismatch")
        self.assertEqual(by["inc"]["status"], "incomplete")
        self.assertEqual(r["n_scored"], 5)
        self.assertEqual(r["false_admit_rate"], 0.5)  # n ok, fa wrong
        self.assertEqual(r["false_admit_items"], ["fa"])
        self.assertEqual(r["false_admit_claims"], 1)
        self.assertEqual(r["accuracy"], 0.6)  # s, n, u correct of 5
        self.assertEqual(r["coverage"], 0.6)  # s, n, fa decisive
        self.assertEqual(r["confusion_matrix"]["not_supported"]["supported"], 1)
        self.assertAlmostEqual(by["n"]["spend_usd"], 0.03)
        self.assertFalse(r["mock_warning"])
        self.assertIn("False-admit", score.to_markdown(r))

    def test_conflict_is_unclear_and_mock_warns(self):
        with tempfile.TemporaryDirectory() as td:
            write_run(td, "c", "goal c", [("TNF approved for Crohn disease", "admit", True),
                                          ("TNF Crohn disease trial failed", "admit", True)],
                      provider="mock")
            r = score.score([item("c", "unclear")], Path(td))
        self.assertEqual(r["rows"][0]["verdict"], "unclear")
        self.assertTrue(r["mock_warning"])
        self.assertIn("WARNING", score.to_markdown(r))

    def test_no_runs(self):
        with tempfile.TemporaryDirectory() as td:
            r = score.score([item("z", "supported")], Path(td))
        self.assertEqual(r["n_scored"], 0)
        self.assertIsNone(r["accuracy"])

    def test_structured_stance_end_to_end(self):
        """An admitted refutation must count as contradicting even when worded positively,
        and a structured supporting claim with minimal prose must still be relevant."""
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "s" / "20260101-000000-abc"
            d.mkdir(parents=True)
            ev = [
                {"kind": "run_start", "goal": "goal s"},
                {"kind": "configuration", "provider": "deepseek"},
                {"kind": "artifact", "id": "find-1", "artifact_kind": "finding",
                 "title": "Clinical precedent", "verdict": "pending",
                 "data": {"summary": "Completed phase 3 trial with posted results.",
                          "stance": "supports",
                          "claim": {"subject": "TNF", "predicate": "clinical_precedent",
                                    "object": "Crohn disease"}},
                 "provenance": {"grounded": True}},
                {"kind": "verdict", "id": "find-1", "verdict": "admit"},
                {"kind": "run_stop", "budget": {"spent_usd": 0.02}},
            ]
            (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev) + "\n", encoding="utf-8")
            r = score.score([item("s", "supported")], Path(td))
            self.assertEqual(r["rows"][0]["verdict"], "supported")
            self.assertEqual(r["rows"][0]["supporting"], ["find-1"])
            self.assertEqual(r["rows"][0]["admitted_findings"], 1)

            # Same artifact but structured as an admitted refutation of a positive-worded sentence.
            ev[2]["data"] = {"summary": "TNF inhibitor was superior and approved for Crohn disease.",
                             "stance": "opposes",
                             "claim": {"subject": "TNF", "predicate": "safety_margin",
                                       "object": "Crohn disease"}}
            (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev) + "\n", encoding="utf-8")
            r = score.score([item("s", "not_supported")], Path(td))
            self.assertEqual(r["rows"][0]["verdict"], "not_supported")
            self.assertEqual(r["rows"][0]["contradicting"], ["find-1"])

            # An expert rejection of the challenge excludes it from the verdict.
            ev_adj = ev + [{"kind": "adjudication", "id": "adj-0001", "challenge": "find-1",
                            "ruling": "reject", "note": "expert review rejected it"}]
            (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev_adj) + "\n", encoding="utf-8")
            r = score.score([item("s", "unclear")], Path(td))
            self.assertEqual(r["rows"][0]["verdict"], "unclear")
            self.assertEqual(r["rows"][0]["contradicting"], [])
            # Narrowing turns the refutation into a neutral qualification.
            ev_adj[-1]["ruling"] = "narrow"
            (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev_adj) + "\n", encoding="utf-8")
            r = score.score([item("s", "unclear")], Path(td))
            self.assertEqual(r["rows"][0]["verdict"], "unclear")
            self.assertEqual(r["rows"][0]["contradicting"], [])


class RunnerTest(unittest.TestCase):
    def test_done_and_select(self):
        with tempfile.TemporaryDirectory() as td:
            write_run(td, "a", "g", [], stop=True)
            write_run(td, "b", "g", [], stop=False)
            self.assertTrue(run_eval.is_done(Path(td) / "a"))
            self.assertFalse(run_eval.is_done(Path(td) / "b"))
            write_run(td, "f", "g", [], failed=True)  # e.g. a usage limit: retry it
            self.assertFalse(run_eval.is_done(Path(td) / "f"))
            self.assertEqual(score.score([item("f", "supported") | {"goal": "g"}], Path(td))["n_scored"], 0)
        items = [{"id": "a"}, {"id": "b"}, {"id": "c"}]
        self.assertEqual([i["id"] for i in run_eval.select(items, ["c", "a"], None)], ["a", "c"])
        with self.assertRaises(SystemExit):
            run_eval.select(items, ["zzz"], None)

    def test_cmd(self):
        cmd = run_eval.build_cmd("G", "mock", 2, 0.5, Path("/x"))
        self.assertIn("--plain", cmd)
        self.assertEqual(cmd[-1], "G")
        self.assertEqual(cmd[cmd.index("--provider") + 1], "mock")


class DatasetTest(unittest.TestCase):
    def test_schema(self):
        lines = [l for l in ITEMS.read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertTrue(30 <= len(lines) <= 40)
        ids = set()
        for l in lines:
            d = json.loads(l)
            for k in ("id", "goal", "disease", "target", "expected", "evidence", "notes",
                      "source_checked", "target_aliases", "disease_aliases"):
                self.assertIn(k, d, d.get("id"))
            self.assertNotIn(d["id"], ids)
            ids.add(d["id"])
            self.assertIn(d["expected"], score.LABELS)
            self.assertRegex(d["target"]["symbol"], r"^[A-Z0-9]+$")
            self.assertRegex(d["target"]["uniprot"], r"^([OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2})$")
            self.assertTrue(1 <= len(d["evidence"]) <= 3, d["id"])
            self.assertIsInstance(d["source_checked"], bool)
            self.assertIn(d["target"]["symbol"], d["goal"])
            self.assertIn(d["disease"], d["goal"])
            self.assertTrue(d["disease_aliases"] and d["target_aliases"])
        exp = [json.loads(l)["expected"] for l in lines]
        for lab in score.LABELS:
            self.assertGreater(exp.count(lab), 0)


if __name__ == "__main__":
    unittest.main()
