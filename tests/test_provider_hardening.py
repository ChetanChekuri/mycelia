"""Offline hardening tests for the local CLI transports and model listing."""

import io
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch

from mycelia import claude_code, codex, codex_models, model_catalog
from mycelia.llm import CallCancelled, ProviderFailure, ProviderTimeout


def codex_transcript(answer="{}"):
    events = [
        {"type": "item.completed", "item": {"type": "agent_message", "text": answer}},
        {"type": "turn.completed", "usage": {"input_tokens": 3, "output_tokens": 2}},
    ]
    return b"\n".join(json.dumps(e).encode() for e in events)


def claude_answer(text="{}"):
    return json.dumps({"type": "result", "is_error": False, "result": text,
                       "usage": {"input_tokens": 1, "output_tokens": 1}}).encode()


class LoginAndEnvironment(unittest.TestCase):
    def test_codex_login_uses_allowlist_and_rejects_nonzero_exit(self):
        env = {"PATH": "/bin", "HOME": "/tmp", "CODEX_HOME": "relative/codex-home",
               "OPENAI_API_KEY": "sk-secret", "MYCELIA_API_KEY": "secret",
               "AWS_SECRET_ACCESS_KEY": "secret2"}
        with patch.dict(os.environ, env, clear=True), \
             patch("mycelia.codex.subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess([], 0, b"", b"Logged in using ChatGPT\n")
            codex.check_login()
            passed = run.call_args.kwargs["env"]
            self.assertEqual(passed["CODEX_HOME"], os.path.abspath("relative/codex-home"))
            self.assertNotIn("OPENAI_API_KEY", passed)
            self.assertNotIn("MYCELIA_API_KEY", passed)
            self.assertNotIn("AWS_SECRET_ACCESS_KEY", passed)
            self.assertIs(run.call_args.kwargs["stdin"], subprocess.DEVNULL)
            run.return_value = subprocess.CompletedProcess([], 1, b"Logged in using ChatGPT", b"")
            with self.assertRaises(ProviderFailure):
                codex.check_login()

    def test_claude_login_uses_allowlist_and_requires_exit_zero_and_bool(self):
        env = {"PATH": "/bin", "HOME": "/tmp", "CLAUDE_CONFIG_DIR": "relative/claude-home",
               "ANTHROPIC_API_KEY": "sk-ant-secret", "OPENAI_API_KEY": "secret"}
        good = json.dumps({"loggedIn": True, "authMethod": "claude.ai"}).encode()
        with patch.dict(os.environ, env, clear=True), \
             patch("mycelia.claude_code.subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess([], 0, good, b"")
            claude_code.check_login()
            passed = run.call_args.kwargs["env"]
            self.assertEqual(passed["CLAUDE_CONFIG_DIR"], os.path.abspath("relative/claude-home"))
            self.assertNotIn("ANTHROPIC_API_KEY", passed)
            self.assertNotIn("OPENAI_API_KEY", passed)
            for code, body in ((1, good),
                               (0, b'{"loggedIn": "true", "authMethod": "claude.ai"}'),
                               (0, b'{"loggedIn": true, "authMethod": "apiKey"}'),
                               (0, b"not json sk-ant-secret")):
                run.return_value = subprocess.CompletedProcess([], code, body, b"")
                with self.assertRaises(ProviderFailure) as caught:
                    claude_code.check_login()
                self.assertNotIn("secret", str(caught.exception))

    def test_relative_config_dirs_are_resolved_for_temp_cwd_children(self):
        env = {"CODEX_HOME": "rel/codex", "CLAUDE_CONFIG_DIR": "rel/claude", "SECRET": "x"}
        with patch.dict(os.environ, env, clear=True):
            self.assertEqual(codex._environment()["CODEX_HOME"], os.path.abspath("rel/codex"))
            self.assertEqual(claude_code._environment()["CLAUDE_CONFIG_DIR"],
                             os.path.abspath("rel/claude"))
            self.assertNotIn("SECRET", codex._environment())
            self.assertNotIn("SECRET", claude_code._environment())


class TimeoutAndCleanup(unittest.TestCase):
    def test_claude_timeout_is_retryable_not_a_run_stop(self):
        for stop, expected in ((threading.Event(), ProviderTimeout),):
            with patch("mycelia.claude_code.subprocess.Popen") as popen:
                proc = popen.return_value
                proc.poll.return_value = None
                proc.pid = None
                with self.assertRaises(expected) as caught:
                    claude_code.complete([], "claude-opus-5-5", [], 0, stop)
                self.assertNotIsInstance(caught.exception, ProviderFailure)
                proc.kill.assert_called_once()
                proc.communicate.assert_called_once_with(timeout=claude_code._REAP_TIMEOUT)

    def test_claude_cancellation_and_io_errors_are_cleanly_typed(self):
        stop = threading.Event()
        stop.set()
        with patch("mycelia.claude_code.subprocess.Popen") as popen:
            proc = popen.return_value
            proc.poll.return_value = None
            proc.pid = None
            with self.assertRaises(CallCancelled):
                claude_code.complete([], "claude-opus-5-5", [], 5, stop)
            proc.kill.assert_called_once()
        with patch("mycelia.claude_code.subprocess.Popen") as popen:
            proc = popen.return_value
            proc.poll.return_value = 0
            proc.returncode = 1
            proc.communicate.side_effect = OSError("pipe failed sk-ant-secret")
            with self.assertRaises(ProviderFailure) as caught:
                claude_code.complete([], "claude-opus-5-5", [], 5, threading.Event())
            self.assertNotIn("secret", str(caught.exception))

    def test_active_timeout_kills_tree_and_joins_bounded(self):
        class BlockingProc:
            def __init__(self):
                self.pid = 4242
                self.killed = threading.Event()

            def poll(self):
                return None

            def kill(self):
                self.killed.set()

            def wait(self, timeout=None):
                return 0

            def communicate(self, data=None, timeout=None):
                if data is not None and timeout is None:
                    self.killed.wait(2.0)
                    return b"", b""
                return b"", b""

        proc = BlockingProc()
        with patch("mycelia.claude_code.subprocess.Popen", return_value=proc), \
             patch.object(claude_code.os, "getpgid", return_value=4242), \
             patch.object(claude_code.os, "killpg",
                          side_effect=lambda pid, sig: proc.killed.set()) as killpg:
            start = time.monotonic()
            with self.assertRaises(ProviderTimeout):
                claude_code.complete([], "claude-opus-5-5", [], 0.05, threading.Event())
            elapsed = time.monotonic() - start
        self.assertLess(elapsed, 2.0)
        killpg.assert_called_once_with(4242, signal.SIGKILL)
        self.assertTrue(proc.killed.is_set())

    @unittest.skipUnless(os.name == "posix", "POSIX process groups")
    def test_posix_kill_tree_uses_killpg(self):
        proc = MagicMock()
        proc.poll.return_value = None
        proc.pid = 4242
        with patch.object(codex.os, "getpgid", return_value=4242) as getpgid, \
             patch.object(codex.os, "killpg") as killpg:
            codex._kill_tree(proc)
        getpgid.assert_called_once_with(4242)
        killpg.assert_called_once_with(4242, signal.SIGKILL)
        proc.kill.assert_called_once()

    @unittest.skipUnless(os.name == "posix", "POSIX process groups")
    def test_posix_never_kills_parent_group_for_non_leader(self):
        proc = MagicMock()
        proc.poll.return_value = None
        proc.pid = 4242
        with patch.object(codex.os, "getpgid", return_value=999) as getpgid, \
             patch.object(codex.os, "killpg") as killpg:
            codex._kill_tree(proc)
        getpgid.assert_called_once_with(4242)
        killpg.assert_not_called()
        proc.kill.assert_called_once()

    def test_windows_kill_tree_uses_taskkill_with_allowlisted_env(self):
        proc = MagicMock()
        proc.poll.return_value = None
        proc.pid = 4242
        env = {"PATH": "x", "SECRET_TOKEN": "sk-secret"}
        with patch.object(codex.os, "name", "nt"), \
             patch.dict(os.environ, env, clear=True), \
             patch.object(codex.subprocess, "run") as run:
            codex._kill_tree(proc)
        args = run.call_args.args[0]
        self.assertEqual(args[:4], ["taskkill", "/F", "/T", "/PID"])
        self.assertEqual(args[4], "4242")
        self.assertNotIn("SECRET_TOKEN", run.call_args.kwargs["env"])
        self.assertNotIn("sk-secret", str(run.call_args.kwargs))

    def test_windows_spawn_keeps_process_group_flag(self):
        with patch.object(codex.os, "name", "nt"), \
             patch("mycelia.codex.subprocess.Popen") as popen:
            codex._spawn([r"C:\npm\codex.cmd", "exec"], "/tmp", {"PATH": "x"})
        self.assertEqual(popen.call_args.kwargs["creationflags"],
                         getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))


    @unittest.skipUnless(os.name == "posix", "POSIX process groups")
    def test_helper_that_outlives_its_leader_is_killed(self):
        """The codex launcher can exit while a helper keeps the output pipe open."""
        script = ("import subprocess,sys\n"
                  "p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'])\n"
                  "open(sys.argv[1],'w',encoding='utf-8').write(str(p.pid))\n")
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp, "pid")
            proc = codex._spawn([sys.executable, "-c", script, str(note)], tmp, dict(os.environ))
            with self.assertRaises(ProviderTimeout):
                codex._run_process(proc, b"", 2, threading.Event(), "cancel", "timeout", "failed")
            helper = int(note.read_text(encoding="utf-8"))
            for _ in range(50):
                try:
                    os.kill(helper, 0)
                except ProcessLookupError:
                    break
                time.sleep(0.1)
            else:
                os.kill(helper, signal.SIGKILL)
                self.fail("the helper survived the timeout")
        self.assertNotIn(proc, codex._live)

    def test_running_children_are_killed_when_mycelia_exits(self):
        proc = MagicMock()
        proc.poll.return_value = None
        proc.pid = None
        codex._live.add(proc)
        self.addCleanup(codex._live.discard, proc)
        codex._kill_live()
        proc.kill.assert_called_once()


