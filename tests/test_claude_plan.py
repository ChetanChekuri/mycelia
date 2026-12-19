"""Claude plan provider and per-provider model lists. No network, no real CLI."""

import io
import json
import os
import threading
import unittest
from unittest.mock import patch

from mycelia import claude_code, model_catalog
from mycelia.config import Config
from mycelia.llm import Budget, ModelClient, ProviderFailure


class FakeProc:
    def __init__(self, out, code=0):
        self.out, self.returncode = out, code
        self.seen = None

    def communicate(self, data=None, timeout=None):
        if data is not None:
            self.seen = data
        return self.out, b""

    def poll(self):
        return self.returncode

    def kill(self):
        pass


def answer(text, error=False):
    return json.dumps({"type": "result", "is_error": error, "result": text,
                       "usage": {"input_tokens": 7, "cache_read_input_tokens": 3, "output_tokens": 2}}).encode()


class ClaudeCode(unittest.TestCase):
    def run_call(self, out, effort="", env=None):
        procs = []

        def popen(args, **kw):
            procs.append((args, kw))
            return FakeProc(out)
        with patch.dict(os.environ, env or {}), patch("subprocess.Popen", side_effect=popen):
            comp = claude_code.complete([{"role": "user", "content": "q"}], "claude-opus-5-5", None, 30,
                                        threading.Event(), effort)
        return comp, procs[0]

    def test_locked_down_call_and_usage(self):
        comp, (args, kw) = self.run_call(answer('{"ok": true}'), effort="max")
        self.assertEqual(comp.text, '{"ok": true}')
        self.assertEqual((comp.tokens_in, comp.tokens_out), (10, 2))
        for flag in ("-p", "--no-session-persistence", "--strict-mcp-config"):
            self.assertIn(flag, args)
        self.assertEqual(args[args.index("--tools") + 1], "")
        self.assertEqual(args[args.index("--setting-sources") + 1], "")
        self.assertEqual(args[args.index("--effort") + 1], "max")

    def test_api_keys_never_reach_claude_code(self):
        _, (args, kw) = self.run_call(answer("{}"), env={"ANTHROPIC_API_KEY": "sk-ant-secret",
                                                          "OPENAI_API_KEY": "sk-secret"})
        self.assertNotIn("ANTHROPIC_API_KEY", kw["env"])
        self.assertNotIn("OPENAI_API_KEY", kw["env"])
        self.assertNotIn("sk-ant-secret", " ".join(args))

    def test_claude_error_is_reported(self):
        with self.assertRaisesRegex(ProviderFailure, "usage credits"):
            self.run_call(answer("Fable 5.2 requires usage credits.", error=True))

    def test_login_must_be_claude_account(self):
        class R:
            def __init__(self, d): self.stdout, self.stderr, self.returncode = json.dumps(d).encode(), b"", 0
        with patch("subprocess.run", return_value=R({"loggedIn": True, "authMethod": "claude.ai"})):
            claude_code.check_login()
        for bad in ({"loggedIn": False}, {"loggedIn": True, "authMethod": "apiKey"}):
            with patch("subprocess.run", return_value=R(bad)), self.assertRaises(ProviderFailure):
                claude_code.check_login()

    def test_config_and_client(self):
        cfg = Config.load(provider="claude", effort="high")
        self.assertEqual((cfg.model_work, cfg.max_cycles, cfg.api_key), ("claude-opus-5-5", 1, ""))
        with self.assertRaises(SystemExit):
            Config.load(provider="claude", effort="ultra")
        seen = {}

        def fake(messages, model, tools, timeout, stop, effort=""):
            seen.update(model=model, effort=effort)
            from mycelia.llm import Completion
            return Completion(text="{}", tokens_in=1, tokens_out=1, model=model)
        with patch("mycelia.claude_code.complete", side_effect=fake):
            budget = Budget(cfg)
            ModelClient(cfg, budget).complete([{"role": "user", "content": "x"}])
        self.assertEqual(seen, {"model": "claude-opus-5-5", "effort": "high"})
        self.assertEqual(budget.snapshot()["plan"], "Claude plan")


