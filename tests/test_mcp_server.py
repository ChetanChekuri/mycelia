"""The MCP server, spoken to over real pipes. No network, no model calls."""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Client:
    def __init__(self, run_root: Path, projects: Path, module_args=("-m", "mycelia.mcp_server"), cwd=ROOT):
        env = dict(os.environ, MYCELIA_PROJECTS=str(projects), PYTHONPATH=str(ROOT))
        env.pop("MYCELIA_PROVIDER", None)
        self.proc = subprocess.Popen(
            [sys.executable, *module_args, "--run-dir", str(run_root)], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=str(cwd), text=True, encoding="utf-8")
        self.lines: list[str] = []
        self.n = 0

    def raw(self, text: str) -> dict:
        self.proc.stdin.write(text + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        self.lines.append(line)
        return json.loads(line)

    def send(self, method: str, params=None, notify=False):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if notify:
            self.proc.stdin.write(json.dumps(msg) + "\n")
            self.proc.stdin.flush()
            return None
        self.n += 1
        msg["id"] = self.n
        return self.raw(json.dumps(msg))

    def tool(self, name: str, **args) -> dict:
        r = self.send("tools/call", {"name": name, "arguments": args})
        self.assertion_id = r["id"]
        return r["result"]

    def close(self) -> str:
        self.proc.stdin.close()
        self.proc.wait(30)
        rest = self.proc.stdout.read()
        if rest:
            self.lines.append(rest)
        return self.proc.stderr.read()


class McpTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        base = Path(cls.tmp.name)
        cls.c = Client(base / "runs", base / "projects")

    @classmethod
    def tearDownClass(cls):
        cls.c.close()
        cls.tmp.cleanup()

    def text(self, res) -> str:
        return res["content"][0]["text"]

    def test_01_handshake_and_tools(self):
        r = self.c.send("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                       "clientInfo": {"name": "t", "version": "1"}})["result"]
        self.assertEqual(r["protocolVersion"], "2025-03-26")
        self.assertEqual(r["serverInfo"]["name"], "mycelia")
        self.assertIn("tools", r["capabilities"])
        self.assertTrue(r["instructions"])
        self.assertEqual(self.c.send("initialize", {"protocolVersion": "1999-01-01"})["result"]["protocolVersion"],
                         "2025-06-18")
        self.c.send("notifications/initialized", notify=True)
        self.assertEqual(self.c.send("ping")["result"], {})
        tools = {t["name"]: t for t in self.c.send("tools/list")["result"]["tools"]}
        self.assertEqual(set(tools), {"start_research", "start_demo", "run_status", "stop_run", "get_brief",
                                      "list_runs", "list_projects", "save_to_project",
                                      "list_watchlist", "get_project_diff", "refresh_project"})
        for t in tools.values():
            self.assertEqual(t["inputSchema"]["type"], "object")
            self.assertTrue(t["description"])
        self.assertEqual(tools["save_to_project"]["inputSchema"]["required"], ["run"])
        self.assertIn("question", tools["start_research"]["inputSchema"]["properties"])

    def test_02_protocol_errors(self):
        self.assertEqual(self.c.send("no/such/method")["error"]["code"], -32601)
        bad = self.c.raw("{not json")
        self.assertEqual(bad["error"]["code"], -32700)
        self.assertIsNone(bad["id"])
        self.assertEqual(self.c.send("tools/call", [1])["error"]["code"], -32602)
        self.assertEqual(self.c.send("tools/call", {"arguments": {}})["error"]["code"], -32602)
        # a notification gets no reply: the next reply is for the ping
        self.c.send("notifications/whatever", notify=True)
        self.assertEqual(self.c.send("ping")["result"], {})

    def test_03_tool_failures_are_results(self):
        res = self.c.tool("no_such_tool")
        self.assertTrue(res["isError"])
        res = self.c.tool("start_research")
        self.assertTrue(res["isError"])
        self.assertIn("question", self.text(res))
        self.assertTrue(self.c.tool("start_research", target="KRAS")["isError"])
        self.assertTrue(self.c.tool("start_research", question="x", provider="nope")["isError"])
        self.assertTrue(self.c.tool("get_brief")["isError"])          # no runs yet
        for bad in ("../x", "..", "a/b", ".hidden", "a\\b", "/etc"):
            res = self.c.tool("run_status", run=bad)
            self.assertTrue(res["isError"], bad)
            self.assertTrue(self.c.tool("get_brief", run=bad)["isError"], bad)
            self.assertTrue(self.c.tool("save_to_project", run=bad)["isError"], bad)
        self.assertTrue(self.c.tool("stop_run")["isError"])
        self.assertEqual(self.c.tool("list_runs")["structuredContent"], {"runs": []})
        self.assertEqual(self.c.tool("list_projects")["structuredContent"], {"projects": []})
        self.assertEqual(self.c.tool("list_watchlist")["structuredContent"],
                         {"projects": [], "due_count": 0})
        self.assertTrue(self.c.tool("get_project_diff", project="missing")["isError"])
        self.assertTrue(self.c.tool("refresh_project", project="missing")["isError"])

    def test_04_demo_run_end_to_end(self):
        res = self.c.tool("start_demo")
        self.assertFalse(res["isError"], res)
        self.assertIn("DEMO", self.text(res))
        self.assertIn("not evidence", self.text(res))
        run = res["structuredContent"]["run"]
        second = self.c.tool("start_demo")
        self.assertTrue(second["isError"])
        self.assertIn("already in progress", self.text(second))
        self.assertTrue(self.c.tool("start_research", question="Is X a target for Y?")["isError"])

        deadline = time.time() + 120
        while True:
            st = self.c.tool("run_status", run=run)
            self.assertFalse(st["isError"], st)
            if st["structuredContent"]["state"] == "finished":
                break
            self.assertLess(time.time(), deadline, "demo did not finish")
            time.sleep(0.5)
        data = st["structuredContent"]
        self.assertEqual(data["mode"], "demo")
        self.assertIn("conclusion", data)
        self.assertIn("demo", self.text(st).lower())

        md = self.c.tool("get_brief", run=run)
        self.assertFalse(md["isError"])
        self.assertTrue(self.text(md).startswith("MODE: DEMO"))
        self.assertIn("Not evidence", self.text(md))
        self.assertIn("## Decision", self.text(md))
        js = self.c.tool("get_brief", run="latest", format="json")
        self.assertEqual(json.loads(self.text(js))["mode"], "demo")
        self.assertEqual(js["structuredContent"]["run"], run)
        self.assertTrue(self.c.tool("get_brief", run=run, format="pdf")["isError"])

        runs = self.c.tool("list_runs", limit=5)["structuredContent"]["runs"]
        self.assertEqual(runs[0]["name"], run)
        self.assertEqual(runs[0]["mode"], "demo")
        self.assertTrue(runs[0]["goal"] and runs[0]["date"])

        saved = self.c.tool("save_to_project", run=run, goal="Is demo a target for testing?")
        self.assertFalse(saved["isError"], saved)
        pid = saved["structuredContent"]["project"]
        projects = self.c.tool("list_projects")["structuredContent"]["projects"]
        self.assertEqual([p["id"] for p in projects], [pid])
        self.assertEqual(projects[0]["versions"], 1)
        again = self.c.tool("save_to_project", run=run, project=pid)
        self.assertTrue(again["isError"])
        self.assertTrue(self.c.tool("save_to_project", run=run, project="missing")["isError"])
        watch = self.c.tool("list_watchlist")
        self.assertFalse(watch["isError"], watch)
        row = watch["structuredContent"]["projects"][0]
        self.assertEqual((row["id"], row["versions"], row["due"]), (pid, 1, False))
        self.assertTrue(row["next_due"])
        first = self.c.tool("get_project_diff", project=pid)
        self.assertFalse(first["isError"], first)
        self.assertIn("first version", self.text(first))

    def test_05_stdout_pure_and_stderr_separate(self):
        # Every line the server wrote to stdout so far parsed as JSON-RPC (Client.raw would have raised),
        # across a full demo run that logs to stderr.
        self.assertTrue(self.c.lines)
        for line in self.c.lines:
            self.assertEqual(json.loads(line)["jsonrpc"], "2.0")
        stderr = self.c.close()
        self.assertIn("mycelia-mcp", stderr)
        for line in self.c.lines:
            for part in line.splitlines():
                if part.strip():
                    self.assertEqual(json.loads(part)["jsonrpc"], "2.0")


@unittest.skipIf(os.name == "nt", "a read-only folder needs POSIX permissions")
class ReadOnlyStartFolderTest(unittest.TestCase):
    """Claude Desktop starts servers from /, which is read-only. A live run
    used to fail there creating .cache/http in the current folder."""

    def test_live_run_starts_from_a_read_only_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            locked = Path(tmp) / "locked"
            locked.mkdir()
            locked.chmod(0o555)
            home = Path(tmp) / "home"
            c = Client(home / "runs", home / "projects", cwd=locked)
            try:
                c.send("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                      "clientInfo": {"name": "t", "version": "0"}})
                r = c.tool("start_research", question="Is X a valid drug target for Y?", provider="mock",
                           max_calls=1, cycles=1)
                self.assertFalse(r["isError"], r["content"][0]["text"])
                c.tool("stop_run")
            finally:
                c.close()
                locked.chmod(0o755)
            self.assertTrue((home / ".cache" / "http").is_dir())
            self.assertFalse((locked / ".cache").exists())


class StdoutLeakTest(unittest.TestCase):
    def test_prints_and_child_output_never_reach_protocol_stream(self):
        """Code that prints during a call, in Python or in a child process, lands on stderr."""
        code = (
            "import sys, subprocess\n"
            "from mycelia import mcp_server as m\n"
            "orig = m.Server.tool_list_projects\n"
            "def noisy(self, a):\n"
            "    print('PRINT-LEAK')\n"
            "    subprocess.run([sys.executable, '-c', \"print('CHILD-LEAK')\"])\n"
            "    return orig(self, a)\n"
            "m.Server.tool_list_projects = noisy\n"
            "m.main(['--run-dir', sys.argv[1]])\n")
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MYCELIA_PROJECTS=str(Path(tmp) / "p"), PYTHONPATH=str(ROOT))
            req = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                              "params": {"name": "list_projects", "arguments": {}}}) + "\n"
            r = subprocess.run([sys.executable, "-c", code, str(Path(tmp) / "runs")], input=req,
                               capture_output=True, text=True, encoding="utf-8", env=env,
                               cwd=str(ROOT), timeout=60)
        lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
        self.assertEqual(len(lines), 1, r.stdout)
        self.assertFalse(json.loads(lines[0])["result"]["isError"])
        self.assertNotIn("LEAK", r.stdout)
        self.assertIn("PRINT-LEAK", r.stderr)
        self.assertIn("CHILD-LEAK", r.stderr)