class PartialStdin(unittest.TestCase):
    def test_complete_sends_whole_body_in_one_call(self):
        for module, model, response, kwargs in (
                (codex, "gpt-6-luna", codex_transcript(), {}),
                (claude_code, "claude-opus-5-5", claude_answer(), {"effort": ""})):
            proc = MagicMock()
            proc.returncode = 0
            proc.poll.return_value = 0
            proc.communicate.return_value = (response, b"")
            with patch(f"mycelia.{module.__name__.split('.')[-1]}.subprocess.Popen",
                       return_value=proc):
                module.complete([{"role": "user", "content": "payload"}], model, None, 5,
                                threading.Event(), **kwargs)
            proc.communicate.assert_called_once()
            sent = proc.communicate.call_args.args[0]
            self.assertIsInstance(sent, bytes)
            self.assertIn(b"payload", sent)

    @unittest.skipUnless(os.name == "posix", "POSIX short subprocess test")
    def test_large_prompt_is_fully_delivered_to_a_slow_reader(self):
        script = ("import sys,time\n"
                  "time.sleep(0.3)\n"
                  "data=sys.stdin.buffer.read()\n"
                  "sys.stdout.write(str(len(data)))\n"
                  "sys.stdout.flush()\n")
        data = b"x" * 200000
        for module in (codex, claude_code):
            proc = subprocess.Popen([sys.executable, "-c", script],
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    start_new_session=True)
            try:
                out, _ = module._run_process(
                    proc, data, 5, threading.Event(), "cancel", "timeout", "failed")
                self.assertEqual(out, b"200000")
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=2)


