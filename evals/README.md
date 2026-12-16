# Mycelia evals

First scored evaluation: **target identification, v1**. This is a small set built
from public knowledge. It is a smoke-level accuracy check, not a benchmark.

## What it measures

Given a goal like "Is there clinical evidence that TNF is a valid drug target for
Crohn disease?", does Mycelia's critic-admitted record reach the right verdict
(`supported`, `not_supported`, `unclear`)?

How labels are decided (same rule as the conclusion step):

- `supported`: an approved drug acts on the target for this indication, or
  positive late-phase trials with no blocking problem.
- `not_supported`: trials of drugs on the target failed to show benefit, even
  if a safety problem was also reported, or the pair is implausible.
- `unclear`: benefit shown but blocked (clinical hold, stopped for safety,
  regulatory rejection or withdrawal, development discontinued), mixed
  results, or not enough evidence. Known side effects of an approved drug are
  not a blocking problem.

`target_id_v1.jsonl` has 40 items: 24 supported (approved drug acting on the
target for that indication), 11 not_supported (programmes whose trials failed
to show benefit, and 2 implausible pairs), 5 unclear. Each item lists its evidence (drug and
ChEMBL id, PMID, NCT id) and `source_checked`. 28 items are source-checked: a
lookup confirmed the ChEMBL mechanism and approved indication, or that the cited
PMID exists and says what we state. The 12 others are not checked. Their notes
say what is unverified (e.g. ChEMBL indication search returned no rows for some
approved drugs, so the approval rests on public label knowledge; for two items
the trial registration was verified but not its outcome). UniProt accessions were
checked against UniProt for all targets.

`target_id_v2.jsonl` is a held-out set of 20 items written after the
conclusion step was tuned on v1: 7 supported, 7 not_supported, 6 unclear. No
item repeats a v1 target and disease pair; TNF reappears on purpose, for heart
failure, where it failed. Every item is source-checked: ChEMBL for each approved
indication, and PubMed (PMID and DOI) for each failed or mixed trial. Labels were
fixed and committed before any run. Score v2 once and do not tune the harness on
it. Three of its unclear items (LPA, MYH7, IL1B) are judgment calls that a reader
could label differently; their notes say why.

Metrics (`score.py`): accuracy, confusion matrix, **false-admit rate** (items
expected `not_supported` where Mycelia says `supported`; the metric that matters
most), coverage (share of runs with a decisive verdict), precision when decisive,
cost per item (from `run_stop` / `cycle_end` budget events), per-item table.

## What it does not measure

- **Mock runs are meaningless.** The mock provider's reasoning and verdicts are
  simulated. Only a run with a real provider counts. The scorer prints a warning
  when it sees `mock`.
- **The verdict rule is a keyword heuristic** (see the docstring in `score.py`).
  Mycelia findings have no structured stance field, so stance is read from
  finding text. It misses paraphrases and can misread negation. Audit the
  per-item table by hand. A structured `stance` field on findings, or an LLM
  judge, would be better.
- 40 items is too few for tight error bars. Targets are well-known ones, so a
  model may answer from memory instead of tools. Positives outnumber negatives.
- Expected labels reflect the state of knowledge when written, and unclear items
  are judgment calls.

## Run

```
# smoke test, no API key (still calls public databases)
python3 evals/run_eval.py --provider mock --cycles 1 --limit 1

# real run, then resume: the same command skips cases that already succeeded
python3 evals/run_eval.py --provider <p> --model <m> --effort high --cycles 4 --budget 1.0
python3 evals/run_eval.py --only tid-001,tid-030     # specific items
python3 evals/run_eval.py --repeats 3                # repeats r0..r2 per item
python3 evals/run_eval.py --dry-run                  # print config key, layout, commands

python3 evals/score.py --md evals/report.md --json evals/report.json
```

Reproduce a result: check out the commit in `<out>/<key>/config.json`
(`harness.commit`, `dirty` should be false), then rerun with the same items file,
`--provider`, `--model`, `--effort`, `--cycles`, `--budget`. The same flags give
the same config key.

### Identity and layout

Each configuration gets a key: the first 12 hex digits of the sha256 of the JSON of
dataset (file stem and file sha256), provider, model, effort, cycles, budget,
harness (git commit and a `dirty` flag) and mode. Runs go to

```
<out>/<config key>/config.json
<out>/<config key>/<item id>/r<k>/attempt-<n>/manifest.json
                                              runner.log
                                              <mycelia run dir>/events.jsonl
```

Two providers (or models, budgets, commits) in one `--out` never collide. `r<k>` is
the repeat index (`--repeats N` gives r0..rN-1; r0 is always present). `--model` and
`--effort` are passed to mycelia only when given. `--mode` is `mycelia` for now;
`plain_agent` and `no_tools` are reserved and rejected until session 6.

`manifest.json` is written (atomically) with `status: "running"` before launch and
updated at the end with the final status, returncode, seconds and the mycelia run dir.

Statuses:

- `success`: `run_stop` with `failed` false and a `conclusion` event whose status is not `skipped`.
- `partial`: `run_stop` without a failure but no usable conclusion.
- `failed`: `run_stop` with `failed` true.
- `quota`: not a success and the log or error events mention "usage limit", "rate limit", "429" or "quota". The runner stops after one so it does not burn through the items; rerun later.
- `timeout`: killed after `--timeout` seconds.
- `crashed`: no `run_stop` at all.

Resume: a case slot with a success is skipped; otherwise the next attempt number is
used. Earlier attempts are never deleted or overwritten. `--force` adds a new attempt
even where a success exists. A lock file `<out>/<key>/.lock` (pid and start time) stops
two runners writing one config; a stale lock (dead pid) is taken over with a message.

### Scoring

`score.py` reads every config folder under `--runs`, one row per case slot (latest
successful attempt, else latest attempt). Per config it reports attempts, completed,
failed, quota, timeout, partial, crashed and unique cases. Accuracy and the other
metrics use success rows only and show their denominators. The headline uses repeat
r0 only; other repeats are listed, not weighted. Old folders
(`<out>/<item id>/<run dir>/events.jsonl`) are still read and labelled `legacy`.
`--json` carries all of it.

## Add items

Append a JSON line to the jsonl with: `id` (unique), `goal`, `disease`,
`target` (`{"symbol","uniprot"}`), `expected`, `evidence` (1 to 3 real
references; never invent PMIDs or NCT ids), `notes`, `source_checked` (true only
if a lookup confirmed the references), and `target_aliases` / `disease_aliases`
(synonyms the scorer matches in finding text). Name the version in the filename
(`target_id_v2.jsonl`) when changing labels, so scores stay comparable.
`python3 -m unittest tests.test_evals` validates the schema.
