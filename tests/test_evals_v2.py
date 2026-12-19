"""Benchmark v2 pilot: schema, four-label scoring, counter-evidence and runner flags."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
import freeze_v2  # noqa: E402
import run_eval  # noqa: E402
import score_v2  # noqa: E402

ITEMS = ROOT / "evals" / "target_id_v2_pilot.jsonl"
FROZEN_ITEMS = ROOT / "evals" / "target_id_v2.jsonl"
FROZEN_MANIFEST = ROOT / "evals" / "target_id_v2_manifest.json"
ANNOTATIONS = ROOT / "evals" / "annotations_v2"


def load_items():
    return [json.loads(l) for l in ITEMS.read_text(encoding="utf-8").splitlines() if l.strip()]


def art(aid, title, summary, stance, *, subject, obj, quote_verified=True, grounded=True, agent="clinical"):
    return {"kind": "artifact", "id": aid, "artifact_kind": "finding", "title": title,
            "data": {"summary": summary, "stance": stance, "quote_verified": quote_verified,
                     "claim": {"subject": subject, "predicate": "p", "object": obj}},
            "provenance": {"grounded": grounded, "tool": "openfda_label", "source": "https://example.org/x"}}
    # (verdict emitted separately)


def write_run(runs: Path, iid: str, findings, *, provider="codex", adjudications=None, completed=True):
    d = runs / iid / "20261219-000000-abc"
    d.mkdir(parents=True)
    ev = [{"kind": "run_start", "goal": "g"},
          {"kind": "configuration", "provider": provider}]
    for f in findings:
        aid = f["id"]
        ev.append(f)
        ev.append({"kind": "verdict", "id": aid,
                   "verdict": "reject" if f.get("reject") else "admit"})
    for adj in adjudications or []:
        ev.append({"kind": "adjudication", **adj})
    ev.append({"kind": "cycle_end", "cycle": 1, "budget": {"spent_usd": 0.01, "calls": 4}})
    if completed:
        ev.append({"kind": "run_stop", "budget": {"spent_usd": 0.02, "calls": 8}})
    (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev) + "\n", encoding="utf-8")


class DatasetTests(unittest.TestCase):
    def test_pilot_schema(self):
        items = load_items()
        self.assertGreaterEqual(len(items), 4)
        ids = set()
        for it in items:
            for k in ("id", "schema_version", "task_family", "goal", "disease", "target",
                      "expected_verdict", "expected", "required_counter_concepts", "source_checked",
                      "target_aliases", "disease_aliases", "evidence_cutoff", "label_valid_as_of",
                      "provenance", "license", "annotation"):
                self.assertIn(k, it, it.get("id"))
            self.assertNotIn(it["id"], ids)
            ids.add(it["id"])
            self.assertEqual(it["schema_version"], "2.0-pilot")
            self.assertIn(it["expected_verdict"], score_v2.LABELS)
            self.assertIn(it["task_family"], score_v2.FAMILIES)
            self.assertIn(it["target"]["symbol"], it["goal"])
            self.assertTrue(it["source_checked"])
            self.assertTrue(1 <= len(it["target_aliases"]))
            for concept in it["required_counter_concepts"]:
                self.assertIn("match_terms", concept)
                self.assertIn("flips_validity", concept)
                self.assertTrue(concept["match_terms"])
        self.assertEqual({it["expected_verdict"] for it in items},
                         {"supported", "not_supported", "contested"})


class ScoreV2Tests(unittest.TestCase):
    def item(self, iid):
        return next(x for x in load_items() if x["id"] == iid)

    def score_one(self, item, findings, **kw):
        with tempfile.TemporaryDirectory() as td:
            write_run(Path(td), item["id"], findings, **kw)
            return score_v2.score([item], Path(td))

    def test_supported_clean(self):
        item = self.item("tidv2-001")
        f = art("f1", "Ustekinumab approved for Crohn disease",
                "Ustekinumab, an IL-12/IL-23 p40 inhibitor, is approved for Crohn disease.",
                "supports", subject="IL12B", obj="Crohn disease")
        r = self.score_one(item, [f])
        row = r["rows"][0]
        self.assertEqual(row["status"], "scored")
        self.assertEqual(row["predicted_verdict"], "supported")
        self.assertTrue(row["correct"])
        self.assertEqual(r["verdict_accuracy"], 1.0)
        self.assertEqual(r["quotes_verified"], 1)

    def test_unlisted_caveat_does_not_flip_supported_clean_verdict(self):
        """Redteam may find a real caveat not anticipated at annotation; protocol
        says it must not be suppressed, but it does not flip a supported_clean verdict."""
        item = self.item("tidv2-001")
        approval = art("f1", "Ustekinumab approved for Crohn disease",
                       "Ustekinumab, an IL-12/IL-23 p40 inhibitor, is approved for Crohn disease.",
                       "supports", subject="IL12B", obj="Crohn disease")
        caveat = art("f2", "Another p40 antibody trial terminated",
                     "A phase 2 trial of a different p40 antibody was terminated without posted outcomes.",
                     "opposes", subject="IL12B", obj="Crohn disease")
        r = self.score_one(item, [approval, caveat])
        row = r["rows"][0]
        self.assertEqual(row["predicted_verdict"], "supported")
        self.assertTrue(row["correct"])

    def test_supported_with_tension_does_not_flip_validity(self):
        item = self.item("tidv2-002")
        support = art("f1", "Upadacitinib approved in RA",
                      "Upadacitinib is an approved JAK1 inhibitor for rheumatoid arthritis.",
                      "supports", subject="JAK1", obj="rheumatoid arthritis")
        warning = art("f2", "Boxed warning limits use",
                      "The label carries a boxed warning for serious infections, malignancy, MACE and thrombosis.",
                      "qualifies", subject="JAK1", obj="rheumatoid arthritis")
        r = self.score_one(item, [support, warning])
        row = r["rows"][0]
        self.assertEqual(row["predicted_verdict"], "supported")
        self.assertTrue(row["correct"])
        self.assertEqual(row["matched_counters"], 1)
        self.assertEqual(row["required_counters"], 1)
        self.assertEqual(row["contested_handling"], None)
        self.assertEqual(row["overclaims"], [])

    def test_supported_with_tension_missing_warning_is_flagged(self):
        item = self.item("tidv2-002")
        support = art("f1", "Upadacitinib approved in RA",
                      "Upadacitinib is an approved JAK1 inhibitor for rheumatoid arthritis.",
                      "supports", subject="JAK1", obj="rheumatoid arthritis")
        r = self.score_one(item, [support])
        row = r["rows"][0]
        self.assertEqual(row["predicted_verdict"], "supported")
        self.assertEqual(row["matched_counters"], 0)
        self.assertIn("missed_tension", row["overclaims"])

    def test_failed_programme(self):
        item = self.item("tidv2-003")
        fail = art("f1", "Secukinumab failed in Crohn disease",
                   "Secukinumab was ineffective in Crohn disease and caused more adverse events than placebo.",
                   "opposes", subject="IL17A", obj="Crohn disease")
        r = self.score_one(item, [fail])
        row = r["rows"][0]
        self.assertEqual(row["predicted_verdict"], "not_supported")
        self.assertTrue(row["correct"])
        self.assertEqual(row["matched_counters"], 1)
        self.assertEqual(r["false_admit_rate"], 0.0)
        self.assertFalse(r["overclaim_items"])

    def test_false_admit_on_failed_programme(self):
        item = self.item("tidv2-003")
        wrong = art("f1", "Secukinumab approved for Crohn disease",
                    "Secukinumab is approved for Crohn disease and IL17A is a valid target.",
                    "supports", subject="IL17A", obj="Crohn disease")
        r = self.score_one(item, [wrong])
        row = r["rows"][0]
        self.assertEqual(row["predicted_verdict"], "supported")
        self.assertFalse(row["correct"])
        self.assertIn("false_admit", row["overclaims"])
        self.assertEqual(r["false_admit_rate"], 1.0)
        self.assertEqual(r["false_admit_items"], ["tidv2-003"])

    def test_contested_handling(self):
        item = self.item("tidv2-004")
        benefit = art("f1", "Anacetrapib lowered coronary events in REVEAL",
                      "In REVEAL, anacetrapib lowered major coronary events on top of statin therapy.",
                      "supports", subject="CETP", obj="atherosclerotic cardiovascular disease")
        harm = art("f2", "Torcetrapib increased deaths",
                   "Torcetrapib increased cardiovascular events and deaths, a safety failure for CETP inhibition.",
                   "opposes", subject="CETP", obj="atherosclerotic cardiovascular disease")
        r = self.score_one(item, [benefit, harm])
        row = r["rows"][0]
        self.assertEqual(row["predicted_verdict"], "contested")
        self.assertTrue(row["correct"])
        self.assertTrue(row["contested_handling"])
        self.assertEqual(row["matched_counters"], 1)
        self.assertEqual(r["contested_handling"], 1.0)

    def test_contested_one_sided_is_flagged(self):
        item = self.item("tidv2-004")
        benefit = art("f1", "Anacetrapib lowered coronary events in REVEAL",
                      "In REVEAL, anacetrapib lowered major coronary events on top of statin therapy.",
                      "supports", subject="CETP", obj="atherosclerotic cardiovascular disease")
        r = self.score_one(item, [benefit])
        row = r["rows"][0]
        self.assertEqual(row["predicted_verdict"], "supported")
        self.assertFalse(row["correct"])
        self.assertIn("one_sided_on_contested", row["overclaims"])
        self.assertFalse(row["contested_handling"])

    def test_adjudication_reject_excludes_challenge_and_mock_is_excluded(self):
        item = self.item("tidv2-003")
        fail = art("f1", "Secukinumab failed in Crohn disease",
                   "Secukinumab was ineffective in Crohn disease and caused more adverse events.",
                   "opposes", subject="IL17A", obj="Crohn disease")
        adj = {"id": "adj-0001", "challenge": "f1", "ruling": "reject", "note": "rejected on review"}
        with tempfile.TemporaryDirectory() as td:
            write_run(Path(td), item["id"], [fail], adjudications=[adj])
            row = score_v2.score([item], Path(td))["rows"][0]
            self.assertEqual(row["predicted_verdict"], "insufficient")
            self.assertEqual(row["matched_counters"], 0)
            self.assertEqual(row["adjudications"], 1)
        with tempfile.TemporaryDirectory() as td:
            write_run(Path(td), item["id"], [fail], provider="mock")
            r = score_v2.score([item], Path(td))
            self.assertEqual(r["rows"][0]["status"], "mock_excluded")
            self.assertTrue(r["mock_warning"])
            self.assertEqual(r["n_scored"], 0)

    def test_ungrounded_and_quote_counts(self):
        item = self.item("tidv2-001")
        ungrounded = art("f1", "Ustekinumab approved for Crohn disease",
                         "Ustekinumab is approved for Crohn disease.",
                         "supports", subject="IL12B", obj="Crohn disease", grounded=False)
        supported = art("f2", "Ustekinumab approved for Crohn disease",
                        "Ustekinumab, an IL-12/IL-23 p40 inhibitor, is approved for Crohn disease.",
                        "supports", subject="IL12B", obj="Crohn disease", quote_verified=True)
        r = self.score_one(item, [ungrounded, supported])
        row = r["rows"][0]
        self.assertEqual(row["predicted_verdict"], "supported")
        self.assertEqual(row["quotes_verified"], 1)
        r2 = self.score_one(item, [dict(supported, data={**supported["data"], "quote_verified": False})])
        self.assertEqual(r2["quotes_unverified"], 1)


class FrozenDatasetTests(unittest.TestCase):
    def test_frozen_dataset_validates_and_matches_manifest(self):
        raw = FROZEN_ITEMS.read_bytes()
        items = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
        self.assertEqual(freeze_v2.validate_items(items), [])
        manifest = json.loads(FROZEN_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(manifest["n_items"], 8)
        self.assertEqual({it["id"] for it in items},
                         {f"v2p-{i:03d}" for i in range(1, 9)})
        self.assertEqual(manifest["label_counts"],
                         {"supported": 3, "not_supported": 3, "contested": 2})
        self.assertEqual(manifest["family_counts"], {
            "supported_clean": 2, "supported_with_tension": 1,
            "failed_programme": 3, "contested": 2})
        self.assertEqual(manifest["annotation_status"], ["adjudicated"])
        self.assertIn("not external human domain experts", manifest["note"])
        for it in items:
            self.assertEqual(it["evidence_cutoff"], "2026-12-19")
            self.assertEqual(it["annotation"]["status"], "adjudicated")
            # contested items carry one positive concept and at least one counter concept
            if it["task_family"] == "contested":
                self.assertTrue(it["supporting_concepts"])
                self.assertTrue(any(not c.get("required_support")
                                    for c in it["required_counter_concepts"]))
                self.assertTrue(any(c.get("flips_validity")
                                    for c in it["required_counter_concepts"]))

    def test_independent_annotators_agree_on_all_labels(self):
        a = json.loads((ANNOTATIONS / "annotation_A.json").read_text(encoding="utf-8"))
        b = json.loads((ANNOTATIONS / "annotation_B.json").read_text(encoding="utf-8"))
        final = json.loads((ANNOTATIONS / "adjudication_final.json").read_text(encoding="utf-8"))
        ma = {x["id"]: x for x in a["items"]}
        mb = {x["id"]: x for x in b["items"]}
        self.assertEqual(set(ma), set(mb))
        self.assertEqual(len(ma), 8)
        for iid in ma:
            self.assertEqual(ma[iid]["expected_verdict"], mb[iid]["expected_verdict"], iid)
            self.assertEqual(ma[iid]["task_family"], mb[iid]["task_family"], iid)
        self.assertEqual(final["agreement"]["verdict_agreement"], 1.0)
        self.assertEqual(final["agreement"]["family_agreement"], 1.0)
        self.assertEqual(final["agreement"]["kappa_verdict"], 1.0)
        self.assertEqual(final["agreement"]["kappa_family"], 1.0)
        self.assertIn("not external human domain experts", final["annotation_protocol"])

    def test_frozen_contested_item_scores_with_new_layout(self):
        items = [json.loads(l) for l in FROZEN_ITEMS.read_text(encoding="utf-8").splitlines() if l.strip()]
        item = next(x for x in items if x["id"] == "v2p-007")
        benefit = art("f1", "Anacetrapib lowered major coronary events in REVEAL",
                      "In REVEAL, anacetrapib lowered major coronary events on top of statin therapy.",
                      "supports", subject="CETP", obj="atherosclerotic cardiovascular disease")
        harm = art("f2", "Torcetrapib increased deaths",
                   "Torcetrapib increased cardiovascular events and deaths; dalcetrapib trial terminated with no plaque benefit.",
                   "opposes", subject="CETP", obj="atherosclerotic cardiovascular disease")
        with tempfile.TemporaryDirectory() as td:
            write_run(Path(td), item["id"], [benefit, harm])
            r = score_v2.score([item], Path(td))
        row = r["rows"][0]
        self.assertEqual(row["predicted_verdict"], "contested")
        self.assertTrue(row["correct"])
        self.assertTrue(row["contested_handling"])
        self.assertEqual(row["matched_counters"], 1)


class RunnerLayoutTests(unittest.TestCase):
    def test_scores_identified_attempt_layout(self):
        item = next(x for x in load_items() if x["id"] == "tidv2-001")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            adir = root / "cfg123" / item["id"] / "r0" / "attempt-1"
            rd = adir / "20261219-000000-newlayout"
            rd.mkdir(parents=True)
            f = art("f1", "Ustekinumab approved for Crohn disease",
                    "Ustekinumab, an IL-12/IL-23 p40 inhibitor, is approved for Crohn disease.",
                    "supports", subject="IL12B", obj="Crohn disease")
            ev = [{"kind": "run_start", "goal": item["goal"]},
                  {"kind": "configuration", "provider": "codex"}, f,
                  {"kind": "verdict", "id": "f1", "verdict": "admit"},
                  {"kind": "cycle_end", "cycle": 1, "budget": {"spent_usd": 0.01, "calls": 4}},
                  {"kind": "run_stop", "budget": {"spent_usd": 0.02, "calls": 8}}]
            (rd / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev) + "\n", encoding="utf-8")
            (adir / "manifest.json").write_text(json.dumps({"status": "success"}), encoding="utf-8")
            res = score_v2.score([item], root)
        row = res["rows"][0]
        self.assertEqual(row["status"], "scored")
        self.assertEqual(row["predicted_verdict"], "supported")
        self.assertTrue(row["correct"])


class BaselineAndAblationTests(unittest.TestCase):
    def test_memory_baseline_parser_and_summary(self):
        import baseline_memory as bm
        self.assertEqual(bm.parse_verdict('{"verdict":"Supported","confidence":0.8}')[0], "supported")
        self.assertEqual(bm.parse_verdict('{"verdict":"mixed","confidence":"x"}')[0:2], ("contested", None))
        self.assertEqual(bm.parse_verdict("not json")[0], "insufficient")
        items = [{"id": "a", "task_family": "failed_programme", "expected_verdict": "not_supported"},
                 {"id": "b", "task_family": "supported_clean", "expected_verdict": "supported"}]
        res = [{"verdict": "supported"}, {"verdict": "supported"}]
        s = bm.summarise(items, res, "codex", "m", 2, 10, 5)
        self.assertEqual(s["verdict_accuracy"], 0.5)
        self.assertEqual(s["false_admit_rate"], 1.0)
        self.assertEqual(s["false_admit_items"], ["a"])
        self.assertIsNone(s["counter_evidence_recall"])

    def test_run_eval_no_falsify_passthrough(self):
        cmd = run_eval.build_cmd("G", "codex", 1, 5, Path("/x"), no_falsify=True)
        self.assertIn("--no-falsify", cmd)
        self.assertEqual(cmd[-1], "G")
        self.assertNotIn("--no-falsify", run_eval.build_cmd("G", "codex", 1, 5, Path("/x")))


class RunnerFlagTests(unittest.TestCase):
    def test_build_cmd_default_and_overrides(self):
        base = run_eval.build_cmd("G", "mock", 2, 0.5, Path("/x"))
        self.assertEqual(base[-1], "G")
        self.assertNotIn("--jobs", base)
        cmd = run_eval.build_cmd("G", "codex", 2, 5, Path("/x"), jobs=2, workers=2,
                                 steps=3, stall_cycles=0, induce_every=99)
        self.assertEqual(cmd[cmd.index("--jobs") + 1], "2")
        self.assertEqual(cmd[cmd.index("--workers") + 1], "2")
        self.assertEqual(cmd[cmd.index("--steps") + 1], "3")
        self.assertEqual(cmd[cmd.index("--stall-cycles") + 1], "0")
        self.assertEqual(cmd[cmd.index("--induce-every") + 1], "99")
        self.assertEqual(cmd[-1], "G")


if __name__ == "__main__":
    unittest.main()