class DecodeValidation(unittest.TestCase):
    def test_codex_usage_bounds_and_sanitized_errors(self):
        blob = codex_transcript()
        for old, new in ((b'"input_tokens": 3', b'"input_tokens": -1'),
                         (b'"input_tokens": 3', b'"input_tokens": true'),
                         (b'"input_tokens": 3', b'"input_tokens": 1.5'),
                         (b'"output_tokens": 2', b'"output_tokens": 99999999999999')):
            with self.assertRaises(ProviderFailure) as caught:
                codex._decode(blob.replace(old, new), "model", [])
            self.assertNotIn("99999", str(caught.exception))
            self.assertIn("usage", str(caught.exception))

    def test_claude_malformed_responses_and_usage(self):
        bad = [
            b"", b"not json sk-ant-secret", b"[]",
            b'{"result":"ok","is_error":"yes"}',
            b'{"result":"ok","is_error":false,"usage":[]}',
            b'{"result":"ok","is_error":false,"usage":{"input_tokens":"7"}}',
            b'{"result":"ok","is_error":false,"usage":{"output_tokens":-1}}',
            b'{"result":"ok","is_error":false,"usage":{"output_tokens":true}}',
            b'{"result":"ok","is_error":false,"usage":{"output_tokens":1.5}}',
            b'{"result":"ok","is_error":false,"usage":{"output_tokens":99999999999999}}',
        ]
        for blob in bad:
            with self.assertRaises(ProviderFailure) as caught:
                claude_code._decode(blob, "claude-opus-5-5", [])
            self.assertNotIn("secret", str(caught.exception))
            self.assertNotIn("99999", str(caught.exception))

    def test_claude_error_message_is_bounded_and_redacts_tokens(self):
        blob = json.dumps({"type": "result", "is_error": True,
                           "result": "Usage limit reached sk-ant-secret-token " + "x" * 500}).encode()
        with self.assertRaises(ProviderFailure) as caught:
            claude_code._decode(blob, "claude-opus-5-5", [])
        message = str(caught.exception)
        self.assertIn("Usage limit reached", message)
        self.assertNotIn("sk-ant-secret-token", message)
        self.assertLessEqual(len(message), 220)

    def test_claude_error_message_hides_the_account_address(self):
        blob = json.dumps({"is_error": True, "result": "Limit reached for person@example.com today"}).encode()
        with self.assertRaises(ProviderFailure) as caught:
            claude_code._decode(blob, "claude-opus-5-5", [])
        self.assertNotIn("person", str(caught.exception))
        self.assertIn("Limit reached", str(caught.exception))

    def test_claude_valid_usage_absent_fields(self):
        blob = json.dumps({"result": "{}", "usage": {"input_tokens": None,
                                                     "output_tokens": 2}}).encode()
        comp = claude_code._decode(blob, "claude-opus-5-5", [])
        self.assertEqual((comp.tokens_in, comp.tokens_out), (0, 2))


