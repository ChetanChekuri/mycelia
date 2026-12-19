"""evals/dev_v1.jsonl: the 25-question development set.

Every label must cite a checked source, the set must cover each category,
and it must not reuse a v2 question (v2 is kept for later checks).
"""

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
import score  # noqa: E402

CATEGORIES = {"easy", "ambiguous", "negative", "recent", "obscure"}
SOURCE_KINDS = {"pmid", "nct", "chembl", "url", "uniprot", "ctgov"}


def load(name):
    return [json.loads(l) for l in (ROOT / "evals" / name).read_text(encoding="utf-8").splitlines() if l.strip()]


class DevSetTest(unittest.TestCase):
    def setUp(self):
        self.items = load("dev_v1.jsonl")

    def test_size_ids_and_labels(self):
        self.assertEqual(len(self.items), 25)
        self.assertEqual(len({i["id"] for i in self.items}), 25)
        for lab in score.LABELS:
            self.assertGreater(sum(i["expected"] == lab for i in self.items), 0, lab)
        self.assertEqual({i["category"] for i in self.items}, CATEGORIES)

    def test_each_item_is_complete_and_sourced(self):
        for i in self.items:
            for k in ("goal", "disease", "target", "expected", "category", "as_of", "evidence",
                      "sources", "adjudication", "target_aliases", "disease_aliases", "review"):
                self.assertTrue(i.get(k), (i["id"], k))
            self.assertIn(i["expected"], score.LABELS, i["id"])
            self.assertRegex(i["as_of"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertRegex(i["target"]["symbol"], r"^[A-Z0-9]+$")
            self.assertRegex(i["target"]["uniprot"], r"^([OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2})$")
            self.assertTrue(i["source_checked"], i["id"])
            self.assertTrue(1 <= len(i["evidence"]) <= 3, i["id"])
            self.assertIn(i["disease"], i["goal"], i["id"])
            self.assertIn(i.get("asked_as") or i["target"]["symbol"], i["goal"], i["id"])
            for s in i["sources"]:
                self.assertIn(s["kind"], SOURCE_KINDS, i["id"])
                self.assertTrue(s["ref"] and s["detail"], i["id"])
                if s["kind"] == "pmid":
                    self.assertRegex(s["ref"], r"^\d{7,9}$")
                if s["kind"] == "nct":
                    self.assertRegex(s["ref"], r"^NCT\d{8}$")
                if s["kind"] == "url":
                    self.assertTrue(s["ref"].startswith("https://"), i["id"])
                self.assertLessEqual(len(s["detail"].split()), 25, (i["id"], "quotes stay short"))

    def test_required_cases(self):
        by_goal = {i["goal"]: i for i in self.items}
        il23r = by_goal["Is IL23R a valid drug target for Crohn's disease?"]
        self.assertEqual(il23r["evidence_scope"], "direct")
        variants = [i for i in self.items if i.get("variant_of") == il23r["id"]]
        self.assertGreaterEqual(len(variants), 2)              # paraphrase and wrong disease
        self.assertTrue(any(i.get("asked_as") for i in self.items))   # ambiguous name
        symbols = {i["target"]["symbol"] for i in self.items}
        self.assertTrue({"ITGB7", "TACR1", "NGF"} <= symbols)

    def test_no_v2_question_is_reused(self):
        v2 = load("target_id_v2_holdout.jsonl")
        pairs = {(i["target"]["symbol"], i["disease"].lower()) for i in v2}
        goals = {i["goal"] for i in v2}
        for i in self.items:
            self.assertNotIn((i["target"]["symbol"], i["disease"].lower()), pairs, i["id"])
            self.assertNotIn(i["goal"], goals, i["id"])

    def test_scorer_reads_the_items(self):
        for i in self.items:
            score.analyse_run([{"kind": "conclusion", "answer": i["expected"]}, {"kind": "run_stop"}], i)


if __name__ == "__main__":
    unittest.main()
