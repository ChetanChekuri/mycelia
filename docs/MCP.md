# Mycelia over MCP

`mycelia --mcp` (or the `mycelia-mcp` command) lets an MCP client such as Claude Code, Claude Desktop or Codex start Mycelia research and read the evidence brief. It runs on your computer and uses the model sign-ins you already have.

## What it does

The client starts Mycelia as a child process and talks to it through pipes (stdin and stdout, one JSON message per line). The client's model calls the tools below. A run goes on in the background, so the model starts it, polls it, and reads the brief when it is done. Only one run goes at a time.

## Tools

| Tool | What it does |
|---|---|
| `start_research` | Starts a live run. Give `question`, or `target` and `disease`. Optional: `provider` (default `MYCELIA_PROVIDER`, else `codex`), `effort`, `workers` (`auto`, `solo` or a number), `max_calls`, `cycles`. Returns the run name at once. |
| `start_demo` | Starts the offline demo. No model calls. The reasoning is simulated, so the result is a walkthrough of the format and not evidence. The reply says so. |
| `run_status` | `run` is a name or `latest`. Reports running or finished, cycle, stop reason, usage and, once there is one, the checked conclusion. |
| `stop_run` | Stops the run in progress. It finishes in-flight calls and saves its report. |
| `get_brief` | `run` (default `latest`), `format` `md` (default) or `json`. The reply begins with the mode: demo, sample, mock or live. Demo, sample and mock briefs are not evidence. |
| `list_runs` | `limit` (default 10). Name, goal, mode, answer and date, newest first. |
| `list_projects` | The local projects and their saved versions. |
| `save_to_project` | `run`, plus `project` (an id) or `goal` (creates a project). With neither, a project is created from the run's own question. |
| `list_watchlist` | Projects with watch status, last/next check dates, answer and latest change alerts. Optional `due_only`. |
| `get_project_diff` | `project`, optional `version` (default latest). Explains what changed versus the previous version. |
| `refresh_project` | `project`, optional `provider`/`effort`/`workers`/`max_calls`/`cycles`/`interval_days`. Starts a live refresh run; when `run_status` sees it finished, the run is saved as the next project version and the change summary is returned. |

Failures come back as a normal result with `isError: true` and a plain message. Run names are plain folder names from `list_runs`; paths are refused.

## Security model

- stdio only. There is no network listener, no port and no token.
- The server runs with your user rights. A live run uses the sign-in or key your own environment already has: the Codex or Claude Code login, or a provider key in your environment or `.env`. The server never reads, returns or logs a key.
- Tools read and write only the runs folder and the projects folder (`MYCELIA_PROJECTS`, else a `projects` folder next to the runs folder). They return no other files and no environment variables.
- Code execution (`python_exec`) is never enabled through MCP.
- Stdout carries protocol messages only. Output from the harness, its tools and child processes goes to stderr, which the client shows in its logs.

## Where the runs folder is

`~/.mycelia/runs`, or the folder in `MYCELIA_RUN_DIR`, or one passed with `--run-dir`. MCP clients start servers from different folders (Claude Desktop uses `/`), so the server never uses a folder relative to where it was started. Projects go in `~/.mycelia/projects`, next to the runs folder, unless `MYCELIA_PROJECTS` is set. To see runs from the command line or browser app, run `mycelia --ui --run-dir ~/.mycelia/runs`.

## Setup

Install Mycelia first so that `mycelia-mcp` is on your PATH (`pip install .` in the repository).

**Claude Code**

```bash
claude mcp add mycelia -- mycelia-mcp
```

**Claude Desktop**: add this to `claude_desktop_config.json`, then restart the app.

```json
{
  "mcpServers": {
    "mycelia": {
      "command": "mycelia-mcp"
    }
  }
}
```

**Codex**: add this to `~/.codex/config.toml`.

```toml
[mcp_servers.mycelia]
command = "mycelia-mcp"
```

Desktop apps may not see your shell's PATH. If the server does not start, use the full path that `which mycelia-mcp` prints as the command.

Then ask, for example: "Use Mycelia to check whether KRAS is a valid drug target for pancreatic cancer, and show me the brief." Try "run the Mycelia demo" first to see the flow without any model calls.

## What leaves the computer

Nothing beyond the run itself. See [DATA.md](DATA.md). A live run sends the question and gathered evidence to the provider you choose. The MCP client also sees what the tools return, such as the brief, and sends it to its own model.
