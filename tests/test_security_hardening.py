"""Deterministic offline tests for web UI, connections, MCP and compute hardening."""

from __future__ import annotations

import http.client
import io
import json
import os
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

from mycelia import connections, mcp_server, projects, webui
from mycelia.config import Config
from mycelia.loop import Harness
from mycelia.tools import compute
from mycelia.tools.registry import ToolRegistry


class WebUIHardeningTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.server = webui.UIServer(0, Path(self.tmp.name), theme="serious")
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever,
                                       kwargs={"poll_interval": 0.05}, daemon=True)
        self.thread.start()
        self.addCleanup(self._stop_server)

    def _stop_server(self):
        self.server.shutdown()
        self.server.session.shutdown()
        self.server.server_close()

    def request(self, method, path, body=None, token=True, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        h = {"Host": f"127.0.0.1:{self.port}"}
        if token:
            h["X-Mycelia-Token"] = self.server.token
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            h["Content-Type"] = "application/json"
        h.update(headers or {})
        conn.request(method, path, body=data, headers=h)
        r = conn.getresponse()
        raw = r.read()
        conn.close()
        return r.status, {k.lower(): v for k, v in r.getheaders()}, raw

    def test_csp_blocks_framing_for_reports_and_briefs(self):
        self.assertIn("frame-ancestors 'none'", webui.REPORT_CSP)
        self.assertIn("frame-ancestors 'none'", webui.BRIEF_CSP)
        self.assertTrue(webui.BRIEF_CSP.startswith(webui.REPORT_CSP))

    def test_static_paths_reject_backslash_colon_and_escape_variants(self):
        for path in ("/static/%5c..%5cwebui.py", "/static/..%5cwebui.py",
                     "/static/a:b.js", "/static/.", "/static/",
                     "/runs/a:b/report.html", "/runs/./report.html", "/runs/%2e%2e/report.html"):
            status, _, _ = self.request("GET", path, token=False)
            self.assertEqual(status, 404, path)
        status, headers, _ = self.request("GET", "/static/app.js", token=False)
        self.assertEqual(status, 200)
        self.assertIn("javascript", headers["content-type"])

    def test_non_ascii_token_header_is_refused_not_a_server_error(self):
        status, _, raw = self.request("GET", "/api/state", token=False,
                                      headers={"X-Mycelia-Token": "é"})
        self.assertEqual(status, 403)
        self.assertIn("error", json.loads(raw))

    def test_unexpected_post_error_hides_internals(self):
        def boom(body):
            raise RuntimeError("INTERNAL_SECRET_DETAIL")

        with mock.patch.object(self.server.session, "start", side_effect=boom), \
             redirect_stderr(io.StringIO()) as err:
            status, _, raw = self.request("POST", "/api/run", {"mode": "demo"})
        self.assertEqual(status, 500)
        body = json.loads(raw)
        self.assertNotIn("INTERNAL_SECRET_DETAIL", body["error"])
        self.assertTrue(body["error"])
        self.assertIn("RuntimeError", err.getvalue())

    def test_unexpected_get_error_is_answered_and_hides_internals(self):
        with mock.patch.object(self.server.session, "poll", side_effect=RuntimeError("INTERNAL_SECRET_DETAIL")), \
             redirect_stderr(io.StringIO()):
            status, _, raw = self.request("GET", "/api/events")
        self.assertEqual(status, 500)
        self.assertNotIn("INTERNAL_SECRET_DETAIL", raw.decode())
        status, _, _ = self.request("GET", "/api/brief?run=" + "x" * 5000)
        self.assertEqual(status, 400)

    @unittest.skipIf(os.name == "nt", "symlinks need privileges on Windows")
    def test_links_in_the_runs_folder_do_not_lead_outside(self):
        with tempfile.TemporaryDirectory() as other:
            (Path(other) / "events.jsonl").write_text("{}\n", encoding="utf-8")
            (Path(other) / "report.html").write_text("OUTSIDE", encoding="utf-8")
            (Path(self.tmp.name) / "linked").symlink_to(other, target_is_directory=True)
            inside = Path(self.tmp.name) / "inside"
            inside.mkdir()
            (inside / "events.jsonl").write_text("{}\n", encoding="utf-8")
            (inside / "report.html").symlink_to(Path(other) / "report.html")
            for name in ("linked", "inside"):
                status, _, raw = self.request("GET", f"/runs/{name}/report.html", token=False)
                self.assertEqual(status, 404, name)
                self.assertNotIn(b"OUTSIDE", raw)

    def test_a_run_that_cannot_be_set_up_leaves_the_last_one_intact(self):
        s = self.server.session
        s.events, s.mode = [{"kind": "stopped"}], "live"
        with mock.patch.object(webui, "Harness", side_effect=ValueError("no")):
            status, _, _ = self.request("POST", "/api/run", {"mode": "demo"})
        self.assertEqual(status, 400)
        self.assertEqual((s.events, s.mode), ([{"kind": "stopped"}], "live"))

    def test_model_listing_uses_the_shared_key_only_for_the_named_provider(self):
        env = {"MYCELIA_API_KEY": "shared", "MYCELIA_BASE_URL": "https://proxy.example/v1",
               "MYCELIA_PROVIDER": "openai", "GROQ_API_KEY": "own"}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(webui.provider_key("openai"), ("https://proxy.example/v1", "shared"))
            self.assertEqual(webui.provider_key("groq"), (webui.PRESETS["groq"]["base_url"], "own"))
            self.assertEqual(webui.provider_key("deepseek")[1], "")

    def test_a_finished_run_reports_ended_while_events_are_still_pending(self):
        s = self.server.session
        status, _, _ = self.request("POST", "/api/run", {"mode": "demo", "cycles": 1})
        self.assertEqual(status, 200)
        s.harness.join(60)
        s.events = s.events * 100
        state = s.poll(0)["state"]
        self.assertTrue(state["running"])       # keep polling
        self.assertTrue(state["ended"])         # but never show it as running

    def test_artifact_snapshot_takes_the_blackboard_lock(self):
        class Lock:
            entered = 0
            exited = 0

            def __enter__(self):
                self.entered += 1
                return self

            def __exit__(self, *exc):
                self.exited += 1
                return False

        lock = Lock()
        bb = type("BB", (), {"_lock": lock, "artifacts": {"a": 1, "b": 2}})()
        h = type("H", (), {"bb": bb})()
        self.assertEqual(webui._artifact_values(h), [1, 2])
        self.assertEqual((lock.entered, lock.exited), (1, 1))
        h2 = type("H2", (), {"bb": type("NoLock", (), {"artifacts": {"x": 3}})()})()
        self.assertEqual(webui._artifact_values(h2), [3])
        self.assertEqual(webui._artifact_values(object()), [])


class ConnectionsHardeningTest(unittest.TestCase):
    def setUp(self):
        connections._cache = (0.0, [])
        p = mock.patch.object(connections, "_load_dotenv", lambda path: None)
        p.start()
        self.addCleanup(p.stop)
        p2 = mock.patch.dict(os.environ, {}, clear=True)
        p2.start()
        self.addCleanup(p2.stop)

    def test_probe_false_neither_reads_nor_writes_the_full_probe_cache(self):
        calls = []

        def fake_claude(probe=True):
            calls.append(("claude", probe))
            return connections.Connection("claude", "Claude", "plan", connections.SETUP, "not checked")

        def fake_codex(probe=True):
            calls.append(("codex", probe))
            return connections.Connection("codex", "ChatGPT", "plan", connections.SETUP, "not checked")

        def fake_ollama(probe=True):
            calls.append(("ollama", probe))
            return connections.Connection("ollama", "Ollama", "local", connections.SETUP, "not checked")

        def fake_api(provider, probe):
            calls.append((provider, probe))
            return connections.Connection(provider, provider, "api key", connections.SETUP, "not checked")

        sentinel = [{"key": "sentinel", "label": "Sentinel", "kind": "x", "state": "ready",
                     "detail": "", "model": "", "limits": "", "tags": []}]
        connections._cache = (time.monotonic(), sentinel)
        with mock.patch.object(connections, "_claude", fake_claude), \
             mock.patch.object(connections, "_codex", fake_codex), \
             mock.patch.object(connections, "_ollama", fake_ollama), \
             mock.patch.object(connections, "_api", fake_api):
            rows = connections.snapshot(probe=False, use_cache=True)
        self.assertEqual([r["key"] for r in rows], list(connections.ORDER))
        self.assertTrue(all(probe is False for _, probe in calls))
        self.assertIs(connections._cache[1], sentinel)

        connections._cache = (0.0, [])
        calls.clear()
        with mock.patch.object(connections, "_claude", fake_claude), \
             mock.patch.object(connections, "_codex", fake_codex), \
             mock.patch.object(connections, "_ollama", fake_ollama), \
             mock.patch.object(connections, "_api", fake_api):
            rows2 = connections.snapshot(probe=True, use_cache=True)
        self.assertTrue(all(probe is True for _, probe in calls))
        self.assertEqual([r["key"] for r in rows2], list(connections.ORDER))
        self.assertEqual(len(connections._cache[1]), len(rows2))
        rows2[0]["detail"] = "mutated by caller"
        rows2[0]["tags"].append("mutated")
        with mock.patch.object(connections, "_claude", fake_claude), \
             mock.patch.object(connections, "_codex", fake_codex), \
             mock.patch.object(connections, "_ollama", fake_ollama), \
             mock.patch.object(connections, "_api", fake_api):
            again = connections.snapshot(probe=True, use_cache=True)
        self.assertNotEqual(again[0]["detail"], "mutated by caller")
        self.assertNotIn("mutated", again[0]["tags"])

    def test_shared_api_key_variable_is_recognized_without_being_shown(self):
        os.environ["MYCELIA_API_KEY"] = "shared-secret-value"
        row = connections._api("groq", probe=False)
        self.assertEqual(row.state, connections.READY)
        self.assertNotIn("shared-secret-value", json.dumps(connections.asdict(row)))

    def test_external_provider_strings_are_cleaned_before_display(self):
        status = json.dumps({"loggedIn": True, "authMethod": "claude.ai",
                             "planTier": "pro\nEVIL\x00" + "x" * 300}).encode()
        done = mock.Mock(returncode=0, stdout=status, stderr=b"")
        with mock.patch("shutil.which", return_value="/bin/claude"), \
             mock.patch("subprocess.run", return_value=done):
            row = connections._claude()
        self.assertNotIn("\n", row.detail)
        self.assertNotIn("\x00", row.detail)
        self.assertLess(len(row.detail), 200)

        body = json.dumps({"models": [{"name": "model\u0000\n" + "y" * 200}]}).encode()
        res = mock.MagicMock()
        res.read.return_value = body
        res.__enter__.return_value = res
        with mock.patch("urllib.request.urlopen", return_value=res):
            row = connections._ollama(True)
        self.assertNotIn("\x00", row.model)
        self.assertNotIn("\n", row.model)
        self.assertLess(len(row.model), 100)

        bal = mock.MagicMock()
        bal.read.return_value = json.dumps(
            {"balance_infos": [{"total_balance": "10.5\nEVIL", "currency": "USD"}]}).encode()
        bal.__enter__.return_value = bal
        with mock.patch("urllib.request.urlopen", return_value=bal):
            text = connections._balance("deepseek", "secret-key")
        self.assertNotIn("\n", text)
        self.assertIn("USD", text)


class McpHardeningTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.runs = Path(cls.tmp.name) / "runs"
        cls.runs.mkdir()
        cfg = Config.load(provider="mock", demo=True, max_cycles=1, run_dir=cls.runs)
        h = Harness("Check the sample records", cfg)
        h.start()
        h._thread.join(120)
        cls.run_name = h.run_dir.name

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        self.server = mcp_server.Server(self.runs)
        self.addCleanup(self.server.session.shutdown)

    def test_input_schemas_are_enforced_before_handlers_run(self):
        self.server.tool_list_runs = mock.Mock(side_effect=AssertionError("handler ran"))
        bad_calls = [
            ("list_runs", {"limit": True}),
            ("list_runs", {"limit": 0}),
            ("list_runs", {"limit": 201}),
            ("list_runs", {"bogus": 1}),
            ("list_watchlist", {"due_only": "false"}),
            ("get_brief", {"run": 3}),
            ("get_project_diff", {"project": 1}),
            ("save_to_project", {}),
        ]
        for name, args in bad_calls:
            res = self.server.call(name, args)
            self.assertTrue(res["isError"], (name, args, res))
            self.assertIn("invalid arguments", res["content"][0]["text"])
        self.server.tool_list_runs.assert_not_called()
        res = self.server.call(3, {})
        self.assertTrue(res["isError"])

    def test_null_and_whole_floats_are_valid_optional_arguments(self):
        self.assertFalse(self.server.call("list_runs", {"limit": None})["isError"])
        self.assertFalse(self.server.call("list_runs", {"limit": 5.0})["isError"])
        self.assertFalse(self.server.call("run_status", {"run": None})["isError"])
        self.assertTrue(self.server.call("save_to_project", {"run": None})["isError"])
        self.assertTrue(self.server.call("list_runs", {"limit": 5.5})["isError"])

    def test_json_brief_has_no_mode_prefix(self):
        res = self.server.call("get_brief", {"run": self.run_name, "format": "json"})
        self.assertFalse(res["isError"], res)
        parsed = json.loads(res["content"][0]["text"])
        self.assertEqual(parsed["mode"], "demo")
        self.assertEqual(res["structuredContent"]["run"], self.run_name)

    def test_run_outcome_distinguishes_failed_and_incomplete_runs(self):
        good = self.runs / "good"
        bad = self.runs / "bad"
        partial = self.runs / "partial"
        for d in (good, bad, partial):
            d.mkdir()
        (good / "events.jsonl").write_text(
            json.dumps({"kind": "run_stop", "reason": "cycle limit reached", "failed": False}) + "\n",
            encoding="utf-8")
        (bad / "events.jsonl").write_text(
            json.dumps({"kind": "run_stop", "reason": "loop crashed: ValueError: x", "failed": True}) + "\n",
            encoding="utf-8")
        (partial / "events.jsonl").write_text(
            json.dumps({"kind": "run_start", "goal": "x"}) + "\n", encoding="utf-8")
        self.assertEqual(self.server._run_outcome(good), "finished")
        self.assertEqual(self.server._run_outcome(bad), "failed")
        self.assertEqual(self.server._run_outcome(partial), "incomplete")
        self.assertEqual(self.server._run_outcome(self.runs / self.run_name), "finished")

    def test_unreadable_run_errors_do_not_leak_exception_details(self):
        broken = self.runs / "broken"
        broken.mkdir()
        (broken / "events.jsonl").write_text(
            '{"kind": "run_start", "goal": "TOP_SECRET_DETAIL"}\nnot json TOP_SECRET_DETAIL\n',
            encoding="utf-8")
        with redirect_stderr(io.StringIO()):
            res = self.server.call("get_brief", {"run": "broken"})
            st = self.server.call("run_status", {"run": "broken"})
        self.assertTrue(res["isError"])
        self.assertNotIn("TOP_SECRET_DETAIL", res["content"][0]["text"])
        self.assertIn("incomplete or unreadable", res["content"][0]["text"])
        self.assertTrue(st["isError"])
        self.assertNotIn("TOP_SECRET_DETAIL", st["content"][0]["text"])

    def test_unexpected_handler_errors_are_generic_in_the_reply(self):
        def boom(a):
            raise RuntimeError("LEAK_ME_NOT_IN_REPLY")

        self.server.tool_list_projects = boom
        with redirect_stderr(io.StringIO()) as err:
            res = self.server.call("list_projects", {})
        self.assertTrue(res["isError"])
        self.assertNotIn("LEAK_ME_NOT_IN_REPLY", res["content"][0]["text"])
        self.assertIn("LEAK_ME_NOT_IN_REPLY", err.getvalue())

    def test_pending_refresh_only_saves_clean_successful_runs(self):
        base = projects.root(self.runs)
        pid = projects.create(base, "Pending refresh hardening test")["id"]

        def make_run(name, lines):
            d = self.runs / name
            d.mkdir()
            (d / "events.jsonl").write_text(
                "".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
            return d

        failed = make_run("refresh_failed", [
            {"kind": "run_stop", "reason": "loop crashed: ValueError: x", "failed": True}])
        incomplete = make_run("refresh_incomplete", [{"kind": "run_start", "goal": "x"}])
        stopped = make_run("refresh_stopped", [
            {"kind": "run_stop", "reason": "operator quit", "failed": False}])
        for d in (failed, incomplete, stopped):
            self.server._refresh_pending = {"project": pid, "run": d.name}
            out = self.server._finish_pending_refresh(d.name)
            self.assertTrue(out.get("skipped"), (d.name, out))
            self.assertTrue(out.get("error"))
            self.assertIsNone(self.server._refresh_pending)
        self.assertEqual(projects.load(base, pid)["versions"], [])

        self.server._refresh_pending = {"project": pid, "run": self.run_name}
        out = self.server._finish_pending_refresh(self.run_name)
        self.assertNotIn("error", out)
        self.assertEqual(out["project"], pid)
        self.assertEqual(out["version"]["v"], 1)
        self.assertIsNone(self.server._refresh_pending)
        self.assertEqual(len(projects.load(base, pid)["versions"]), 1)

    def test_refresh_refuses_to_start_when_prior_refresh_cannot_be_saved(self):
        base = projects.root(self.runs)
        p = projects.create(base, "Prior refresh refusal test")
        pid = p["id"]
        projects.save_version(base, pid, self.runs / self.run_name)
        self.server._refresh_pending = {"project": pid, "run": self.run_name}
        with mock.patch.object(self.server, "_start", side_effect=AssertionError("started a new run")):
            res = self.server.call("refresh_project", {"project": pid})
        self.assertTrue(res["isError"])
        self.assertIn("previous refresh", res["content"][0]["text"].lower())
        self.assertIsNone(self.server._refresh_pending)

    def test_serve_always_shuts_down_the_session(self):
        class BadInput:
            def __iter__(self):
                return self

            def __next__(self):
                raise RuntimeError("pipe broke")

        server = mcp_server.Server(self.runs)
        server.session.shutdown = mock.Mock()
        with self.assertRaises(RuntimeError):
            server.serve(BadInput(), io.StringIO())
        server.session.shutdown.assert_called_once()


class ComputeHardeningTest(unittest.TestCase):
    def test_description_is_honest_and_tool_stays_disabled_by_default(self):
        reg = ToolRegistry()
        compute.register(reg)
        tool = reg.get("python_exec")
        self.assertIsNotNone(tool)
        self.assertFalse(tool.available)
        self.assertIn("NOT an OS or security sandbox", tool.description)
        self.assertIn("network", tool.description.lower())
        self.assertIn("not a security sandbox", compute.__doc__.lower())
        res = reg.call("python_exec", {"code": "print(1)"})
        self.assertFalse(res.ok)
        self.assertIn("not available", res.error)


if __name__ == "__main__":
    unittest.main()
