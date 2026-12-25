"""What the connections panel reports, and what it refuses to invent."""

import json
import os
import unittest
from unittest import mock

from mycelia import connections


class SnapshotTest(unittest.TestCase):
    def setUp(self):
        connections._cache = (0.0, [])

    def test_every_known_provider_appears_once(self):
        rows = connections.snapshot(probe=False, use_cache=False)
        keys = [r["key"] for r in rows]
        self.assertEqual(keys, list(connections.ORDER))
        self.assertEqual(len(keys), len(set(keys)))

    def test_no_network_or_process_without_a_probe(self):
        with mock.patch("subprocess.run", side_effect=AssertionError("ran a process")), \
             mock.patch("urllib.request.urlopen", side_effect=AssertionError("went online")):
            rows = connections.snapshot(probe=False, use_cache=False)
        self.assertTrue(rows)

    def test_a_snapshot_never_carries_a_key_or_an_address(self):
        env = {"OPENAI_API_KEY": "sk-secret-value", "DEEPSEEK_API_KEY": "dsk-secret-value"}
        with mock.patch.dict(os.environ, env, clear=False):
            rows = connections.snapshot(probe=False, use_cache=False)
        blob = json.dumps(rows)
        self.assertNotIn("sk-secret-value", blob)
        self.assertNotIn("dsk-secret-value", blob)
        self.assertNotIn("@", blob)

    def test_a_missing_key_is_reported_with_the_variable_to_set(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            row = connections._api("groq", probe=False)
        self.assertEqual(row.state, connections.SETUP)
        self.assertIn("GROQ_API_KEY", row.detail)

    def test_a_key_that_is_set_reads_as_ready(self):
        with mock.patch.dict(os.environ, {"GROQ_API_KEY": "x"}, clear=False):
            row = connections._api("groq", probe=False)
        self.assertEqual(row.state, connections.READY)

    def test_a_plan_says_plainly_that_the_remaining_usage_is_unknown(self):
        """The panel must never imply a quota that no provider publishes."""
        status = json.dumps({"loggedIn": True, "authMethod": "claude.ai",
                             "planTier": "pro", "email": "person@example.com"})
        done = mock.Mock(returncode=0, stdout=status.encode(), stderr=b"")
        with mock.patch("shutil.which", return_value="/bin/claude"), \
             mock.patch("subprocess.run", return_value=done):
            row = connections._claude()
        self.assertEqual(row.state, connections.READY)
        self.assertIn("Pro", row.detail)
        self.assertIn("does not report", row.limits)
        self.assertNotIn("person@example.com", json.dumps(connections.asdict(row)))

    def test_status_commands_do_not_receive_api_keys(self):
        done = mock.Mock(returncode=1, stdout=b"", stderr=b"")
        env = {"PATH": "/bin", "OPENAI_API_KEY": "sk-a", "ANTHROPIC_API_KEY": "sk-b", "MYCELIA_API_KEY": "c"}
        with mock.patch.dict(os.environ, env, clear=True), \
             mock.patch("shutil.which", return_value="/bin/cli"), \
             mock.patch("subprocess.run", return_value=done) as run:
            connections._claude()
            connections._codex()
        self.assertEqual(run.call_count, 2)
        for call in run.call_args_list:
            self.assertFalse([k for k in call.kwargs["env"] if "KEY" in k])

    def test_the_shared_key_is_never_sent_for_a_balance(self):
        """MYCELIA_API_KEY may be another company's key."""
        with mock.patch.dict(os.environ, {"MYCELIA_API_KEY": "shared"}, clear=True), \
             mock.patch("urllib.request.urlopen", side_effect=AssertionError("key left the computer")):
            for name in ("openrouter", "deepseek"):
                row = connections._api(name, probe=True)
                self.assertEqual(row.state, connections.READY)
                self.assertIn("not checked", row.limits)

    def test_the_balance_key_stays_off_redirects_and_odd_replies_are_harmless(self):
        for body in (b"[1]", b'{"data": "x", "balance_infos": {"a": 1}}', b"7"):
            res = mock.MagicMock()
            res.read.return_value = body
            res.__enter__.return_value = res
            with mock.patch("urllib.request.urlopen", return_value=res) as open_:
                for name in ("openrouter", "deepseek"):
                    self.assertIn("could not be read", connections._balance(name, "k"))
                    self.assertNotIn("Authorization", open_.call_args.args[0].headers)
                    self.assertTrue(open_.call_args.args[0].has_header("Authorization"))

    def test_a_signed_out_cli_asks_for_the_sign_in_command(self):
        done = mock.Mock(returncode=0, stdout=b"Not logged in", stderr=b"")
        with mock.patch("shutil.which", return_value="/bin/codex"), \
             mock.patch("subprocess.run", return_value=done):
            row = connections._codex()
        self.assertEqual(row.state, connections.SETUP)
        self.assertIn("codex login", row.detail)

    def test_a_cli_that_is_not_installed_is_not_called(self):
        with mock.patch("shutil.which", return_value=None), \
             mock.patch("subprocess.run", side_effect=AssertionError("ran a missing CLI")):
            self.assertEqual(connections._codex().state, connections.MISSING)
            self.assertEqual(connections._claude().state, connections.MISSING)

    def test_a_local_server_reports_no_limit(self):
        body = json.dumps({"models": [{"name": "qwen2.5:14b"}]}).encode()
        res = mock.MagicMock()
        res.read.return_value = body
        res.__enter__.return_value = res
        with mock.patch("urllib.request.urlopen", return_value=res):
            row = connections._ollama(True)
        self.assertEqual(row.state, connections.READY)
        self.assertIn("no usage limit", row.limits)

    def test_the_summary_names_the_plans_that_are_ready(self):
        rows = [{"key": "claude", "label": "Claude", "kind": "plan", "state": connections.READY},
                {"key": "mock", "label": "Mock", "kind": "built-in", "state": connections.READY}]
        self.assertEqual(connections.summary(rows), "Claude connected.")

    def test_the_summary_says_so_when_nothing_is_connected(self):
        rows = [{"key": "groq", "label": "Groq", "kind": "api key", "state": connections.SETUP}]
        self.assertIn("Nothing connected", connections.summary(rows))


if __name__ == "__main__":
    unittest.main()