class BadBytesTest(unittest.TestCase):
    def test_server_survives_bad_bytes_and_absurd_nesting(self):
        ping = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping"}).encode()
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MYCELIA_PROJECTS=str(Path(tmp) / "p"), PYTHONPATH=str(ROOT))
            r = subprocess.run([sys.executable, "-m", "mycelia.mcp_server", "--run-dir", str(Path(tmp) / "runs")],
                               input=b"\xff\xfe\n" + b"[" * 200000 + b"\n" + ping + b"\n",
                               capture_output=True, env=env, cwd=str(ROOT), timeout=60)
        replies = [json.loads(ln) for ln in r.stdout.splitlines()]
        self.assertEqual([x.get("error", {}).get("code") for x in replies], [-32700, -32700, None])
        self.assertEqual(replies[2]["id"], 1)


class CliEntryTest(unittest.TestCase):
    def test_mycelia_dash_dash_mcp(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MYCELIA_PROJECTS=str(Path(tmp) / "p"), PYTHONPATH=str(ROOT))
            req = json.dumps({"jsonrpc": "2.0", "id": 7, "method": "ping"}) + "\n"
            r = subprocess.run([sys.executable, "-m", "mycelia", "--mcp", "--run-dir", str(Path(tmp) / "runs")],
                               input=req, capture_output=True, text=True, encoding="utf-8",
                               env=env, cwd=str(ROOT), timeout=60)
        self.assertEqual(json.loads(r.stdout), {"jsonrpc": "2.0", "id": 7, "result": {}})


if __name__ == "__main__":
    unittest.main()
