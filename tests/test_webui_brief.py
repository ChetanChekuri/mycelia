"""The evidence brief in the local browser interface: API, exports, projects, static page."""

import csv
import http.client
import io
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path

from mycelia import webui
from mycelia.config import Config
from mycelia.loop import Harness

STATIC = Path(webui.STATIC)


class BriefUITest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        base = Path(cls.tmp.name)
        cls.run_root = base / "runs"
        cls.run_root.mkdir()
        cls._old_env = os.environ.get("MYCELIA_PROJECTS")
        os.environ["MYCELIA_PROJECTS"] = str(base / "projects")
        cfg = Config.load(provider="mock", demo=True, max_cycles=1, run_dir=cls.run_root)
        h = Harness("Check the sample records", cfg)
        h.start()
        h._thread.join(120)
        cls.run_name = h.run_dir.name
        cls.server = webui.UIServer(0, cls.run_root, theme="serious")
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.session.shutdown()
        cls.server.server_close()
        if cls._old_env is None:
            os.environ.pop("MYCELIA_PROJECTS", None)
        else:
            os.environ["MYCELIA_PROJECTS"] = cls._old_env
        cls.tmp.cleanup()

    def request(self, method, path, body=None, token=True):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        headers = {"Host": f"127.0.0.1:{self.port}"}
        if token:
            headers["X-Mycelia-Token"] = self.server.token
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        conn.request(method, path, body=data, headers=headers)
        r = conn.getresponse()
        raw = r.read()
        conn.close()
        return r.status, {k.lower(): v for k, v in r.getheaders()}, raw

    def jget(self, path):
        status, _, raw = self.request("GET", path)
        return status, json.loads(raw)

    def jpost(self, path, body):
        status, _, raw = self.request("POST", path, body)
        return status, json.loads(raw)

    # ------------------------------------------------------------ brief API
    def test_brief_json(self):
        status, b = self.jget(f"/api/brief?run={self.run_name}")
        self.assertEqual(status, 200)
        self.assertEqual(b["run"], self.run_name)
        self.assertEqual(b["mode"], "demo")
        self.assertIn("Mock demo", b["mode_text"])
        for key in ("decision", "evidence_for", "evidence_against", "review", "gaps", "would_change", "appendix"):
            self.assertIn(key, b)

    def test_exports(self):
        for fmt, ctype in (("html", "text/html"), ("md", "text/markdown"), ("csv", "text/csv"), ("json", "application/json")):
            status, headers, raw = self.request("GET", f"/api/brief/export?run={self.run_name}&format={fmt}")
            self.assertEqual(status, 200, fmt)
            self.assertTrue(headers["content-type"].startswith(ctype), (fmt, headers["content-type"]))
            self.assertTrue(raw.strip(), fmt)
        _, _, raw = self.request("GET", f"/api/brief/export?run={self.run_name}&format=json")
        self.assertEqual(json.loads(raw)["run"], self.run_name)
        _, _, raw = self.request("GET", f"/api/brief/export?run={self.run_name}&format=csv")
        rows = list(csv.DictReader(io.StringIO(raw.decode())))
        self.assertTrue(rows)
        self.assertTrue({"id", "url", "excerpt"} <= set(rows[0]))
        status, _, _ = self.request("GET", f"/api/brief/export?run={self.run_name}&format=exe")
        self.assertEqual(status, 400)

    def test_printable_page_needs_no_token_and_has_csp(self):
        status, headers, raw = self.request("GET", f"/runs/{self.run_name}/brief.html", token=False)
        self.assertEqual(status, 200)
        self.assertIn("default-src 'none'", headers["content-security-policy"])
        self.assertIn(b"Mock demo", raw)

    def test_bad_names_and_token(self):
        self.assertIn(self.request("GET", "/api/brief?run=nope")[0], (400, 404))
        self.assertIn(self.request("GET", "/api/brief?run=../x")[0], (400, 404))
        self.assertIn(self.request("GET", "/api/brief?run=")[0], (400, 404))
        self.assertIn(self.request("GET", "/runs/nope/brief.html", token=False)[0], (400, 404))
        self.assertEqual(self.request("GET", f"/api/brief?run={self.run_name}", token=False)[0], 403)
        self.assertEqual(self.request("GET", "/api/projects", token=False)[0], 403)
        self.assertEqual(self.request("POST", "/api/project", {"target": "A", "disease": "B"}, token=False)[0], 403)

    # -------------------------------------------------------------- projects
    def test_project_flow(self):
        status, p = self.jpost("/api/project", {"target": "IL23R", "disease": "Crohn's disease"})
        self.assertEqual(status, 200)
        self.assertEqual(p["goal"], "Is IL23R a valid drug target for Crohn's disease?")
        status, again = self.jpost("/api/project", {"target": "IL23R", "disease": "Crohn's disease"})
        self.assertEqual(again["id"], p["id"])
        self.assertEqual(self.jpost("/api/project", {"target": "IL23R"})[0], 400)

        status, v = self.jpost("/api/project/save", {"id": p["id"], "run": self.run_name})
        self.assertEqual(status, 200)
        self.assertEqual(v["v"], 1)
        status, err = self.jpost("/api/project/save", {"id": p["id"], "run": self.run_name})
        self.assertEqual(status, 400)
        self.assertIn("already saved", err["error"])

        _, b = self.jget(f"/api/brief?project={p['id']}&v=1")
        self.assertEqual(b["version"], 1)
        ev_id = b["appendix"][0]["id"]
        status, n = self.jpost("/api/project/note", {"id": p["id"], "text": "Check the source.", "version": 1,
                                                    "evidence_id": ev_id, "status": "in review", "author": "tester"})
        self.assertEqual(status, 200, n)
        self.assertEqual(self.jpost("/api/project/note", {"id": p["id"], "text": "x", "evidence_id": "NOPE"})[0], 400)
        self.assertEqual(self.jpost("/api/project/note", {"id": p["id"], "text": "x", "status": "bogus"})[0], 400)
        _, b = self.jget(f"/api/brief?project={p['id']}&v=1")
        self.assertEqual(b["review"]["status"], "in review")
        self.assertEqual(b["review"]["notes"][0]["evidence_id"], ev_id)

        _, listing = self.jget("/api/projects")
        row = next(x for x in listing["projects"] if x["id"] == p["id"])
        self.assertEqual((row["versions"], row["reviewed"]), (1, "in review"))
        _, detail = self.jget(f"/api/project?id={p['id']}")
        self.assertEqual(detail["versions"][0]["run"], self.run_name)
        status, w = self.jpost("/api/project/watch", {"id": p["id"], "interval_days": 14})
        self.assertEqual(status, 200, w)
        self.assertEqual(w["watch"]["interval_days"], 14)
        self.assertEqual(self.jpost("/api/project/watch", {"id": p["id"], "interval_days": 0})[0], 400)
        _, detail = self.jget(f"/api/project?id={p['id']}")
        self.assertEqual(detail["watch"]["interval_days"], 14)
        _, listing = self.jget("/api/projects")
        row = next(x for x in listing["projects"] if x["id"] == p["id"])
        self.assertEqual(row["watch"]["interval_days"], 14)
        self.assertIn("next_due", row)

        status, headers, raw = self.request("GET", f"/projects/{p['id']}/v1.html", token=False)
        self.assertEqual(status, 200)
        self.assertIn("default-src 'none'", headers["content-security-policy"])
        self.assertEqual(self.request("GET", f"/projects/{p['id']}/v9.html", token=False)[0], 404)
        self.assertEqual(self.request("GET", "/api/project?id=missing")[0], 404)

    def test_state_lists_runs(self):
        _, s = self.jget("/api/state")
        self.assertIn(self.run_name, [r["name"] for r in s["runs"]])

    # ---------------------------------------------------------- static page
    def test_static_page_has_guided_entry_with_labels(self):
        html = (STATIC / "index.html").read_text(encoding="utf-8")
        for field, text in (("g-target", "Target"), ("g-disease", "Disease")):
            self.assertIn(f'<input id="{field}"', html)
            self.assertIn(f'<label class="field" for="{field}"><span>{text}</span>', html)
        for needle in ('id="entry-guided"', 'id="entry-free"', 'id="brief"', 'id="projects"', 'aria-live="polite"'):
            self.assertIn(needle, html)

    def test_app_js_uses_brief_api_safely(self):
        js = (STATIC / "app.js").read_text(encoding="utf-8")
        for needle in ("/api/brief/export", "/api/brief?", "/api/project/save", "/api/project/note",
                        "/api/project/watch", "/api/projects"):
            self.assertIn(needle, js)
        self.assertIn("noopener noreferrer", js)
        # innerHTML is only ever used to clear a fixed string, never with server data.
        for line in js.splitlines():
            if "innerHTML" in line:
                self.assertIn("'<p class=\"empty\">", line)

    def test_css_has_print_and_reduced_motion_rules(self):
        css = (STATIC / "app.css").read_text(encoding="utf-8")
        self.assertIn("@media print", css)
        self.assertIn("prefers-reduced-motion:reduce", css)
        self.assertIn(":focus-visible", css)

    def test_keyboard_focus_is_never_dropped(self):
        # Found in a keyboard-only walkthrough: each of these left focus on <body>.
        js = (STATIC / "app.js").read_text(encoding="utf-8")
        self.assertIn('run: $("run-goal")', js)                      # start a run
        self.assertIn('if (focusLost) $("new").focus();', js)        # run ends
        self.assertIn('if ($("n-text")) $("n-text").focus();', js)   # note saved
        self.assertIn('$("model-btn").focus();', js)                 # model picker closed
        self.assertIn('if (curView === "start") showView("start");', js)  # early click while loading
        css = (STATIC / "app.css").read_text(encoding="utf-8")
        self.assertIn('.ask input[type="range"]:focus-visible{outline:3px solid', css)

    def test_page_and_scripts_are_served(self):
        status, headers, raw = self.request("GET", "/", token=False)
        self.assertEqual(status, 200)
        self.assertIn(b"g-target", raw)
        self.assertEqual(self.request("GET", "/static/app.js", token=False)[0], 200)
        self.assertEqual(self.request("GET", "/static/app.css", token=False)[0], 200)


if __name__ == "__main__":
    unittest.main()
