# Mycelia

A perpetual, steerable agent harness for computational drug discovery.

You give it one goal. It opens a frontier of research questions, runs them in
parallel across public biomedical databases with cheap models, gates every
result through a verifier, and keeps going until you stop it. You steer it
mid-run without restarting.

**Working name — check trademark availability before using it publicly.**

---

## Quickstart

No dependencies. Python 3.10+. On this machine the interpreter is `py`.

```powershell
py -m mycelia --provider mock "find a tractable small-molecule target for Crohn disease"
```

The mock provider needs no API key. The control flow, the tool registry and the
database calls are all real; only the reasoning is fake. It is there so you can
watch the loop work before spending anything.

With a real cheap model:

```powershell
$env:DEEPSEEK_API_KEY = "sk-..."
py -m mycelia --provider deepseek --workers 8 --budget 2 "find a tractable small-molecule target for Crohn disease"
```

See the registry and which tools are gated behind a GPU or a licence:

```powershell
py -m mycelia --list-tools
```

Providers: `mock`, `deepseek`, `groq`, `together`, `openrouter`, `openai`,
`ollama`, `anthropic`. Anything OpenAI-compatible works via
`MYCELIA_BASE_URL` + `MYCELIA_API_KEY` + `MYCELIA_MODEL`.

### Installing it

Running from a clone needs no install at all. To put `mycelia` on your PATH:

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

58 tests, no network, under a second. They cover argument validation, the
steering queue's ordering guarantees, JSON salvage from sloppy model output,
and the critic's deterministic gates.

---

## Steering it while it runs

Type at any time. Input is queued and applied at the next cycle boundary, so it
never lands mid-tool-call and never gets lost.

| you type | effect |
|---|---|
| `any text` | a nudge, consumed by the next planning turn |
| `/focus <subject>` | pins the frontier; matching questions are boosted, others decay |
| `/constrain <rule>` | a standing rule injected into every future prompt |
| `/ask <question>` | answered from the blackboard only, without disturbing the loop |
| `/pause` `/resume` | hold at the next cycle boundary |
| `/status` | cycles, jobs, spend, critic stats, in-flight work |
| `/board` `/cands` `/skills` `/questions` | the record so far |
| `/tools` | what each role can see |
| `/report` | write `report.md` now |
| `/quit` | stop and write the report |

---

## What it is made of

```
mycelia/
  cli.py          terminal app: rendering, commands, the input loop
  ui.py           colour, non-blocking keyboard, sticky bottom prompt
  loop.py         the perpetual cycle and parallel dispatch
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
    compute.py    sandboxed Python (off by default)
    http.py       caching, retry, per-host rate limiting
docs/ARCHITECTURE.md   the research: what a harness needs, and why this shape
web/index.html         the landing page
```

Every run writes to `runs/<timestamp>/`:

- `events.jsonl` — append-only log of everything, fully reconstructible
- `report.md` — admitted findings with provenance, candidates, induced skills,
  and the caveats

---

## The design in one page

**Perpetual.** The loop maintains a frontier of open questions. A finished job
mutates the frontier rather than ending the run. Drug discovery has no done
state, so neither does this.

**The orchestrator has no science tools.** It plans and nothing else. Small,
stable context is what cheap models need.

**Workers are role-scoped.** Tool-selection accuracy falls as a registry grows,
so a literature worker sees 5 tools and a chemistry worker sees 9. Never 23.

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

15 of 23 work right now with no key and no install, against APIs verified
reachable on 2026-12-10:

Open Targets (disease→target association, tractability), UniProt, RCSB PDB,
AlphaFold DB, ChEMBL (targets + measured IC50/Ki/EC50), PubChem, PubMed,
Europe PMC, bioRxiv, ClinicalTrials.gov v2, plus local SMILES validation,
Lipinski/Veber filtering and a reactive-substructure pre-screen.

8 are registered as **unavailable** rather than hidden, each with the exact
install command: AutoDock Vina, Boltz-2, ADMET-AI, DiffSBDD, AiZynthFinder,
fpocket/P2Rank, PDBFixer/Meeko. The planner can see that the capability exists
and is blocked, so it routes around it instead of inventing a number.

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
