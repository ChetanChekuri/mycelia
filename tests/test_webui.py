"""The browser interface (mycelia --ui): access rules, run control, reports."""

import http.client
import json
import os
import re
import tempfile
import threading
import time
import unittest
from pathlib import Path

from mycelia import cli, webui


class UITest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.server = webui.UIServer(0, Path(self.tmp.name), theme="serious")
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.session.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def request(self, method, path, body=None, token=True, host=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        h = {"Host": host or f"127.0.0.1:{self.port}"}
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
        return r.status, dict(r.getheaders()), raw

    def api(self, method, path, body=None):
        status, _, raw = self.request(method, path, body)
        return status, json.loads(raw)

    def wait_done(self, timeout=60):
        since, events, end = 0, [], time.time() + timeout
        while time.time() < end:
            _, d = self.api("GET", f"/api/events?since={since}")
            events += d["events"]
            since = d["next"]
            if d.get("state") and not d["state"]["running"]:
                return d, events
            time.sleep(0.1)
        self.fail("run did not finish")

    # ------------------------------------------------------------ access
    def test_page_carries_token_and_theme_with_csp(self):
        status, headers, raw = self.request("GET", "/", token=False)
        self.assertEqual(status, 200)
        page = raw.decode()
        self.assertIn(self.server.token, page)
        self.assertIn('content="serious"', page)
        self.assertNotIn("__TOKEN__", page)
        self.assertIn("script-src 'self'", headers["Content-Security-Policy"])
        self.assertEqual(headers["Cache-Control"], "no-store")

    def test_api_requires_token(self):
        status, _, _ = self.request("GET", "/api/state", token=False)
        self.assertEqual(status, 403)
        status, _, _ = self.request("POST", "/api/run", {"mode": "demo"}, token=False)
        self.assertEqual(status, 403)

    def test_connections_need_a_token_and_name_every_provider(self):
        status, _, _ = self.request("GET", "/api/connections", token=False)
        self.assertEqual(status, 403)
        status, _, raw = self.request("GET", "/api/connections?probe=0")
        self.assertEqual(status, 200)
        d = json.loads(raw)
        from mycelia import connections
        self.assertEqual([c["key"] for c in d["connections"]], list(connections.ORDER))
        self.assertTrue(d["summary"])

    def test_foreign_host_and_origin_refused(self):
        # DNS rebinding sends a different Host; a cross-site form sends an Origin.
        status, _, _ = self.request("GET", "/", token=False, host="evil.example:80")
        self.assertEqual(status, 403)
        status, _, _ = self.request("POST", "/api/run", {"mode": "demo"},
                                    headers={"Origin": "https://evil.example"})
        self.assertEqual(status, 403)

    def test_post_needs_json(self):
        status, _, _ = self.request("POST", "/api/run", None, headers={"Content-Type": "text/plain", "Content-Length": "2"})
        self.assertEqual(status, 415)

    def test_static_and_report_paths_cannot_escape(self):
        for path in ("/static/../webui.py", "/static/%2e%2e/webui.py", "/static/.hidden",
                     "/runs/../report.html", "/runs/x/../../report.html", "/runs//report.html"):
            status, _, _ = self.request("GET", path, token=False)
            self.assertEqual(status, 404, path)

    def test_state_lists_providers_without_keys(self):
        os.environ["DEEPSEEK_API_KEY"] = "sk-test-not-real"
        try:
            status, d = self.api("GET", "/api/state")
        finally:
            del os.environ["DEEPSEEK_API_KEY"]
        self.assertEqual(status, 200)
        names = {p["name"]: p for p in d["providers"]}
        self.assertTrue(names["deepseek"]["ready"])
        self.assertTrue(names["mock"]["ready"])
        self.assertNotIn("sk-test-not-real", json.dumps(d))

    # --------------------------------------------------------------- runs
    def test_demo_run_end_to_end(self):
        status, r = self.api("POST", "/api/run", {"mode": "demo", "cycles": 1})
        self.assertEqual(status, 200, r)
        status, again = self.api("POST", "/api/run", {"mode": "demo"})
        if status == 400:          # still running: only one run at a time
            self.assertIn("already", again["error"])
        d, events = self.wait_done()
        kinds = {e["kind"] for e in events}
        self.assertTrue({"cycle", "job_start", "verdict", "stopped"} <= kinds, kinds)
        self.assertEqual(sum(d["state"]["verdicts"].values()), 3)
        self.assertTrue(d["state"]["report"])
        _, f = self.api("GET", "/api/findings")
        self.assertEqual({x["verdict"] for x in f["findings"]}, {"admit", "defer", "reject"})
        status, headers, raw = self.request("GET", f"/runs/{r['run']}/report.html", token=False)
        self.assertEqual(status, 200)
        self.assertIn("'unsafe-inline'", headers["Content-Security-Policy"])
        self.assertIn("default-src 'none'", headers["Content-Security-Policy"])
        _, st = self.api("GET", "/api/state")
        self.assertEqual(st["runs"][0]["name"], r["run"])

    def test_steer_pause_and_stop(self):
        self.api("POST", "/api/run", {"mode": "demo", "cycles": 3})
        status, m = self.api("POST", "/api/control", {"action": "steer", "text": "look at trials"})
        self.assertEqual(status, 200, m)
        status, m = self.api("POST", "/api/control", {"action": "steer", "text": "  "})
        self.assertEqual(status, 400)
        status, m = self.api("POST", "/api/control", {"action": "explode"})
        self.assertEqual(status, 400)
        self.api("POST", "/api/control", {"action": "stop"})
        d, events = self.wait_done()
        self.assertFalse(d["state"]["running"])

    def test_rejects_bad_start_requests(self):
        for body, msg in (({"mode": "nope"}, "mode"), ({"mode": "live", "provider": "mock"}, "question"),
                          ({"mode": "live", "goal": "x", "provider": "nope"}, "provider"),
                          ({"mode": "demo", "cycles": -1}, "positive"), ({"mode": "demo", "budget": "abc"}, "number")):
            status, d = self.api("POST", "/api/run", body)
            self.assertEqual(status, 400, body)
            self.assertIn(msg, d["error"])

    def test_missing_api_key_is_reported(self):
        os.environ.pop("DEEPSEEK_API_KEY", None)
        os.environ.pop("MYCELIA_API_KEY", None)
        status, d = self.api("POST", "/api/run", {"mode": "live", "goal": "IL23R?", "provider": "deepseek"})
        self.assertEqual(status, 400)
        self.assertIn("DEEPSEEK_API_KEY", d["error"])

    def test_control_without_run(self):
        status, d = self.api("POST", "/api/control", {"action": "pause"})
        self.assertEqual(status, 400)


class PollRace(unittest.TestCase):
    def test_finished_run_never_hides_its_last_events(self):
        # The run ends between the state check and the event copy. The page
        # must still receive "stopped" before it is told the run is over.
        session = webui.RunSession(Path("."))

        class FakeHarness:
            alive = True
            run_dir = Path("r"); goal = "g"; failed = False; stop_reason = ""; report_path = None
            cfg = type("C", (), {"provider": "mock", "max_cycles": 1, "model_plan": "m",
                                 "model_work": "m", "model_crit": "m", "effort": ""})()
            bb = type("B", (), {"artifacts": {}})()
            steering = None

            def snapshot(self):
                if self.alive:      # finishes during this call
                    session._on_event(webui.Event(kind="stopped", text="done"))
                    self.alive = False
                return {"cycle": 1, "phase": "finished", "running": self.alive, "paused": False,
                        "active": [], "queued": [], "budget": {}, "steering": {}}

        session.harness = FakeHarness()
        d = session.poll(0)
        kinds = [e["kind"] for e in d["events"]]
        self.assertTrue("stopped" in kinds or d["state"]["running"])


class CLITest(unittest.TestCase):
    def test_ui_refuses_goal_and_code_exec(self):
        for argv in (["--ui", "a goal"], ["--ui", "--allow-code-exec"], ["--ui", "--demo"]):
            with self.assertRaises(SystemExit):
                cli.main(argv)

    def test_static_files_are_packaged(self):
        root = Path(webui.__file__).parent
        for name in ("index.html", "app.js", "app.css", "replay.js", "shroom.svg"):
            self.assertTrue((root / "webui_static" / name).is_file(), name)
        toml = (root.parent / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn('mycelia = ["webui_static/*"]', toml)

    def test_page_has_no_inline_script_or_style(self):
        page = (Path(webui.__file__).parent / "webui_static" / "index.html").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"<script(?![^>]*\bsrc=)", page))
        self.assertNotIn("style=", page)
        self.assertNotIn("<style", page)


if __name__ == "__main__":
    unittest.main()