class ModelValidation(unittest.TestCase):
    def test_transports_reject_malformed_model_and_effort_before_spawn(self):
        with patch("mycelia.claude_code.subprocess.Popen") as popen:
            for model, effort in (("bad model;secret", ""), ("claude-opus-5-5", "ultra")):
                with self.assertRaises(ProviderFailure) as caught:
                    claude_code.complete([], model, [], 5, threading.Event(), effort)
                self.assertNotIn("secret", str(caught.exception))
            popen.assert_not_called()
        with patch("mycelia.codex.subprocess.Popen") as popen:
            for model, effort in (("bad model", "high"), ("gpt-6-luna", "minimal")):
                with self.assertRaises(ProviderFailure):
                    codex.complete([], model, [], 5, threading.Event(), effort)
            popen.assert_not_called()

    def test_claude_efforts_share_one_source_with_catalog(self):
        self.assertEqual(claude_code.EFFORTS, model_catalog.ANTHROPIC_EFFORTS)
        rows, problem = model_catalog.list_models("claude")
        self.assertEqual(problem, "")
        for row in rows:
            self.assertEqual(tuple(row["efforts"]), claude_code.EFFORTS)
            self.assertTrue(claude_code._valid_model_id(row["id"]))
        for row in codex_models.available() or []:
            self.assertIn(row["default_effort"], row["efforts"])

    def test_codex_models_parses_malformed_cache_safely(self):
        cache = {"models": [
            "junk", {"slug": 42}, {"slug": "bad id; secret"},
            {"slug": "dup"}, {"slug": "dup"},
            {"slug": "gpt-ok", "display_name": {"bad": "secret"}, "description": ["x"],
             "supported_reasoning_levels": 7, "default_reasoning_level": {"x": 1}},
            {"slug": "hidden", "visibility": "hide",
             "supported_reasoning_levels": [{"effort": "low"}, {"effort": ["x"]}],
             "upgrade": {"retirement_at": 123}},
        ]}
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "models_cache.json").write_text(json.dumps(cache), encoding="utf-8")
            with patch.dict(os.environ, {"CODEX_HOME": tmp}):
                rows = codex_models.available()
        ids = [r["id"] for r in rows]
        self.assertEqual(ids, ["dup", "gpt-ok", "hidden"])
        by_id = {r["id"]: r for r in rows}
        self.assertEqual(by_id["gpt-ok"]["name"], "gpt-ok")
        self.assertEqual(by_id["gpt-ok"]["about"], "")
        self.assertEqual(by_id["gpt-ok"]["default_effort"], "high")
        self.assertEqual(by_id["hidden"]["default_effort"], "low")
        self.assertEqual(by_id["hidden"]["note"], "not in Codex's menu")
        self.assertNotIn("secret", json.dumps(rows))

    def test_codex_models_rejects_malformed_layout_and_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            for content in ("not json", "[]", '{"models": 7}'):
                Path(tmp, "models_cache.json").write_text(content, encoding="utf-8")
                with patch.dict(os.environ, {"CODEX_HOME": tmp}):
                    self.assertEqual(codex_models.available(), [])
            Path(tmp, "models_cache.json").write_text(json.dumps(
                {"models": [{"slug": "gpt-6-luna", "supported_reasoning_levels": []}]}),
                encoding="utf-8")
            with patch.dict(os.environ, {"CODEX_HOME": tmp}):
                self.assertIn("not a valid", codex_models.check("bad id; secret", "high"))
                self.assertEqual(codex_models.check("gpt-6-luna", "high"), "")


