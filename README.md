# Mycelia

A multi-agent harness for computational drug discovery.

Give Mycelia a goal. It opens questions, assigns parallel jobs, reviews the
results and writes a report. Runs continue until they reach a configured
limit or you stop them. You can leave a run alone or add directions as it works.

**Private software.** Access and redistribution require authorization.
See [LICENSE](LICENSE) and the [engineering review](docs/REVIEW.md).

## Quickstart

Install once with uv and Python 3.10 or newer.

```sh
uv tool install git+https://github.com/ChetanChekuri/mycelia.git
```

Then start Mycelia from any directory with one command.

```sh
mycelia
```

If your shell cannot find the command, run `uv tool update-shell` and open
a new terminal. For development, use `uv tool install --editable .` from
the checkout in place of the GitHub install.

Type a goal or press **Enter** at the empty prompt to launch the Study 17
sample using your ChatGPT plan. Ctrl+C exits without starting a run.

To try the offline walkthrough with synthetic records and simulated reasoning, use

```sh
mycelia --demo
```

The demo checks three sample records, automatically revisits one unresolved
question, saves a report and exits. The sample stays unchanged, so the recheck
adds no duplicate findings. No API key or network connection is needed.
For a single pass, add `--cycles 1`. To pause between passes, add `--step`.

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
remaining plan usage. Without a configured provider, Mycelia still uses mock
reasoning. Use `--demo` for a completely offline walkthrough.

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
redeploy it. After changing `web/`, run `vercel deploy --prod` from the
repository root. If the site moves to its own domain, update `og:url`,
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

Providers: `mock`, `codex`, `deepseek`, `groq`, `together`, `openrouter`, `openai`,
`ollama`, `anthropic`. Anything OpenAI-compatible works via
`MYCELIA_BASE_URL` + `MYCELIA_API_KEY` + `MYCELIA_MODEL`.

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

The offline suite covers terminal layout and input, automatic reporting,
worker counts, cancellation, steering, budget stops and review decisions.
The optional browser console checks run with `node --test tests/console.test.cjs`.
GitHub Actions (`.github/workflows/ci.yml`) runs both on Linux, macOS and
Windows with Python 3.10 and 3.13.

### Evaluation

`evals/` holds a first scored evaluation: 40 target–disease questions
(24 supported, 11 not supported, 5 unclear) built from public knowledge, 28 of
them source-checked. It is a small v1 check, not a benchmark. Run
`python3 evals/run_eval.py --provider <p>`, then `python3 evals/score.py` for
accuracy, a confusion matrix, false-admit rate, coverage and cost per item.
Mock-provider scores are meaningless because mock verdicts are simulated. The
verdict rule is a keyword heuristic over admitted findings, so audit the
per-item table by hand. See [evals/README.md](evals/README.md).

---

## During a run

The terminal accepts plain text. A direction applies to the next cycle if
one remains. In the offline demo, try `citations` to change the follow-up.
Leave the prompt empty to keep working automatically.

Type `/` to open the menu. Select with the arrow keys and press Enter.
Tab completes a command. Esc goes back.

| Control | Action |
|---|---|
| `/findings` | Select a record with ↑ or ↓. Press Enter for the source and review. |
| `/status` | View progress, worker counts and estimated spend. |
| `/pause` or `/resume` | Hold after the current cycle or continue automatically. |
| `/quit` | Stop, finish in-flight calls and save the report. |

Press **?** for shortcuts. **F1** through **F4** switch between activity,
workers, findings and questions. **PgUp** and **PgDn** scroll. While paused,
`/next` runs one cycle. Use `/help all` for advanced commands and
`mycelia --help-all` for all startup options.

The dashboard needs an interactive UTF-8 color terminal. Use `--plain` for a
scrolling transcript. Redirecting output or setting `NO_COLOR` also switches
to a transcript. Manual stepping requires interactive input and output.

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

`mycelia --mcp` serves Mycelia to Claude Code, Claude Desktop, Codex or any MCP client on your own computer; see [docs/MCP.md](docs/MCP.md).

---

## What it is made of

```
mycelia/
  cli.py          terminal app: rendering, commands, the input loop
  ui.py           terminal styles, input and command help
  dashboard.py    live transcript, keyboard navigation and record inspector
  demo.py         offline sample library and scripted reviews
  loop.py         cycle limits, parallel dispatch and automatic shutdown
  agents.py       orchestrator, worker, critic, skill inducer
  blackboard.py   artifacts, provenance, the question frontier, reporting
  steering.py     the directive queue
  llm.py          model client (OpenAI-compatible + Anthropic + mock), budget
  config.py       providers, pricing, limits
  tools/
    registry.py   role scoping and JSON-schema validation
    bio.py        evidence, target, structure, clinical
    chem.py       compounds, activity, cheminformatics
    stubs.py      GPU/licensed tools, registered as unavailable
    compute.py    optional Python execution without a security sandbox (off by default)
    http.py       caching, retry, per-host rate limiting
docs/ARCHITECTURE.md   the research: what a harness needs, and why this shape
web/index.html         website: agents, review, mock research console, film
web-noir/              earlier dark particle design (alternative, not deployed)
```

Every run writes to `runs/<timestamp>-<unique suffix>/`:

- `events.jsonl` — append-only questions, artifacts, decisions and run metrics
- `report.md` — admitted findings with provenance, candidates, induced skills,
  and the caveats
- `report.html` — the same report as one self-contained page with no
  JavaScript, light and dark themes and print styles. Each finding shows its
  review decision, reason, confidence and provenance, with sources linked to
  PubMed, ChEMBL, UniProt, PDB, ClinicalTrials.gov, DOI and similar records.
  All text from tools is escaped.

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
so a literature worker sees 5 tools and a chemistry worker sees 8. Never 23.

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
Findings that could not be grounded are marked as such in the report.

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

The default registry enables 15 of 23 tools. Network tools depend on upstream availability.

Open Targets (disease→target association, tractability), UniProt, RCSB PDB,
AlphaFold DB, ChEMBL (targets + measured IC50/Ki/EC50), PubChem, PubMed,
Europe PMC, bioRxiv, ClinicalTrials.gov v2, plus local SMILES validation,
Lipinski/Veber filtering and a reactive-substructure pre-screen.

Seven entries are placeholders for external tools. Installing their dependencies
alone does not enable them. Python execution is separately disabled by default.
Use `--list-tools` to inspect the current registry.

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

Parallelism buys coverage, variance reduction against a cheap deterministic
filter, and failure isolation. It does not make a weak model think. Those three
things are the whole claim.