class Catalog(unittest.TestCase):
    def setUp(self):
        model_catalog._cache.clear()

    def fake_open(self, pages):
        calls = []

        def opener(req, timeout=None):
            calls.append(req)
            return io.BytesIO(json.dumps(pages[len(calls) - 1]).encode())
        return opener, calls

    def test_openai_compatible_list(self):
        opener, calls = self.fake_open([{"data": [{"id": "b-model"}, {"id": "a-model", "name": "A"}]}])
        with patch("urllib.request.urlopen", side_effect=opener):
            rows, problem = model_catalog.list_models("openrouter", "", "k")
        self.assertEqual(problem, "")
        self.assertEqual([r["id"] for r in rows], ["a-model", "b-model"])
        self.assertEqual(rows[0]["efforts"], ["low", "medium", "high"])
        self.assertEqual(calls[0].full_url, "https://openrouter.ai/api/v1/models")

    def test_anthropic_pages(self):
        opener, calls = self.fake_open([
            {"data": [{"id": "claude-a", "display_name": "A"}], "has_more": True, "last_id": "claude-a"},
            {"data": [{"id": "claude-b"}], "has_more": False}])
        with patch("urllib.request.urlopen", side_effect=opener):
            rows, _ = model_catalog.list_models("anthropic", "", "k")
        self.assertEqual([r["id"] for r in rows], ["claude-a", "claude-b"])
        self.assertIn("after_id=claude-a", calls[1].full_url)

    def test_failures_name_no_key(self):
        import urllib.error
        err = urllib.error.HTTPError("https://api.openai.com/v1/models", 401, "no", {}, None)
        with patch("urllib.request.urlopen", side_effect=err):
            rows, problem = model_catalog.list_models("openai", "", "sk-secret-value")
        self.assertEqual(rows, [])
        self.assertIn("HTTP 401", problem)
        self.assertNotIn("sk-secret", problem)
        self.assertIn("OPENAI_API_KEY", model_catalog.list_models("openai", "", "")[1])

    def test_claude_and_effort_rules(self):
        rows, _ = model_catalog.list_models("claude")
        self.assertEqual(rows[0]["id"], "claude-opus-5-5")
        self.assertEqual(model_catalog.check_effort("anthropic", "xhigh"), "")
        self.assertIn("one of", model_catalog.check_effort("openai", "max"))
        self.assertIn("no effort", model_catalog.check_effort("mock", "low"))


class ApiEffort(unittest.TestCase):
    def test_effort_sent_then_dropped_when_refused(self):
        import urllib.error
        with patch.dict(os.environ, {"OPENAI_API_KEY": "k"}):
            cfg = Config.load(provider="openai", effort="high")
        bodies = []

        def opener(req, timeout=None):
            body = json.loads(req.data)
            bodies.append(body)
            if "reasoning_effort" in body:
                raise urllib.error.HTTPError(req.full_url, 400, "bad", {}, io.BytesIO(b""))
            return io.BytesIO(json.dumps({"choices": [{"message": {"content": "{}"}}],
                                          "usage": {"prompt_tokens": 1, "completion_tokens": 1}}).encode())
        client = ModelClient(cfg, Budget(cfg))
        with patch("urllib.request.urlopen", side_effect=opener):
            client.complete([{"role": "user", "content": "x"}])
            client.complete([{"role": "user", "content": "y"}])
        self.assertEqual([("reasoning_effort" in b) for b in bodies], [True, False, False])

    def test_anthropic_sends_effort_not_temperature(self):
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "k"}):
            cfg = Config.load(provider="anthropic", effort="xhigh")
        bodies = []

        def opener(req, timeout=None):
            bodies.append(json.loads(req.data))
            return io.BytesIO(json.dumps({"content": [{"type": "text", "text": "{}"}],
                                          "usage": {"input_tokens": 1, "output_tokens": 1}}).encode())
        with patch("urllib.request.urlopen", side_effect=opener):
            ModelClient(cfg, Budget(cfg)).complete([{"role": "user", "content": "x"}])
        self.assertEqual(bodies[0]["output_config"], {"effort": "xhigh"})
        self.assertNotIn("temperature", bodies[0])


if __name__ == "__main__":
    unittest.main()
