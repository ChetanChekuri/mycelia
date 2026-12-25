"""Offline checks for the local ChatGPT sign-in and synthetic audit."""
import contextlib
import io
import json
import os
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import patch

from mycelia import cli, codex, sample
from mycelia.config import Config
from mycelia.llm import Budget, CallCancelled, Completion, ModelClient, ProviderFailure, ProviderTimeout, RunStop
from mycelia.loop import Harness


def transcript(answer):
    events = [
        {"type": "item.completed", "item": {"type": "agent_message", "text": answer}},
        {"type": "item.completed", "item": {"type": "agent_message", "phase": "commentary",
                                           "text": "ignore this"}},
        {"type": "turn.completed", "usage": {"input_tokens": 38, "output_tokens": 9}},
    ]
    return b"\n".join(json.dumps(event).encode() for event in events)


class CodexTest(unittest.TestCase):
    @patch.dict(os.environ, {"MYCELIA_MODEL": "other", "MYCELIA_API_KEY": "unrelated"})
    def test_subscription_defaults(self):
        cfg = Config.load(provider="codex")
        self.assertEqual((cfg.model_work, cfg.model_crit, cfg.model_plan), ("gpt-6-luna",) * 3)
        self.assertEqual(cfg.api_key, "")
        self.assertEqual(cfg.max_cycles, 1)
        self.assertEqual(Config.load(provider="codex", max_cycles=3).max_cycles, 3)

    @patch("mycelia.codex.subprocess.run")
    def test_login_checks_chatgpt_without_echoing_output(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, b"", b"Logged in using ChatGPT\n")
        codex.check_login()
        run.return_value = subprocess.CompletedProcess([], 0, b"Logged in using an API key: secret", b"")
        with self.assertRaises(ProviderFailure) as caught:
            codex.check_login()
        self.assertNotIn("secret", str(caught.exception))

    @patch.dict(os.environ, {"OPENAI_API_KEY": "ignore", "MYCELIA_API_KEY": "ignore"})
    @patch("mycelia.codex.subprocess.Popen")
    def test_input_is_private_and_high_effort(self, popen):
        proc = popen.return_value
        proc.returncode = 0
        body = transcript('{"tool":"read_index","args":{"id":42}}')
        proc.communicate.return_value = (body, None)
        response = codex.complete([{"role": "user", "content": "sample input"}],
                                  "gpt-6-luna", [{"name": "read_index"}], 5, threading.Event())
        args = popen.call_args.args[0]
        self.assertIn('model_reasoning_effort="high"', args)
        self.assertIn("--ephemeral", args)
        self.assertIn("read-only", args)
        self.assertNotIn("sample input", str(args))
        proc.communicate.assert_called_once()
        self.assertIn(b"sample input", proc.communicate.call_args.args[0])
        self.assertFalse({"MYCELIA_API_KEY", "OPENAI_API_KEY"} & popen.call_args.kwargs["env"].keys())
        self.assertTrue(popen.call_args.kwargs["start_new_session"])
        self.assertEqual(response.tool_calls[0].args, {"id": 42})
        self.assertEqual((response.tokens_in, response.tokens_out), (38, 9))

    def test_invalid_turns_do_not_leak_raw_output(self):
        for blob in (b"secret", b"[]", b'{"type":"turn.failed","message":"secret"}',
                     b'{"type":"item.completed","item":null}', transcript("secret").splitlines()[0],
                     transcript("secret").replace(b"38", b"null")):
            with self.assertRaises(ProviderFailure) as caught:
                codex._decode(blob, "model", [])
            self.assertNotIn("secret", str(caught.exception))

    def test_timeout_and_cancellation_reap_subprocess(self):
        for error in (CallCancelled, ProviderTimeout):
            stop = threading.Event()
            with patch("mycelia.codex.subprocess.Popen") as popen:
                proc = popen.return_value
                proc.poll.return_value = None
                if error is CallCancelled:
                    stop.set()
                with self.assertRaises(error):
                    codex.complete([], "model", [], 0, stop)
                proc.kill.assert_called_once()
                proc.communicate.assert_called_once_with(timeout=codex._REAP_TIMEOUT)

    def test_one_slow_request_is_retried_and_never_stops_the_run(self):
        cfg = Config.load(provider="codex")
        client = ModelClient(cfg, Budget(cfg))
        ok = Completion(text="{}", tokens_in=1, tokens_out=1, model="m")
        with patch("mycelia.codex.complete", side_effect=[ProviderTimeout("slow"), ok]):
            self.assertIs(client.complete([{"role": "user", "content": "x"}]), ok)
        with patch("mycelia.codex.complete", side_effect=ProviderTimeout("slow")) as call:
            with self.assertRaises(ProviderTimeout) as err:
                client.complete([{"role": "user", "content": "x"}], retries=1)
        self.assertEqual(call.call_count, 2)
        self.assertNotIsInstance(err.exception, RunStop)  # fails the job, not the run

    def test_sample_only_accepts_fixed_documents(self):
        for args in (["--demo"], ["--provider", "mock"], ["--allow-code-exec"], ["custom"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                cli.main(["--sample", *args])

    @patch("mycelia.codex.check_login")
    def test_audit_sends_each_record_for_assessment_and_review(self, login):
        def respond(messages, model, tools, timeout, stop, effort="high"):
            self.assertEqual(effort, "high")
            self.assertEqual(model, "gpt-6-luna")
            self.assertFalse(tools)
            if messages[0]["content"] == sample.REVIEW:
                self.assertIn("test note", messages[1]["content"])
                answer = {"verdict": "defer", "confidence": .9, "reason": "no conclusion"}
            else:
                answer = {"facts": "test note"}
            return Completion(text=json.dumps(answer), tokens_in=3, tokens_out=1)

        with tempfile.TemporaryDirectory() as tmp, patch("mycelia.codex.complete", side_effect=respond) as send:
            cfg = Config.load(provider="codex", sample=True, run_dir=tmp)
            harness = Harness(sample.GOAL, cfg)
            harness.start()
            harness.join(5)
            self.assertFalse(harness.running)
            self.assertFalse(harness.failed, harness.stop_reason)
            login.assert_called_once()
            self.assertEqual(send.call_count, 6)
            self.assertEqual(harness.budget.tokens_in, 18)
            report = harness.report_path.read_text(encoding="utf-8")
            self.assertIn("Synthetic records", report)
            self.assertIn("ChatGPT plan", report)
            self.assertEqual(report.count("no conclusion"), 3)
            for _, _, excerpt in sample.RECORDS.values():
                prompts = [call.args[0][1]["content"] for call in send.call_args_list]
                self.assertEqual(sum(excerpt in prompt for prompt in prompts), 2)

    @patch("mycelia.cli.App")
    def test_empty_interactive_launch_offers_sample(self, app):
        app.return_value.run.return_value = 0
        with patch("sys.stdin.isatty", return_value=True), patch("sys.stdout") as output, \
                patch("builtins.input", return_value=""):
            output.isatty.return_value = True
            self.assertEqual(cli.main([]), 0)
        goal, cfg, _ = app.call_args.args
        self.assertEqual(goal, sample.GOAL)
        self.assertTrue(cfg.sample and app.call_args.kwargs["step"])
        self.assertEqual((cfg.provider, cfg.model_work), ("codex", "gpt-6-luna"))

    @patch("mycelia.cli.App")
    def test_empty_pipe_does_not_trigger_sample(self, app):
        with patch("sys.stdin", io.StringIO("\n")), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main([]), 1)
        app.assert_not_called()
