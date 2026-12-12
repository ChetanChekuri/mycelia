"""A provider reply with no usage block must still count against --budget."""

import unittest
from unittest.mock import patch

from mycelia.config import Config
from mycelia.llm import Budget, ModelClient


def _cfg(**kw):
    cfg = Config(provider="openai", base_url="http://127.0.0.1:9/v1", api_key="k",
                 budget_usd=1.0, **kw)
    cfg.price_in_per_mtok = 1.0
    cfg.price_out_per_mtok = 2.0
    return cfg


class UsageEstimateTests(unittest.TestCase):
    def client(self, reply):
        cfg = _cfg()
        budget = Budget(cfg)
        c = ModelClient(cfg, budget)
        patcher = patch.object(ModelClient, "_post", return_value=reply)
        patcher.start()
        self.addCleanup(patcher.stop)
        return c, budget

    def test_missing_usage_is_estimated(self):
        c, budget = self.client({"choices": [{"message": {"content": "x" * 400}}]})
        comp = c.complete([{"role": "user", "content": "y" * 4000}])
        self.assertGreaterEqual(comp.tokens_in, 1000)
        self.assertEqual(comp.tokens_out, 100)
        self.assertEqual(budget.estimated, 1)
        self.assertGreater(budget.spent, 0)
        self.assertEqual(budget.snapshot()["estimated"], 1)

    def test_reported_usage_is_used_as_is(self):
        c, budget = self.client({"choices": [{"message": {"content": "ok"}}],
                                 "usage": {"prompt_tokens": 7, "completion_tokens": 3}})
        comp = c.complete([{"role": "user", "content": "hi"}])
        self.assertEqual((comp.tokens_in, comp.tokens_out), (7, 3))
        self.assertEqual(budget.estimated, 0)

    def test_restore_carries_estimated_count(self):
        budget = Budget(_cfg())
        budget.restore({"calls": 2, "estimated": 1})
        self.assertEqual(budget.estimated, 1)
        budget.restore({"calls": 2})      # logs written before this field existed
        self.assertEqual(budget.estimated, 0)


if __name__ == "__main__":
    unittest.main()
