"""Model Context Protocol server: `mycelia --mcp` or `mycelia-mcp`.

Lets Claude Code, Claude Desktop, Codex or any other MCP client start Mycelia
research and read the evidence brief. Standard library only: newline-delimited
JSON-RPC 2.0 over stdin and stdout, no network listener.

Security: the client starts this program as a child process on your own
computer and talks to it through pipes. Nothing listens on a port and no
token is handled. A live run uses the model sign-in or API key your own
environment already has (Codex or Claude Code login, provider key variables);
the server never reads, returns or logs a key. Tools reach only the runs
folder and the projects folder.

Stdout carries protocol messages and nothing else. At startup the real stdout
is moved to a private descriptor and descriptor 1 is pointed at stderr, so
anything the harness, a tool or a child process prints lands on stderr.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
from pathlib import Path

from . import __version__

PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")
INSTRUCTIONS = (
    "Mycelia reviews evidence for drug-discovery questions. Call start_research with a question "
    "(or a target and a disease), poll run_status until it reports finished, then read get_brief. "
    "start_demo runs an offline demo with simulated reasoning; its output is not evidence. "
    "Always tell the user the brief's mode (demo, sample, mock or live)."
)

PARSE_ERROR, INVALID_REQUEST, METHOD_NOT_FOUND, INVALID_PARAMS = -32700, -32600, -32601, -32602

DEMO_NOTE = ("This is a DEMO run: the reasoning and verdicts are simulated by a mock model on built-in sample "
             "records. It is not evidence and must not be reported as a finding.")

_RUN = {"type": "string", "description": "Run name from list_runs, or \"latest\" (default)."}
TOOLS = [
    {"name": "start_research",
     "description": ("Start a LIVE evidence-review run in the background and return at once with the run name. "
                     "Give either `question`, or `target` and `disease` (becomes \"Is <target> a valid drug target "
                     "for <disease>?\"). The question and gathered evidence are sent to the chosen model provider, "
                     "using the user's own sign-in. Only one run at a time. Poll with run_status."),
     "inputSchema": {"type": "object", "properties": {
         "question": {"type": "string", "description": "The research question, in plain language."},
         "target": {"type": "string", "description": "Drug target, e.g. a gene symbol. Use with disease."},
         "disease": {"type": "string", "description": "Disease name. Use with target."},
         "provider": {"type": "string", "description": "Model provider: codex (default), claude, openai, anthropic, "
                                                         "deepseek, groq, together, openrouter, ollama, mock. "
                                                         "Default: MYCELIA_PROVIDER, else codex."},
         "effort": {"type": "string", "description": "Reasoning effort the provider accepts, e.g. low, medium, high."},
         "workers": {"type": ["string", "integer"], "description": "\"auto\" (default), \"solo\" (one worker) or a number."},
         "max_calls": {"type": "integer", "minimum": 1, "description": "Cap on model calls for the whole run."},
         "cycles": {"type": "integer", "minimum": 1, "description": "Limit on research cycles."}},
         "additionalProperties": False}},
    {"name": "start_demo",
     "description": ("Start an offline demo run in the background: no model calls, nothing leaves the computer. "
                     "The reasoning is simulated, so the brief is a walkthrough of the format, NOT evidence. "
                     "Only one run at a time. Poll with run_status."),
     "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}},
    {"name": "run_status",
     "description": ("Whether a run is running or finished, its cycle, stop reason and usage, and its checked "
                     "conclusion once there is one."),
     "inputSchema": {"type": "object", "properties": {"run": _RUN}, "additionalProperties": False}},
    {"name": "stop_run",
     "description": "Stop the run in progress. It finishes in-flight calls and saves its report and brief.",
     "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}},
    {"name": "get_brief",
     "description": ("The evidence brief of a run: the checked decision, evidence for and against, gaps and an "
                     "appendix with source links. States the mode (demo, sample, mock or live) first; demo, "
                     "sample and mock briefs are not evidence."),
     "inputSchema": {"type": "object", "properties": {
         "run": _RUN,
         "format": {"type": "string", "enum": ["md", "json"], "description": "md (default) or json."}},
         "additionalProperties": False}},
    {"name": "list_runs",
     "description": "Saved runs, newest first: name, goal, mode, answer and date.",
     "inputSchema": {"type": "object", "properties": {
         "limit": {"type": "integer", "minimum": 1, "maximum": 200, "description": "How many (default 10)."}},
         "additionalProperties": False}},
    {"name": "list_projects",
     "description": "Local projects: one per question, each with versioned saved briefs.",
     "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}},
    {"name": "save_to_project",
     "description": ("Save a finished run's brief as the next version of a project. Pass `project` (an id from "
                     "list_projects), or `goal` to create a project for that question, or neither to create one "
                     "from the run's own question."),
     "inputSchema": {"type": "object", "properties": {
         "run": {"type": "string", "description": "Run name from list_runs, or \"latest\"."},
         "project": {"type": "string", "description": "Existing project id."},
         "goal": {"type": "string", "description": "Question for a new project."}},
         "required": ["run"], "additionalProperties": False}},
]


class ToolError(Exception):
    """A failure to report to the model in plain language (isError result)."""


class Server:
    def __init__(self, run_root: Path | str = "runs") -> None:
        from .webui import RunSession
        self.run_root = Path(run_root)
        self.session = RunSession(self.run_root)

    # ------------------------------------------------------------ protocol
    def handle(self, msg) -> dict | None:
        """One decoded message in, the reply (or None for a notification) out."""
        if not isinstance(msg, dict):
            return self._err(None, INVALID_REQUEST, "request must be a JSON object")
        has_id = "id" in msg
        mid = msg.get("id")
        method = msg.get("method")
        if not isinstance(method, str):
            return self._err(mid, INVALID_REQUEST, "missing method") if has_id else None
        if not has_id:
            return None                      # notifications never get a reply
        params = msg.get("params", {})
        if params is None:
            params = {}
        if not isinstance(params, dict):
            return self._err(mid, INVALID_PARAMS, "params must be an object")
        if method == "initialize":
            want = params.get("protocolVersion")
            return self._ok(mid, {"protocolVersion": want if want in PROTOCOLS else PROTOCOLS[0],
                                  "capabilities": {"tools": {}},
                                  "serverInfo": {"name": "mycelia", "version": __version__},
                                  "instructions": INSTRUCTIONS})
        if method == "ping":
            return self._ok(mid, {})
        if method == "tools/list":
            return self._ok(mid, {"tools": TOOLS})
        if method == "tools/call":
            name, args = params.get("name"), params.get("arguments", {})
            if args is None:
                args = {}
            if not isinstance(name, str) or not isinstance(args, dict):
                return self._err(mid, INVALID_PARAMS, "tools/call needs a tool name and an arguments object")
            return self._ok(mid, self.call(name, args))
        return self._err(mid, METHOD_NOT_FOUND, f"method not found: {method}")

    @staticmethod
    def _ok(mid, result) -> dict:
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    @staticmethod
    def _err(mid, code: int, message: str) -> dict:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}

    def call(self, name: str, args: dict) -> dict:
        fn = getattr(self, f"tool_{name}", None) if name in {t["name"] for t in TOOLS} else None
        if fn is None:
            return self._fail(f"Unknown tool: {name}. Use tools/list to see the tools.")
        try:
            text, data = fn(args)
        except ToolError as exc:
            return self._fail(str(exc))
        except ValueError as exc:
            return self._fail(str(exc) or "invalid arguments")
        except Exception as exc:  # noqa: BLE001 - never crash the protocol loop
            print(f"mycelia-mcp: {name} failed: {exc!r}", file=sys.stderr)
            return self._fail(f"{name} failed: {type(exc).__name__}. See the server's stderr log.")
        out: dict = {"content": [{"type": "text", "text": text}], "isError": False}
        if data is not None:
            out["structuredContent"] = data
        return out

    @staticmethod
    def _fail(message: str) -> dict:
        return {"content": [{"type": "text", "text": message}], "isError": True}

    # --------------------------------------------------------------- helpers
    def _active(self):
        h = self.session.harness
        return h if h is not None and h.running else None

    def _resolve(self, name) -> Path:
        from .resume import ResumeError, find_latest
        from .webui import run_dir_for
        name = str(name or "latest").strip()
        if name == "latest":
            try:
                return find_latest(self.run_root)
            except ResumeError:
                raise ToolError("There are no saved runs yet. Use start_demo or start_research first.") from None
        try:
            return run_dir_for(self.run_root, name)
        except ValueError:
            raise ToolError(f"Unknown run: use a run name from list_runs, or \"latest\".") from None

    def _is_live_run(self, d: Path) -> bool:
        h = self._active()
        return h is not None and h.run_dir.name == d.name

    def _start(self, body: dict) -> dict:
        try:
            return self.session.start(body)
        except ValueError as exc:
            raise ToolError(str(exc)) from None

    # ----------------------------------------------------------------- tools
    def tool_start_research(self, a: dict):
        question = str(a.get("question") or "").strip()
        target, disease = str(a.get("target") or "").strip(), str(a.get("disease") or "").strip()
        if not question and not (target or disease):
            raise ToolError("Give either `question`, or both `target` and `disease`.")
        if not question:
            from .evidence_brief import guided_goal
            question = guided_goal(target, disease)      # raises ValueError if one is missing
        if self._active():
            raise ToolError("A run is already in progress. Poll it with run_status, or stop it with stop_run.")
        body = {"mode": "live", "goal": question,
                "provider": str(a.get("provider") or os.environ.get("MYCELIA_PROVIDER") or "codex").lower()}
        for key in ("effort", "workers", "max_calls", "cycles"):
            if a.get(key) not in (None, ""):
                body[key] = a[key]
        started = self._start(body)
        return self._started_text("Live research run started", started), self._started_data(started, "live")

    def tool_start_demo(self, a: dict):
        if self._active():
            raise ToolError("A run is already in progress. Poll it with run_status, or stop it with stop_run.")
        started = self._start({"mode": "demo"})
        text = self._started_text("Demo run started", started) + "\n" + DEMO_NOTE
        data = self._started_data(started, "demo")
        data["notice"] = DEMO_NOTE
        return text, data

    @staticmethod
    def _started_text(head: str, started: dict) -> str:
        return (f"{head}. Run name: {started['run']}\nQuestion: {started['goal']}\n"
                f"Poll with run_status (run=\"{started['run']}\") until it reports finished, then call get_brief.")

    @staticmethod
    def _started_data(started: dict, mode: str) -> dict:
        return {"run": started["run"], "goal": started["goal"], "mode": mode, "state": "running"}

    def tool_run_status(self, a: dict):
        from .evidence_brief import from_run
        d = self._resolve(a.get("run"))
        running = self._is_live_run(d)
        data: dict = {"run": d.name, "state": "running" if running else "finished"}
        if running:
            snap = self.session.poll(10 ** 9)
            st = snap.get("state") or {}
            data.update(mode=snap.get("mode"), cycle=st.get("cycle"), max_cycles=st.get("max_cycles"),
                        phase=st.get("phase"), usage=st.get("budget"), stop_reason=st.get("stop_reason") or "")
        try:
            b = from_run(d)
        except Exception as exc:  # noqa: BLE001 - a partial log may not load
            if not running:
                raise ToolError(f"Could not read run {d.name}: {exc}") from None
            b = None
        if b is not None:
            data.setdefault("mode", b["mode"])
            data.setdefault("goal", b["goal"])
            if not running:
                data["stop_reason"] = b.get("stop_reason") or ""
                data["usage"] = b.get("usage")
            if b["decision"]["answer"] != "none":
                data["conclusion"] = b["decision"]
        lines = [f"Run {d.name}: {data['state']}" + (f" (mode: {data.get('mode')})" if data.get("mode") else "")]
        if running:
            lines.append(f"Cycle {data.get('cycle')} of {data.get('max_cycles') or 'unbounded'}, phase {data.get('phase')}.")
        elif data.get("stop_reason"):
            lines.append(f"Stop reason: {data['stop_reason']}")
        if data.get("usage"):
            lines.append("Usage: " + ", ".join(f"{k}={v}" for k, v in data["usage"].items() if v is not None))
        c = data.get("conclusion")
        if c:
            lines.append(f"Conclusion ({c['label']}): {c['statement']}")
            if c.get("note"):
                lines.append(f"Note: {c['note']}")
        elif not running:
            lines.append("This run ended without a conclusion.")
        else:
            lines.append("No conclusion yet.")
        if data.get("mode") in ("demo", "mock", "sample"):
            lines.append(f"Mode is {data['mode']}: simulated or replayed, not new evidence.")
        return "\n".join(lines), data

    def tool_stop_run(self, a: dict):
        try:
            msg = self.session.control({"action": "stop"})
        except ValueError:
            raise ToolError("No run is in progress.") from None
        h = self.session.harness
        return msg, {"run": h.run_dir.name if h else None, "state": "stopping"}

    def tool_get_brief(self, a: dict):
        from .evidence_brief import MODES, from_run, to_json, to_markdown
        fmt = str(a.get("format") or "md").lower()
        if fmt not in ("md", "json"):
            raise ToolError("format must be md or json.")
        d = self._resolve(a.get("run"))
        try:
            b = from_run(d)
        except Exception as exc:  # noqa: BLE001
            raise ToolError(f"Could not read run {d.name}: {exc}") from None
        head = f"MODE: {b['mode'].upper()}. {MODES[b['mode']]}"
        if self._is_live_run(d):
            head += " The run is still in progress, so this brief is partial."
        text = to_markdown(b) if fmt == "md" else to_json(b)
        return f"{head}\n\n{text}", b

    def tool_list_runs(self, a: dict):
        from .evidence_brief import from_run
        limit = a.get("limit", 10)
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 200:
            raise ToolError("limit must be a whole number from 1 to 200.")
        logs = [p for p in self.run_root.glob("*/events.jsonl") if p.is_file()] if self.run_root.is_dir() else []
        logs.sort(key=lambda p: (p.stat().st_mtime, p.parent.name), reverse=True)
        runs = []
        for log in logs[:limit]:
            row = {"name": log.parent.name, "goal": "", "mode": "", "answer": "",
                   "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(log.stat().st_mtime))}
            try:
                b = from_run(log.parent)
                row.update(goal=b["goal"], mode=b["mode"], answer=b["decision"]["answer"])
            except Exception:  # noqa: BLE001 - show the run even if its log is unreadable
                pass
            runs.append(row)
        if not runs:
            return "No saved runs yet.", {"runs": []}
        text = "\n".join(f"{r['name']} | {r['mode'] or '?'} | {r['answer'] or '?'} | {r['date']} | {r['goal']}"
                         for r in runs)
        return "name | mode | answer | date | goal\n" + text, {"runs": runs}

    def tool_list_projects(self, a: dict):
        from . import projects
        rows = projects.list_all(projects.root(self.run_root))
        if not rows:
            return "No projects yet. Use save_to_project to start one.", {"projects": []}
        text = "\n".join(f"{p['id']} | {p['versions']} version(s) | {p['answer'] or 'no answer'} | "
                         f"{p['reviewed']} | {p['title']}" for p in rows)
        return "id | versions | answer | review | title\n" + text, {"projects": rows}

    def tool_save_to_project(self, a: dict):
        from . import projects
        from .evidence_brief import from_run
        d = self._resolve(a.get("run"))
        if self._is_live_run(d):
            raise ToolError("That run is still in progress. Save it after it finishes.")
        base = projects.root(self.run_root)
        pid = str(a.get("project") or "").strip()
        if not pid:
            goal = str(a.get("goal") or "").strip()[:2000] or from_run(d)["goal"]
            pid = projects.create(base, goal)["id"]
        try:
            version = projects.save_version(base, pid, d)
        except ValueError as exc:
            raise ToolError(str(exc)) from None
        return (f"Saved run {d.name} as version {version['v']} of project {pid}.",
                {"project": pid, "version": version})

    # ------------------------------------------------------------------ loop
    def serve(self, fin, fout) -> None:
        lock = threading.Lock()

        def send(obj: dict) -> None:
            line = json.dumps(obj, ensure_ascii=True, separators=(",", ":"))
            with lock:
                fout.write(line + "\n")
                fout.flush()

        for raw in fin:
            raw = raw.strip()
            if not raw:
                continue
            try:
                msg = json.loads(raw)
            except ValueError:
                send(self._err(None, PARSE_ERROR, "parse error: not valid JSON"))
                continue
            reply = self.handle(msg)
            if reply is not None:
                send(reply)
        self.session.shutdown()


def _claim_stdio():
    """Private protocol streams; descriptor 1 goes to stderr and descriptor 0 to the null device."""
    out = os.fdopen(os.dup(1), "w", encoding="utf-8", newline="\n")
    fin = os.fdopen(os.dup(0), "r", encoding="utf-8", newline=None)
    sys.stdout.flush()
    os.dup2(2, 1)
    null = os.open(os.devnull, os.O_RDONLY)
    os.dup2(null, 0)
    os.close(null)
    sys.stdout = sys.stderr
    sys.stdin = open(os.devnull, encoding="utf-8")
    return fin, out


def serve(run_dir: str | Path = "runs") -> int:
    # Clients start servers from any folder, often a read-only one (Claude
    # Desktop uses /). Work from the folder above the runs folder, so the
    # HTTP cache (.cache/http) and anything else relative lands there.
    run_dir = Path(run_dir).resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    os.chdir(run_dir.parent)
    fin, out = _claim_stdio()
    print(f"mycelia-mcp {__version__} ready; runs in {Path(run_dir).resolve()}", file=sys.stderr)
    Server(run_dir).serve(fin, out)
    return 0


def default_run_dir() -> Path:
    """MCP clients start servers from any folder (Claude Desktop uses /), so a
    relative runs folder would move around. Use MYCELIA_RUN_DIR, else
    ~/.mycelia/runs; projects then live in ~/.mycelia/projects."""
    env = os.environ.get("MYCELIA_RUN_DIR", "").strip()
    return Path(env).expanduser() if env else Path.home() / ".mycelia" / "runs"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="mycelia-mcp", description="Mycelia MCP server on stdin/stdout.")
    p.add_argument("--run-dir", default=None,
                   help="runs folder (default: MYCELIA_RUN_DIR, else ~/.mycelia/runs)")
    args = p.parse_args(sys.argv[1:] if argv is None else argv)
    run_dir = Path(args.run_dir).expanduser() if args.run_dir else default_run_dir()
    run_dir.mkdir(parents=True, exist_ok=True)
    return serve(run_dir)


if __name__ == "__main__":
    sys.exit(main())