class CatalogHardening(unittest.TestCase):
    def setUp(self):
        model_catalog._cache.clear()

    def call(self, provider, payload, base="", key="k"):
        if isinstance(payload, bytes):
            opener = lambda req, timeout=None: io.BytesIO(payload)
        else:
            opener = lambda req, timeout=None: io.BytesIO(json.dumps(payload).encode())
        with patch("urllib.request.urlopen", side_effect=opener) as open_:
            rows, problem = model_catalog.list_models(provider, base, key)
        return rows, problem, open_

    def test_malformed_anthropic_200_lists_return_clear_error(self):
        cases = [
            [], {"data": "oops"}, {"data": 5}, {"data": [None, {"id": 3}]},
            {"data": [], "has_more": True, "last_id": {"secret": "x"}},
            {"data": [], "has_more": "yes"}, {"data": [], "has_more": True, "last_id": ""},
            b"<html>sk-ant-secret</html>",
        ]
        for payload in cases:
            rows, problem, _ = self.call("anthropic", payload)
            self.assertEqual(rows, [])
            self.assertIn("invalid model list", problem)
            self.assertNotIn("secret", problem)
            model_catalog._cache.clear()

    def test_malformed_openai_entries_are_skipped(self):
        rows, problem, _ = self.call("openai", {"data": [
            {"id": "good-model", "name": {"bad": "secret"}},
            {"id": "bad id;secret"}, {"id": 42}, None, {"id": "good-model"},
            {"id": "other", "name": "Other\x00name"}]})
        self.assertEqual(problem, "")
        self.assertEqual([r["id"] for r in rows], ["good-model", "other"])
        self.assertEqual(rows[0]["name"], "good-model")
        self.assertEqual(rows[1]["name"], "Other name")
        model_catalog._cache.clear()
        rows, problem, _ = self.call("openai", {"data": {"id": "secret"}})
        self.assertEqual(rows, [])
        self.assertIn("invalid model list", problem)
        self.assertNotIn("secret", problem)

    def test_base_url_must_be_https_except_localhost(self):
        calls = []

        def opener(req, timeout=None):
            calls.append(req)
            return io.BytesIO(b'{"data": []}')

        with patch("urllib.request.urlopen", side_effect=opener) as open_:
            rows, problem = model_catalog.list_models("openai", "http://example.com/v1", "k")
            self.assertEqual(rows, [])
            self.assertIn("https", problem)
            self.assertEqual(open_.call_count, 0)
            rows, problem = model_catalog.list_models("openai", "https://u:p@example.com/v1", "k")
            self.assertEqual(rows, [])
            self.assertIn("credentials", problem)
            self.assertNotIn("p@", problem)
            self.assertEqual(open_.call_count, 0)
            rows, problem = model_catalog.list_models("ollama", "http://localhost:11434/v1", "")
            self.assertEqual(problem, "ollama returned no models")
            self.assertEqual(len(calls), 1)
            self.assertTrue(calls[0].full_url.startswith("http://localhost:11434/v1"))

    def test_key_is_not_forwarded_on_redirect_and_keyless_lan_is_allowed(self):
        sent = []

        def opener(req, timeout=None):
            sent.append(req)
            return io.BytesIO(b'{"data": [{"id": "m"}]}')

        with patch("urllib.request.urlopen", side_effect=opener):
            for provider, header in (("openai", "Authorization"), ("anthropic", "X-api-key")):
                model_catalog.list_models(provider, "https://example.com/v1", "k")
                self.assertTrue(sent[-1].has_header(header))
                self.assertNotIn(header, sent[-1].headers)      # only these are copied to a redirect
            rows, problem = model_catalog.list_models("ollama", "http://192.168.1.5:11434/v1", "")
        self.assertEqual(([r["id"] for r in rows], problem), (["m"], ""))

    def test_connection_errors_do_not_echo_secrets_or_url_credentials(self):
        err = urllib.error.URLError("failed https://user:sk-secret@host/v1")
        with patch("urllib.request.urlopen", side_effect=err):
            rows, problem = model_catalog.list_models("openai", "https://example.com/v1", "k")
        self.assertEqual(rows, [])
        self.assertNotIn("secret", problem)
        self.assertNotIn("user", problem)


if __name__ == "__main__":
    unittest.main()
