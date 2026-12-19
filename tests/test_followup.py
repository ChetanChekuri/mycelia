"""One targeted follow-up when a single missing fact could change an unclear answer."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mycelia.blackboard import conclusion_view
from mycelia.config import Config


def harness(**over):
    from mycelia.loop import Harness
    cfg = Config.load(provider="mock", demo=True, run_dir=Path(tempfile.mkdtemp()), **over)
    return Harness("Is IL23R a valid Crohn's disease target?", cfg)


UNCLEAR = {"answer": "unclear", "status": "accepted", "statement": "s", "for": [], "against": [],
           "decisive_gap": "What did the phase 3 icotrokinra Crohn's trial report?"}


class FollowUpTest(unittest.TestCase):
    def run_followup(self, first, second=None, **over):
        h = harness(**over)
        second = second or {"answer": "supported", "status": "accepted", "statement": "t",
                            "for": [], "against": [], "decisive_gap": "another"}
        with mock.patch("mycelia.loop.Worker") as W, mock.patch("mycelia.loop.Critic") as C, \
                mock.patch("mycelia.loop.Concluder") as K:
            W.return_value.run.return_value = []
            K.return_value.conclude.return_value = dict(second)
            out = h._follow_up(object(), dict(first))
        h.bb.close()
        return out, W, K

    def test_runs_once_and_reconcludes(self):
        out, W, K = self.run_followup(UNCLEAR)
        self.assertEqual(W.return_value.run.call_count, 1)
        job = W.return_value.run.call_args[0][0]
        self.assertEqual(job.role, "clinical")
        self.assertIn("icotrokinra", job.objective)
        self.assertEqual(K.return_value.conclude.call_count, 1)
        self.assertEqual(out["answer"], "supported")
        self.assertTrue(out["followup"]["ran"])
        self.assertEqual(out["followup"]["first_answer"], "unclear")
        self.assertNotIn("decisive_gap", out)   # the second answer cannot ask for another

    def test_skipped_unless_unclear_with_a_gap(self):
        for first in ({**UNCLEAR, "answer": "supported"}, {**UNCLEAR, "decisive_gap": ""}):
            out, W, _ = self.run_followup(first)
            W.return_value.run.assert_not_called()
            self.assertNotIn("followup", out)

    def test_off_switch(self):
        out, W, _ = self.run_followup(UNCLEAR, followup=False)
        W.return_value.run.assert_not_called()

    def test_no_budget_keeps_first_answer_and_says_why(self):
        out, W, _ = self.run_followup(UNCLEAR, max_calls=1)
        W.return_value.run.assert_not_called()
        self.assertEqual(out["answer"], "unclear")
        self.assertFalse(out["followup"]["ran"])
        self.assertIn("not run: not enough budget left", conclusion_view(out)["note"])

    def test_job_cap_counts_the_follow_up(self):
        h = harness(max_jobs=2)
        h.jobs_started = 2
        out = h._follow_up(object(), dict(UNCLEAR))
        h.bb.close()
        self.assertEqual(out["followup"]["reason"], "job cap of 2 reached")

    def test_failure_keeps_first_answer(self):
        h = harness()
        with mock.patch("mycelia.loop.Worker") as W, mock.patch("mycelia.loop.Critic"), \
                mock.patch("mycelia.loop.Concluder"):
            W.return_value.run.side_effect = RuntimeError("boom")
            out = h._follow_up(object(), dict(UNCLEAR))
        h.bb.close()
        self.assertEqual(out["answer"], "unclear")
        self.assertFalse(out["followup"]["ran"])

    def test_view_names_the_follow_up(self):
        c = {"answer": "supported", "status": "accepted", "reason": "",
             "followup": {"gap": "phase 3 result", "ran": True, "admitted": 2, "first_answer": "unclear"}}
        self.assertIn('Follow-up on "phase 3 result" ran (2 admitted); first answer was Unclear',
                      conclusion_view(c)["note"])

    def test_concluder_reads_decisive_gap(self):
        from mycelia.agents import Concluder
        self.assertIn("decisive_gap", __import__("mycelia.agents", fromlist=["CONCLUDE_SYSTEM"]).CONCLUDE_SYSTEM)
        self.assertTrue(hasattr(Concluder, "conclude"))


if __name__ == "__main__":
    unittest.main()
