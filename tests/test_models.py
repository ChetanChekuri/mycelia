"""Choosing ChatGPT models and effort, at start and during a run."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mycelia import codex_models
from mycelia.config import Config
from mycelia.loop import Harness, describe_models

CACHE = {"models": [
    {"slug": "gpt-6-luna", "display_name": "GPT-6-Luna", "visibility": "list",
     "default_reasoning_level": "medium",
     "supported_reasoning_levels": [{"effort": e} for e in ("low", "medium", "high", "xhigh", "max")]},
    {"slug": "gpt-6-sol", "display_name": "GPT-6-Sol", "visibility": "list",
     "supported_reasoning_levels": [{"effort": e} for e in ("low", "medium", "high", "ultra")]},
    {"slug": "hidden-one", "visibility": "hide", "supported_reasoning_levels": [{"effort": "low"}]},
]}


class CodexHome(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        Path(self.tmp.name, "models_cache.json").write_text(json.dumps(CACHE), encoding="utf-8")
        self.env = patch.dict(os.environ, {"CODEX_HOME": self.tmp.name})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()


class Catalog(CodexHome):
    def test_reads_every_model_and_effort(self):
        models = {m["id"]: m for m in codex_models.available()}
        self.assertEqual(models["gpt-6-sol"]["efforts"], ["low", "medium", "high", "ultra"])
        self.assertEqual(models["hidden-one"]["note"], "not in Codex's menu")
        self.assertEqual(models["gpt-6-luna"]["name"], "GPT-6-Luna")
        self.assertFalse(models["hidden-one"]["listed"])

    def test_check(self):
        self.assertEqual(codex_models.check("gpt-6-luna", "max"), "")
        self.assertIn("not offered", codex_models.check("gpt-9", "high"))
        self.assertIn("supports effort", codex_models.check("gpt-6-sol", "max"))
        self.assertIn("supports effort", codex_models.check("gpt-6-luna", "ultra"))
        self.assertEqual(codex_models.check("gpt-6-sol", "ultra"), "")
        self.assertEqual(codex_models.check("hidden-one", "low"), "")
        self.assertIn("unknown effort", codex_models.check("gpt-6-luna", "minimal"))

    def test_missing_cache_accepts_any_model(self):
        with patch.dict(os.environ, {"CODEX_HOME": self.tmp.name + "/nope"}):
            self.assertEqual(codex_models.available(), [])
            self.assertEqual(codex_models.check("anything", "high"), "")

    def test_config_validates_at_start(self):
        cfg = Config.load(provider="codex", model_work="gpt-6-sol", model_plan="gpt-6-sol",
                          model_crit="gpt-6-sol", effort="low")
        self.assertEqual((cfg.model_work, cfg.effort), ("gpt-6-sol", "low"))
        with self.assertRaises(SystemExit):
            Config.load(provider="codex", effort="max", model_work="gpt-6-sol")

    def test_effort_reaches_codex_and_timeout_grows(self):
        from mycelia.llm import Budget, Completion, ModelClient
        cfg = Config.load(provider="codex", effort="xhigh")
        seen = {}

        def fake(messages, model, tools, timeout, stop, effort="high"):
            seen.update(model=model, timeout=timeout, effort=effort)
            return Completion(text="{}", tokens_in=1, tokens_out=1, model=model)
        with patch("mycelia.codex.complete", side_effect=fake):
            ModelClient(cfg, Budget(cfg)).complete([{"role": "user", "content": "x"}])
        self.assertEqual(seen, {"model": "gpt-6-luna", "timeout": 420, "effort": "xhigh"})


class SetModel(CodexHome):
    def harness(self, provider="codex"):
        cfg = Config.load(provider=provider, run_dir=Path(self.tmp.name) / "runs")
        return Harness("goal", cfg)

    def test_switch_all_one_role_and_effort(self):
        h = self.harness()
        try:
            self.assertEqual(h.set_model(model="gpt-6-sol"), "gpt-6-sol · high effort")
            h.set_model(model="gpt-6-luna", role="critic")
            self.assertEqual((h.cfg.model_plan, h.cfg.model_crit), ("gpt-6-sol", "gpt-6-luna"))
            self.assertIn("critic gpt-6-luna", describe_models(h.cfg))
            h.set_model(effort="low")
            self.assertEqual(h.cfg.effort, "low")
            events = (h.run_dir / "events.jsonl").read_text(encoding="utf-8")
            self.assertEqual(events.count('"kind": "model_change"'), 3)
        finally:
            h.bb.close()

    def test_rejections_leave_settings_unchanged(self):
        h = self.harness()
        try:
            for kw in ({"model": "gpt-6-sol", "effort": "max"}, {"model": "gpt-9"},
                       {"model": "bad id;rm"}, {"effort": "ultra"}, {"effort": "minimal"}, {"model": "gpt-6-sol", "role": "boss"}):
                with self.assertRaises(ValueError):
                    h.set_model(**kw)
            self.assertEqual((h.cfg.model_work, h.cfg.effort), ("gpt-6-luna", "high"))
        finally:
            h.bb.close()

    def test_effort_is_chatgpt_only(self):
        h = self.harness("mock")
        try:
            with self.assertRaises(ValueError):
                h.set_model(effort="low")
            self.assertEqual(h.set_model(model="other-mock"), "other-mock")
        finally:
            h.bb.close()


class WebStart(CodexHome):
    def test_codex_provider_lists_models(self):
        from mycelia import webui
        codex = next(p for p in webui.providers() if p["name"] == "codex")
        self.assertEqual([m["id"] for m in codex["models"]], ["gpt-6-luna", "gpt-6-sol", "hidden-one"])
        self.assertEqual(codex["default_effort"], "high")

    def test_bad_model_or_effort_is_refused_before_starting(self):
        from mycelia import webui
        s = webui.RunSession(Path(self.tmp.name) / "runs")
        for body in ({"model": "gpt-6-sol", "effort": "max"}, {"model": "x;y"}):
            with self.assertRaises(ValueError):
                s.start({"mode": "live", "provider": "codex", "goal": "g", **body})
        self.assertIsNone(s.harness)


if __name__ == "__main__":
    unittest.main()
