# Mycelia

**The Evidence Court for computational biology.** A self-falsifying multi-agent
harness that turns public biomedical evidence into decision-ready, auditable
dossiers.

Give Mycelia a goal. It opens questions, assigns role-scoped agents to parallel
jobs, checks every claim against its tool result, and schedules an adversarial
**redteam** pass for each admitted supporting claim (subject to run limits) that
searches for failed trials, safety warnings, contradictory genetics and
chemical liabilities. Counter-evidence is admitted alongside supporting
evidence. Every run produces a report, a
machine-readable evidence ledger and a decision dossier with an explicit
readiness score. A deterministic **quote gate** verifies verbatim spans against
the cited tool result, and an **expert adjudication** workflow records human
rulings that uphold, reject or narrow counter-evidence — with the full history
preserved. Runs continue until they reach a configured limit or you stop them;
you can leave a run alone or steer it while it works.

**Private software.** Access and redistribution require authorization.
See [LICENSE](LICENSE), the [Evidence Court design](docs/EVIDENCE_COURT.md)
and the [engineering review](docs/REVIEW.md).

## Quickstart

Prerequisites: Python 3.10 or newer and [uv](https://docs.astral.sh/uv/) for the
tool install below; the optional Node.js checks need Node. Live runs need either
the Codex CLI signed in to a ChatGPT plan (`codex login`), the Claude Code CLI
signed in to a Claude plan, or an API key for a configured provider.

Install once with uv and Python 3.10 or newer.

```sh
uv tool install git+https://github.com/ChetanChekuri/mycelia.git
```

**Access note.** This repository is private. The GitHub install command only
works for someone who already has repository access; there is currently no
public install available. For a local checkout use the editable install below
instead. The access mechanism for outside users is still a founder decision.

Then start Mycelia from any directory with one command.

```sh
mycelia
```

If your shell cannot find the command, run `uv tool update-shell` and open
a new terminal. For development, use `uv tool install --editable .` from
the checkout in place of the GitHub install.

With no provider configured, Mycelia uses the `mock` provider (simulated
reasoning; no model is called). To use a real model, pass `--provider codex`,
`--provider claude` or another configured provider as described below.

Type a goal or press **Enter** at the empty prompt to launch the Study 17
sample using your ChatGPT plan (this sets the provider to Codex; it is not a
recorded replay). Ctrl+C exits without starting a run.

To try the offline walkthrough with synthetic records and simulated reasoning, use

```sh
mycelia --demo
```

The demo checks three sample records, automatically revisits one unresolved
question, saves a report and exits. The sample stays unchanged, so the recheck
adds no duplicate findings. No API key or network connection is needed.
For a single pass, add `--cycles 1`. To pause between passes, add `--step`.

### See the Evidence Court on a real public-record case

`--showcase` builds a complete, offline decision dossier for a hard question:
**Should a new small-molecule programme target JAK1 for Crohn disease?** It uses
a bundled snapshot of real public records retrieved 2026-12-19 from Open Targets,
ClinicalTrials.gov, openFDA/DailyMed, ChEMBL, RCSB PDB, AlphaFold DB, Reactome,
STRING, UniProt, Human Protein Atlas, GWAS Catalog v2 and ClinVar. No model calls
or network requests are made when building it.

```sh
mycelia --showcase
mycelia --audit showcase/jak1-crohn
```

The bundled run in [`showcase/jak1-crohn/`](showcase/jak1-crohn/) concludes that
JAK1's biology is **corroborated across 10 supporting claims and 7 evidence
channels**, but the programme is **contested (75/100)** because of the FDA boxed
warning, broad tissue expression and post-market safety reports. It refuses to
call a contested programme "ready" and lists the decisions that would change
that. `--audit` replays `events.jsonl`, verifies the decision fields of
`evidence.json` and checks the report/dossier files against the SHA-256
`deliverables` manifest.

When a dossier is contested, an expert can record a ruling without editing any
log or dossier by hand:

```sh
mycelia --adjudicate showcase/jak1-crohn \
  --challenge find-0024 --ruling narrow \
  --note "Narrow to a differentiated safety-margin strategy with a measurable assay." \
  --reviewer "Dr. Reviewer"
mycelia --audit showcase/jak1-crohn
```

Rulings are append-only events: `uphold` keeps the objection in force,
`reject` excludes the challenge from the score (still shown), and `narrow`
turns it into a qualification. The dossier, reports and evidence ledger are
rewritten atomically, and the audit still verifies. (The bundled showcase run is
left unadjudicated at 75/100; the command above illustrates the workflow on a
copy or after you make it.)

![Mycelia automatically following up on a sample record](docs/terminal-activity.png)

[Command menu](docs/terminal-commands.png) · [Finding selection](docs/terminal-findings.png)

### Run the terminal film's example

With a recent [Codex CLI](https://developers.openai.com/codex/noninteractive/)
signed in via ChatGPT, start `mycelia` and press Enter on the empty prompt.
You can also launch the three-document review directly.

```sh
codex login status
mycelia --sample --step
```

At the pause, open `/findings`, select a claim with the arrow keys and press
Enter for the source excerpt. Press Esc and use `/quit` to save. Omit
`--step` to run once and exit automatically.

**This uses your ChatGPT plan.** The sample fixes the questions and the three
synthetic documents. Three workers read one document each and GPT-6-Luna
with high reasoning assesses each claim. A separate model call reviews each
assessment against its source. Wording and verdicts can vary. The sample
has no external data tools. Model requests go to OpenAI.

Codex handles your saved login. Mycelia checks the login type, sends prompts
on stdin to ephemeral Codex sessions and never copies credentials into the
project. If needed, run `codex login` and choose ChatGPT. Access to the
selected model and plan usage limits apply.

For other runs, `--provider codex` selects the same login and defaults to
one cycle. Those runs can use the normal registry and send goals and tool
excerpts to the model. Use `--cycles N` to change the limit. The local
`--budget` guard uses token weights and does not measure ChatGPT charges or
remaining plan usage. `--provider claude` uses the local Claude Code CLI sign-in
on a Claude plan and also defaults to one cycle. Without a configured provider,
`mycelia <goal>` still uses mock reasoning; the empty-prompt Enter shortcut
explicitly switches to the Codex sample. Use `--demo` for a completely offline
walkthrough.

### Website and other providers

Open [the website](web/index.html) directly, or serve only the web directory
with `python3 -m http.server 8020 --bind 127.0.0.1 -d web`. It is a single
yellow page in the style of the overview film: the three agents, the Study 17
review (Record link, Citations, Trial outcomes), a mock console and both cuts
of the film. In the console, type `/` for the command menu, try `/findings`
and click a record ID, or type `trial results` to recheck it. The console uses
a fixed sample in memory. It never connects to the Python harness, reads run
logs or starts external research.

[`web-noir/`](web-noir/index.html) keeps the earlier dark design, with its
scroll-driven particle film, recoloured to the yellow theme. It is a separate
design and is not deployed by `vercel deploy` from the repository root.

The site is live at https://mycelia-livid.vercel.app. `vercel.json` serves
`web/` as static files with no build step, and `.vercelignore` keeps everything
else off Vercel. It is deployed by hand with the Vercel CLI, so pushes do not
redeploy it. Production deploys need explicit approval before they are run.
Check which project a folder is linked to before deploying: do **not** run
`vercel deploy --prod` from the repository root (it ships the wrong tree). Use
the linked site worktree or project for previews, and only deploy production
with approval. If the site moves to its own domain, update `og:url`,
`og:image`, `twitter:image` and the canonical link in `web/index.html`.
The **Private access** button opens a waitlist form. Set
`data-waitlist-endpoint` on the `#waitlist` dialog in `web/index.html` to a
Formspree form URL. While it is empty, the form is disabled and shows
"Waitlist opens soon". The Content-Security-Policy in `vercel.json` only lets
the page send data to `https://formspree.io`; another form service needs its
host added to `connect-src` and `form-action`.

To use real public database tools with mock reasoning, run

```sh
mycelia --provider mock --cycles 2 "review the evidence for Crohn disease"
```

Outside demo, sample and Codex modes, runs have no fixed cycle count unless you set `--cycles`. By default it
stops after **five consecutive cycles without new source data**. Set
`--stall-cycles N` to change that threshold or `--stall-cycles 0` to disable
it. Use `/quit` to stop after in-flight calls finish. Mock findings and
verdicts are simulations.
For paid providers, `--budget` is an estimated stopping threshold.
Pricing depends on your configuration and usage reported by the provider.
Concurrent calls can exceed the threshold.

For a configured model provider on Windows, run

```powershell
$env:DEEPSEEK_API_KEY = "sk-..."
mycelia --provider deepseek --workers 8 --budget 2 "find a tractable small-molecule target for Crohn disease"
```

See the registry and which tools are gated behind a GPU or a licence:

```powershell
mycelia --list-tools
```

Providers: `mock`, `codex`, `claude`, `deepseek`, `groq`, `together`,
`openrouter`, `openai`, `ollama`, `anthropic`. `codex` uses the local Codex CLI
and ChatGPT plan; `claude` uses the local Claude Code CLI and Claude plan
(requiring the `claude` CLI installed and signed in). Both plan providers
default to one cycle unless `--cycles N` is passed. Anything OpenAI-compatible
works via `MYCELIA_BASE_URL` + `MYCELIA_API_KEY` + `MYCELIA_MODEL`, but still
needs a non-mock provider preset such as `--provider openai` or
`--provider deepseek`; `--provider mock` never calls a model endpoint.

### Installing it

Alternatively, install in a Python virtual environment with pip. On Windows use

```powershell
py -m pip install -e .
```

The only optional dependency is RDKit (`py -m pip install -e ".[chem]"`), which
improves structure handling. The chemistry tools detect it at import and fall
back to their own parser when it is absent.

### Tests

```powershell
py -m unittest discover -s tests
```

The suite runs without live external API calls, but "offline" means external
services are simulated or skipped: it still spawns subprocesses, loopback
servers and a pseudo-terminal, and some tests are skipped on non-POSIX systems
or when Node is absent. The baseline checkout has 546 tests. It covers terminal layout and input, automatic reporting,
worker counts, cancellation, steering, budget stops, review decisions,
adversarial falsification scheduling, the evidence ledger/readiness rubric,
dossier escaping, audit verification, verbatim quote-gate matching, expert
adjudication and latest-wins persistence, resume round-trips and the nine new
translational tools (with simulated HTTP). The optional browser console checks
run with `node --test tests/console.test.cjs`.
GitHub Actions (`.github/workflows/ci.yml`) runs the unit tests, demo smoke test
and install check on Linux, macOS and Windows with Python 3.10 and 3.13.

### Evaluation

`validation/` records live end-to-end evidence: an eight-cycle Codex run with
redteam, quotes, adjudication and verified audit (`validation/README.md`), a
calibrated JAK1/Crohn run (`validation/CALIBRATION.md`), and benchmark results.
The frozen 8-item benchmark v2 set (`evals/target_id_v2.jsonl`, manifest SHA-256
`0a772281…`, independent annotator agreement 8/8, κ = 1.0) is evaluated with
real-provider Codex, a memory-only baseline and a no-redteam ablation in
`validation/BENCHMARK_V2_FROZEN.md`. The frozen primary result was 5/8
verdicts with 0/3 false admits, 0.833 counter-evidence recall and 23/23 quotes
verified; a memory-only baseline scored 7/8, showing high prior leakage. The
hash-verified frozen dataset was not edited. Post-freeze diagnostic reruns with
the retrieval fixes fixed JAK1 (supported, 6/6 quotes verified), VEGFA
(contested, contested handling 1.0) and the PLA2G7 verdict (not_supported via a
negative genetic association; STABILITY trial-failure retrieval remained
budget-limited and the lexical match was manually flagged). The full harness
and memory-only tied at 0.75 on the 4-item ablation subset, so the subset is
not evidence that Mycelia beats memory-only. A 6-item
less-prior-leakage extension (`evals/target_id_v2_1.jsonl`, combined 14 items,
SHA-256 `c26cd0a2…`; independent-context annotators agreed 6/6, κ = 1.0) scored
**6/6** on a single real-Codex run (0 false admits, 18/18 quotes verified, all
6 audits verified) versus a memory-only baseline of 5/6
(`validation/BENCHMARK_V2_1.md`). A 20-item held-out 3-way comparison
(`evals/target_id_v2_holdout.jsonl`, source-checked in an earlier session; 7
supported, 7 not_supported, 6 unclear) scored Mycelia **14/20 (70%)** vs
`plain_agent` 14/17 scored (3 partial, 70% overall) and memory-only
**19/20 (95%)**: strong priors dominate this small set, so the harness did not
beat memory on raw accuracy, though it had 0/7 false admits and all 20 runs
passed audit. The original 20-item run is the only clean holdout score. Six
misses and post-run fixes are documented in `validation/BENCHMARK_HOLDOUT_20.md`;
single-item post-fix reruns are diagnostic only. That holdout is now burned
(used for failure analysis and prompt fixes), so it is contaminated for tuning
and future claims need a fresh frozen set. Labels were AI-annotated/source-checked
rather than externally human-reviewed. These are small results, not a definitive
external benchmark or accuracy claim. The planned 100+ item benchmark is not
built; see `evals/HOLDOUT_PLAN.md` (superseded by the actual 20-item holdout).

`evals/` holds a first scored evaluation: 40 target–disease questions
(24 supported, 11 not supported, 5 unclear) built from public knowledge, 28 of
them source-checked. It is a small v1 check, not a benchmark. Run
`python3 evals/run_eval.py --provider <p>`, then `python3 evals/score.py` for
accuracy, a confusion matrix, false-admit rate, coverage and cost per item.
Mock-provider scores are meaningless because mock verdicts are simulated. The
verdict rule uses structured stance when present with a keyword fallback for
older logs, so audit the per-item table by hand. See
[evals/README.md](evals/README.md).

---

## During a run

The terminal accepts plain text. A direction applies to the next cycle if
one remains. In the offline demo, try `citations` to change the follow-up.
Leave the prompt empty to keep working automatically.

Type `/` to open the menu. Primary actions come first, followed by every
other command (`/dossier`, `/adjudicate`, `/focus`, `/ask`, …); select with
the arrow keys and press Enter. Tab completes a command. Esc goes back.

| Control | Action |
|---|---|
| `/findings` | Select a record with ↑ or ↓; stance, quote-check and claim metadata are shown inline. Press Enter for the source, structured claim, verified quote and expert rulings. |
| `/dossier` | Print decision posture and save `dossier.md`, `dossier.html`, `evidence.json`. |
| `/adjudicate <id> <ruling> <note>` | Record an expert ruling (`uphold`, `reject`, `narrow`) on admitted counter-evidence. |
| `/status` | View progress, worker counts, falsification checks and estimated spend. |
| `/pause` or `/resume` | Hold after the current cycle or continue automatically. |
| `/quit` | Stop, finish in-flight calls and save the report. |

Falsification is on by default. It is disabled automatically in `--demo` and
`--sample`, and can be turned off with `--no-falsify`. After each real run,
`mycelia --audit <run-dir>` recomputes the evidence ledger from `events.jsonl`
and verifies the content hash and deliverables.

Press **?** for shortcuts. **F1** through **F4** switch between activity,
workers, findings and questions. **PgUp** and **PgDn** scroll. While paused,
`/next` runs one cycle. Use `/help all` for advanced commands and
`mycelia --help-all` for all startup options.

The dashboard needs an interactive UTF-8 color terminal. Long review reasons,
briefs and evidence rows wrap instead of clipping, falsification events
(`⚔ falsify`, `⚔ survived`, `⚔ challenge`) are first-class in the live feed and
status strip, and the final panel shows the conclusion, dossier path, audit id
and unresolved conflicts. Use `--plain` for a scrolling transcript.
Redirecting output or setting `NO_COLOR` also switches to a transcript.
Manual stepping requires interactive input and output.

---

## Browser interface

```bash
mycelia --ui
```

This opens Mycelia in your browser. Type a question and press Start, or try
the offline demo. The page shows the agents at work, each verdict as it lands,
critic scores, verdicts per cycle and spend, then links the report. Type in
the box under the charts to steer the next cycle. Pause and Stop work as in
the terminal.

Two looks: **playful** (yellow, the default) and **serious** (dark, with a
transcript and a prompt at the bottom that takes the same text and `/pause`,
`/stop`, `/report`, `/demo`, `/model NAME` and `/help`). Switch with the button
in the top corner of the playful page. `mycelia --ui --theme serious` starts
the serious version, which has no switch.

Under the spend gauge, a **Connected** panel lists what this computer can
reach: a signed-in Claude or ChatGPT plan, a local Ollama server, and each API
key that is set. Press "Check again" to run the checks once more. It reports
only what a provider actually publishes. No provider publishes how much of a
subscription plan is left or when it resets, so the panel never shows a plan
quota; OpenRouter and DeepSeek do publish a credit balance for an API key, and
those are shown. The panel carries no key, token, email address or
organisation name.

The page is served on 127.0.0.1 only. Every API call needs a token that is
embedded in the page, and requests from other hosts or origins are refused,
so other websites cannot start or steer a run. Code execution cannot be
enabled from the browser. `--port N` picks the port and `--no-browser` only
prints the address. Runs are saved in `./runs` as usual.

`web-app/` holds a hosted preview of the same page that replays a recorded
real run. Rebuild it with
`python scripts/build_app_site.py RUN_DIR TRANSCRIPT`, where TRANSCRIPT is the
`--plain` output of that run.

`mycelia --mcp` serves Mycelia to Claude Code, Claude Desktop, Codex or any MCP client on your own computer; see [docs/MCP.md](docs/MCP.md). It exposes 11 tools over stdio.

---

## Evidence Watchlist

Saved projects become living dossiers: refresh the same question on a schedule,
keep every brief version, and see exactly what changed.

```sh
mycelia --watchlist                         # projects, answers, due dates, latest change
mycelia --monitor --dry-run                 # what is due; no model calls
mycelia --monitor --provider codex          # refresh due projects, save new versions
mycelia --refresh-project <project-id> --provider codex
mycelia --refresh-project <project-id> --watch-interval 14 --dry-run
```

Each refresh runs the same live question, saves the finished run as the next
version and classifies the diff into deterministic alerts: decision changed, new
counter-evidence, new safety/label warning, new approval or trial result, changed
records, removed evidence. Projects default to a 7-day interval and can be
scheduled with cron, launchd or Task Scheduler; a local lock prevents overlapping
refreshes. The browser Projects view shows watch status and a **Save watch**
control, and MCP adds `list_watchlist`, `get_project_diff` and `refresh_project`.
See [docs/WATCHLIST.md](docs/WATCHLIST.md).

---

## What it is made of

```
mycelia/
  cli.py          terminal app: rendering, commands, --showcase, --audit
  ui.py           terminal styles, input and command help
  dashboard.py    live transcript, keyboard navigation and record inspector
  demo.py         offline sample library and scripted reviews
  loop.py         cycles, parallel dispatch, falsification scheduling, shutdown
  agents.py       orchestrator, worker, redteam, critic, skill inducer
  blackboard.py   artifacts, provenance, the question frontier, reporting
  evidence.py     evidence ledger/dossier + compact evidence records
  evidence_brief.py  reviewer brief exports (HTML/MD/CSV/JSON) and diff
  watchlist.py    evidence watchlist refresh and monitoring orchestration
  workers.py      worker sizing and call accounting
  brief.py        research-brief templates
  webui.py        local browser interface
  mcp_server.py   stdio MCP server
  showcase.py     curated public-record showcase builder
  cases/          bundled snapshot: jak1_crohn.json (retrieved 2026-12-19)
  steering.py     the directive queue
  llm.py          model client (OpenAI-compatible + Anthropic + mock), budget
  config.py       providers, pricing, limits
  tools/
    registry.py   role scoping and JSON-schema validation
    bio.py        evidence, target, structure, clinical
    chem.py       compounds, activity, cheminformatics
    translational.py  nine translational tools: ChEMBL mechanisms, ClinVar, GWAS, HPA, STRING, Reactome, openFDA label/FAERS/approvals
    stubs.py      GPU/licensed tools, registered as unavailable
    compute.py    optional Python execution without a security sandbox (off by default)
    http.py       caching, retry, per-host rate limiting
showcase/jak1-crohn/  prebuilt verified snapshot run (dossier, report, ledger, events)
docs/EVIDENCE_COURT.md  falsification protocol, rubric, worked example, limits
docs/WATCHLIST.md      watchlist schedules, change alerts, CLI/cron and MCP usage
docs/ARCHITECTURE.md   the research: what a harness needs, and why this shape
docs/INVESTOR_THESIS.md investor narrative, market context, roadmap and ask
investor/              one-pager, FAQ, demo script, deck (PPTX/PDF) and financial model
validation/            live runs, benchmark v2/v2.1 results, calibration and limits
web/index.html         website: agents, sample brief, review, mock console, film
web/thesis.html        public thesis and investor overview
web-noir/              earlier dark particle design (alternative, not deployed)
```

Every run writes to `runs/<timestamp>-<unique suffix>/`:

- `events.jsonl` — append-only questions, artifacts, decisions and run metrics
- `report.md` — admitted findings with provenance, candidates, induced skills,
  and the caveats
- `report.html` — the same report as one self-contained page with no
  JavaScript, light and dark themes and print styles. Each finding shows its
  stance, review decision, reason, confidence and provenance, with sources
  linked to PubMed, ChEMBL, UniProt, PDB, ClinicalTrials.gov, DOI and similar
  records. All text from tools is escaped.
- `dossier.md` / `dossier.html` — the decision memo: groups claims by
  target/object, separates supporting evidence from counter-evidence and
  qualifications, shows the transparent 0–100 readiness rubric, unresolved
  conflicts, expert adjudications, open questions and what would change our
  mind. No JavaScript or external assets; print-friendly.
- `evidence.json` — machine-readable ledger of claims, stances, verified
  quotes, sources, conflicts, expert rulings, rubric breakdown, method and a
  content hash (`audit_id`).

`--resume <run-dir>` (or `--resume latest`) continues a stopped run. It
replays `events.jsonl`, keeps appending to the same log and reports, carries
estimated spend over so `--budget` stays honest, and re-plans any jobs that
were in flight. With `--resume`, `--cycles N` is a total and must exceed the
cycle already reached. Demo runs resume in demo mode. A truncated last log line
from a forced kill is set aside with a warning. Logs written before resume
support was added are refused.

The first completed cycle saves a progress report. Longer runs refresh it
at cycle boundaries at least 60 seconds apart, when pausing after a cycle,
and on exit. Each successful save replaces the previous report atomically.
The event log remains available between saves.

---

## The design in one page

**Automatic stopping.** A cycle makes progress when an admitted or deferred
claim cites a new, nonempty tool result. Mycelia compares the tool name,
source, summary and returned data across this run. Rewording a claim,
changing a confidence score or opening extra questions cannot reset the
counter. A changed record at the same address can. The comparison is exact,
so incidental changes in source metadata can register as fresh data.

**Duplicate work.** Each plan drops duplicate jobs with the same role,
objective, success condition and question ID. When workers repeat the same
claim against identical data, the event log links the repeat to the original
record. Separate claims can still be reviewed against that record.
Use `/status` or the report to check distinct results and skipped repeats.

**Unattended operation.** Model requests back off after transient failures.
A numeric `Retry-After` longer than the configured request timeout ends the run.
HTTP 401 and 403 also end the run and signal failure. On POSIX, sending
SIGTERM to the CLI initiates a graceful stop and report save. In-flight
network calls can still take until their timeout. A forced kill can leave only
the last completed snapshot.

**The orchestrator has no science tools.** It plans and nothing else. Small,
stable context is what cheap models need.

**Workers are role-scoped.** Tool-selection accuracy falls as a registry grows,
so roles see only their own tools (5–19 of 38 available to each role; the
redteam falsifier sees 12), never the whole registry. `redteam` is a first-class
role alongside literature, target, structure, chem, clinical and compute.
Exact per-role counts are literature 13, target 19, structure 5, chem 12,
clinical 13, compute 0 and redteam 12; the registry has 38 registered tools
and 30 available (overlapping roles explain the per-role overlap).

**Hard gates before model gates.** Deterministic checks run first and cost
nothing: does the SMILES parse, is there a provenance record, is this a refusal
dressed as a finding, did the tool that produced it actually match anything. A
claim with no tool call behind it is rejected automatically. Only survivors cost
a model call. That is where the cheap-model economics actually come from.

That last check matters more than it sounds. A search returning zero rows is a
real answer to "what is there?", but it is not evidence for a positive claim,
and without a gate the loop will happily turn *"no PubMed hits for X"* into an
admitted finding about X — confidently empty, which is the most expensive kind
of wrong. Tools mark empty results at the source (`ToolResult.empty`), the flag
travels with the artifact, and the gate defers on it rather than spending a
model call to discover the same thing.

**Everything carries provenance.** `(agent, tool, params, source, timestamp)`.
Findings that could not be grounded are marked as such in the report. Workers
should also supply a short verbatim `quote` from the selected tool result: a
deterministic quote gate checks that the span occurs in that exact result
(case/whitespace/typography-normalised, on token boundaries) and the critic
rejects a finding whose quote cannot be found. Quotes are optional for legacy
and demo artifacts, but a supplied quote is never taken on trust.

**Adversarial falsification.** An ordinary critic checks whether a finding is
supported by its own source; it does not look for evidence *against* it. So
after each cycle, Mycelia queues a falsification question for every admitted
support claim (capped per cycle; the backlog is drained in later cycles, and a
grace cycle can be used when support is admitted in the last allowed cycle). The
loop injects a `redteam` job for open falsification questions even if the
planner forgets, but a run that stops at its cycle limit can still end with
checks unrun (the frozen VEGFA 2-cycle run is an example). The redteam worker is
instructed to search for terminated trials, regulatory warnings, contradictory
genetics or expression, and chemical liabilities. It may submit only grounded counter-evidence, with stance `opposes`
or `qualifies`; if the claim survives, it returns no finding and states what it
checked. The question closes only after the critic reviews the output. A raw
search result is never auto-harvested as a refutation. Counter-evidence is
admitted alongside the original claim, never silently overwritten.

**The Evidence Court.** Every finding can carry a structured stance
(`supports`, `opposes`, `qualifies`, `context`) and a claim
`{subject, predicate, object}`. The deterministic ledger groups claims by
subject/object, links challenges to their targets, counts independent evidence
channels and source domains, and computes a transparent 0–100 readiness score:
evidence breadth (30), triangulation (20), translational data (20),
falsification (20) and auditability (10). A group cannot be `diligence_ready`
while it is contested, qualified, un-falsified or under-evidenced. The dossier
states the exact blockers and next checks. This is a prioritisation aid, not a
probability of truth or a clinical verdict. See
[docs/EVIDENCE_COURT.md](docs/EVIDENCE_COURT.md).

**Expert adjudication.** A contested dossier is not a dead end. An expert can
record `uphold`, `reject` or `narrow` on any admitted `opposes`/`qualifies`
claim, either in-run with `/adjudicate` or offline with
`mycelia --adjudicate`. Rulings are append-only events with reviewer, rationale
and timestamp; the latest ruling wins. `reject` removes the challenge from the
score while leaving it visible, `narrow` treats it as a qualification, and
`uphold` leaves it in force — the group's readiness, conflicts, blockers and
decision are recomputed. The audit hash still verifies after adjudication.

**Skill induction.** The loop reads its own job history, writes reusable
procedure with an observable precondition, and a separate reviewer admits,
defers or rejects it. In the published work this is what took a cheap model
from 62.2% to 81.1% on affinity accuracy with no model change. See
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

**The planner is not trusted to be well-formed.** If it returns an unparseable
plan, the loop builds jobs directly from the frontier with no model involved, so
a malformed response cannot stall the run.

---

## Tools

The default registry registers 38 tools and enables 30 keyless tools. Network
tools depend on upstream availability.

- **Evidence retrieval:** PubMed, Europe PMC, bioRxiv/medRxiv, ClinicalTrials.gov v2
  (trial search, compact `clinicaltrials_study` records, and `clinicaltrials_results`
  for posted outcome values, final-timepoint analysis estimates and CIs), plus
  openFDA `fda_approvals`, `drug_label` and `pubmed_record` compact records
- **Target intelligence:** Open Targets (disease→target association, tractability),
  UniProt, Human Protein Atlas, STRING, Reactome, ClinVar, GWAS Catalog v2
- **Structure:** RCSB PDB, AlphaFold DB
- **Compound & mechanism:** ChEMBL targets, mechanisms/clinical phase and measured
  IC50/Ki/EC50, PubChem properties
- **Safety & regulatory:** openFDA drug labels (with indication-focused excerpts),
  FAERS adverse-event aggregates and Drugs@FDA approvals
- **Cheminformatics:** local SMILES validation, Lipinski/Veber filtering and a
  reactive-substructure pre-screen

Eight entries are unavailable by default: seven placeholders for external tools
requiring a GPU, a licence or a heavy install, plus `python_exec`. Installing a
placeholder's dependency alone does not enable it. Python execution is
separately disabled by default. Use `--list-tools` to inspect the current
registry.

The translational tools state their own limits in every result: ClinVar counts
are records, not patients; GWAS association is not causation; HPA expression is
not a toxicity verdict; ChEMBL phase is a registry annotation; FAERS report
counts are not incidence and do not establish causation; label excerpts are
bounded and the indicated section should be read in full.

RDKit is optional and detected at import. Without it, properties come from
PubChem rather than from a hand-rolled approximation, and the result says so.

---

## Security

`python_exec` is **off by default** and that is deliberate. A perpetual loop
driven by a language model, given the ability to execute generated Python, turns
a prompt-injected paper abstract into a code-execution path. Enabling it with
`--allow-code-exec` runs the child in an isolated interpreter with a timeout,
but it is **not a security sandbox**: no container, no seccomp, no egress
limits. For real use, run the whole harness in a container with no credentials
mounted. Read the note at the top of `tools/compute.py` first.

---

## Honest limits

It does not discover drugs. It produces computational hypotheses that a wet lab
must test. Docking scores correlate weakly with measured binding. ADMET
predictors have wide error bars and are only valid in-distribution. Nothing here
touches clinical attrition, which is where drug programmes actually die. There
is no accepted benchmark in this field — MolBench and PharmaBench were both
proposed by the authors of the systems they evaluate.

The readiness score is a transparent heuristic over critic-admitted claims, not
a probability of truth. It counts evidence channels and independence and can be
gamed by splitting one source into several claims; read the underlying evidence.
A passed falsification means the scheduled adversarial searches closed without
an admitted challenge, not that contradictory evidence does not exist.
`mycelia --showcase` is a curated snapshot of public records with deterministic
extraction and no model calls, not a live agent run. `mycelia --audit` is a
content-hash integrity check, not a cryptographic signature or scientific
validation.

Parallelism buys coverage, variance reduction against a cheap deterministic
filter, and failure isolation. It does not make a weak model think. Those three
things are the whole claim.
