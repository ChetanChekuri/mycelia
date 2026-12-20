# Evidence Watchlist

A saved project is a living evidence dossier, not a one-off report. The
watchlist runs the same target–disease question again on a schedule you choose,
saves each finished run as a new project version, and highlights what changed:
decision flips, new counter-evidence, safety/label warnings, new approvals or
trial results, updated records and removed evidence.

Everything is local and plain-file: `projects/<slug>/project.json` holds the
watch schedule, `projects/<slug>/briefs/v<n>.json` holds each immutable brief.
No server or daemon is needed; use your own cron, launchd or Task Scheduler for
periodic checks.

## CLI

```sh
# List projects with answer, watch status, last/next check and latest change.
mycelia --watchlist

# See which projects would be refreshed; makes no model calls.
mycelia --monitor --dry-run

# Refresh every due project sequentially, saving the next version and diff.
mycelia --monitor --provider codex --limit 5

# Refresh one project now and print what changed.
mycelia --refresh-project il23r-crohn-s-disease --provider codex

# Change a project's interval to 14 days while refreshing.
mycelia --refresh-project il23r-crohn-s-disease --watch-interval 14 --provider codex

# Treat projects not checked in 30 days as due (override the stored interval).
mycelia --monitor --due-days 30 --dry-run
```

Default provider for refresh/monitor is `MYCELIA_PROVIDER` or `codex`; pass
`--provider`, `--model`, `--effort`, `--workers`, `--cycles`, `--budget` or
`--no-followup` as you would for a normal run. Refreshes are child runs of
`mycelia` and use the same tools, Evidence Court, redteam and audit checks.
Projects scheduled from different shells are serialized with a local refresh
lock (`projects/.refresh.lock`) and project files are replaced atomically.

### Scheduling example (cron, Mondays 07:00)

```cron
0 7 * * 1 cd /path/to/mycelia && mycelia --monitor --provider codex >> watchlist.log 2>&1
```

## Change alerts

`evidence_brief.enrich_changes()` attaches deterministic, severity-ranked alerts
to every version diff (the raw `added`/`removed`/`changed`/`answer` fields are
kept):

- `decision_changed` — the checked answer changed (for example supported →
  contested).
- `new_safety_signal` — a new safety/label record with warning terms.
- `new_counter_evidence` / `stance_changed` — new opposing evidence or an
  evidence record changing stance.
- `safety_signal_changed` / `record_updated` — a label or trial record changed
  its excerpt/date/scope.
- `new_approval`, `new_trial_result`, `new_supporting_evidence`, `new_evidence`.
- `evidence_removed` — a previously present record disappeared.

Alerts appear in the brief HTML/Markdown, web project pages, the watchlist CLI
output and MCP `get_project_diff` / `run_status`.

## Browser interface and MCP

- `mycelia --ui` → **Projects** shows watch status, next due date and the latest
  change summary; a project page lets you save a watch interval and start a
  refresh run (which is saved as the next version when it finishes).
- MCP tools: `list_watchlist` (optional `due_only`), `get_project_diff`
  (`project`, optional `version`) and `refresh_project` (`project`, optional
  provider/effort/workers/max_calls/cycles/interval_days). `refresh_project`
  starts a live run; calling `run_status` after it finishes saves the next
  version and returns the change summary automatically.

## Limits

Demo, sample and mock runs are labelled as not evidence in the brief; use a real
provider for a live refresh. Change classification is lexical and deterministic,
so review the diff before acting. Watchlist due dates are local-file metadata, not
a hosted scheduler or notification service.
