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

`target_id_v2_holdout.jsonl` is a held-out set of 20 items written after the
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
- **Structured stance with keyword fallback** (see the docstring in `score.py`).
  Since the Evidence Court update, findings can carry a structured stance
  (`supports` / `opposes` / `qualifies` / `context`) and claim fields. The
  scorer uses the declared stance when present: `opposes` is contradicting,
  `supports` is supporting, and `qualifies` / `context` are neutral. For older
  logs without a stance it falls back to the v1 keyword rule, which misses
  paraphrases and can misread negation. Relevance still requires target and
  disease aliases (including structured claim fields). Audit per-item tables by
  hand: a structured stance records what the worker declared, not whether the
  critic interpreted the primary source correctly. A live falsifier can also
  add admitted `opposes` claims, so inspect the `contradicting` IDs on any real
  run before interpreting a score.
- 40 items is too few for tight error bars. Targets are well-known ones, so a
  model may answer from memory instead of tools. Positives outnumber negatives.
- Expected labels reflect the state of knowledge when written, and unclear items
  are judgment calls.

## Benchmark v2 pilot (falsification-first)

`target_id_v2_pilot.jsonl` is a four-item derived pilot (labels inherited from
source-checked v1 items; no independent dual annotation yet) covering
`supported_clean` (IL12B/Crohn), `supported_with_tension` (JAK1/rheumatoid
arthritis), `failed_programme` (IL17A/Crohn) and `contested` (CETP/ASCVD).
`score_v2.py` uses four verdict labels (`supported`, `not_supported`, `contested`,
`insufficient`), distinguishes target-validity support from safety/tension
qualifications, checks required counter-evidence concepts, contested handling,
quote verification and false admits, and excludes mock-provider runs. The full
protocol is in `BENCHMARK_V2_PROTOCOL.md`.

```sh
python3 evals/run_eval.py --items evals/target_id_v2_pilot.jsonl \
  --out evals/out_v2_pilot --provider codex --cycles 2 --jobs 2 --workers 2 \
  --steps 3 --budget 150 --stall-cycles 0 --induce-every 99 --timeout 900
python3 evals/score_v2.py --items evals/target_id_v2_pilot.jsonl \
  --runs evals/out_v2_pilot --md validation/BENCHMARK_V2_PILOT.md \
  --json evals/v2_pilot_report.json
```

This is pilot validation of the pipeline and calibrated prompts, not a
definitive benchmark. Results for that earlier four-item pilot are recorded in
`validation/BENCHMARK_V2_PILOT.md`.

## Frozen benchmark v2 (8 items, 2026-12-19)

`target_id_v2.jsonl` is the expanded, adjudicated 8-item set; its SHA-256 and
counts are in `target_id_v2_manifest.json` (frozen 2026-12-19). Two
independent-context annotator sessions agreed on all 8 verdicts and families
(Cohen's κ = 1.0); their JSON outputs and the adjudicator's final record are in
`evals/annotations_v2/`. Annotators are independent AI agent sessions, not
external human domain experts. The memory-only baseline (`baseline_memory.py`)
and no-redteam ablation (`run_eval.py --no-falsify`) compare against the full
harness. Results: `validation/BENCHMARK_V2_FROZEN.md`.

```sh
python3 evals/freeze_v2.py --items evals/target_id_v2.jsonl \
  --manifest evals/target_id_v2_manifest.json --freeze-date 2026-12-19
python3 evals/run_eval.py --items evals/target_id_v2.jsonl \
  --out evals/out_v2_frozen --provider codex --cycles 2 --jobs 2 --workers 2 \
  --steps 3 --budget 150 --stall-cycles 0 --induce-every 99 --timeout 900
python3 evals/score_v2.py --items evals/target_id_v2.jsonl \
  --runs evals/out_v2_frozen --md validation/BENCHMARK_V2_FROZEN.md \
  --json evals/v2_frozen_report.json
python3 evals/baseline_memory.py --items evals/target_id_v2.jsonl \
  --out evals/out_baseline_memory --provider codex
```

## Frozen benchmark v2.1 extension (14 items, 2026-12-19)

`target_id_v2_1.jsonl` keeps the original 8 frozen v2 lines unchanged and adds
6 less prior-leakage items (`v2p-009`–`v2p-014`: TSLP/asthma, EZH2/follicular
lymphoma, FGFR2/cholangiocarcinoma, IDH1/AML, LOXL2/IPF and TREM2/Alzheimer's).
Two independent-context annotator sessions agreed on all 6 new verdicts and
families (κ = 1.0; artifacts in `evals/annotations_v2_1/`; AI sessions, not
external human experts). The manifest is `target_id_v2_1_manifest.json`
(SHA-256 `c26cd0a2…`). The 6-item extension subset scored **6/6** on a single
real-Codex run (0 false admits, 1.0 counter recall, 1.0 contested handling,
18/18 quotes verified, 6/6 audits verified); the memory-only baseline scored
5/6. Results and limits: `validation/BENCHMARK_V2_1.md`.

Note on naming after merging `origin/main`: the older held-out 20-item file
was renamed `target_id_v2_holdout.jsonl` to avoid colliding with the frozen
benchmark `target_id_v2.jsonl`. The merged `evals/run_eval.py` now writes the
identified-attempt layout (`<out>/<config key>/<item>/r<k>/attempt-<n>/`);
`evals/score_v2.py` reads both that layout and the legacy layout used for the
frozen outputs. The v2 pilot/v2/v2.1 frozen outputs keep their original
legacy layout.

## Held-out 20 comparison (2026-12-19)

`target_id_v2_holdout.jsonl` (20 source-checked items: 7 supported, 7 not_supported,
6 unclear) was evaluated with the merged runner on Codex `gpt-6-luna` high:
`no_tools` memory baseline **19/20 (95%)**, `plain_agent` 14/17 scored (3 partial,
70% overall), full harness **14/20 (70%)** with 0/7 false-admits and all 20 runs
audit-verified. The memory baseline's near-perfect score shows strong prior leakage
on this set; the harness's misses and fixes are in `validation/BENCHMARK_HOLDOUT_20.md`.
Config keys: mycelia `1e443c7006d2`, plain_agent `77b7a16da4d9`, no_tools `ca972fa3df42`.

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
`--effort` are passed to mycelia only when given. `--mode` is `mycelia`, `plain_agent`
or `no_tools` (next section).

### Comparison modes

The same question can be answered three ways, scored the same way:

- `mycelia`: the full harness (planner, workers, critic, conclusion step).
- `no_tools`: one model call, answering from memory. `{"answer","statement","citations","blocking"}`.
- `plain_agent`: the same model with the union of the tools Mycelia's literature,
  target and clinical workers get, in a simple loop of at most `--steps` model
  calls (default 8), then the same JSON. One tool call per step, as in Mycelia's
  worker. No planner, critic or blackboard.

Both baselines run in a subprocess (`python -m evals.baselines`, from the repo root,
so timeout, `runner.log` and the manifest work as for mycelia) and write
`events.jsonl` straight into the attempt dir: `run_start`, `configuration`,
`tool_call`s, `conclusion` (answer, statement, for/against empty, blocking, status
`accepted`, `citations` = the sources the model cited), `usage` (calls, tokens,
`usage_kind` reported or estimated, provider usage if sent) and `run_stop`.
`--cycles` does not apply to them and is left out of their config key; `--steps`
is in the key for `plain_agent`.

Step cap: a plain_agent that has not answered after `--steps` calls ends with
`run_stop` failed false and no conclusion, status `partial`, not scored. Nothing
forces a final answer, so a cap hit counts against completion rate. A spent budget
is also `partial`. The prompt tells the model its step limit.

Differences to keep in mind: the baselines' answers are the model's raw answer.
Mycelia's conclusion step downgrades `supported` to `unclear` when the model names
a blocking problem or cites no admitted finding; the baselines get no such rule.
The answer definitions are copied from Mycelia's conclusion prompt, so edit both
together. The mock provider ends baselines as `partial` (it does not write answers).

Reproduce a 3-way comparison (same items, provider, model, effort and budget; one `--out`):

```
python3 evals/run_eval.py --out evals/out --provider anthropic --model <m> --effort high --budget 1.0 --mode no_tools
python3 evals/run_eval.py --out evals/out --provider anthropic --model <m> --effort high --budget 1.0 --mode plain_agent --steps 8
python3 evals/run_eval.py --out evals/out --provider anthropic --model <m> --effort high --budget 1.0 --mode mycelia --cycles 4
python3 evals/score.py --runs evals/out --md evals/report.md --json evals/report.json --check-citations
```

`--check-citations` is optional and uses the network (see below).

### Metrics

Every scored attempt gets: `correct`, `serious_error` (answered `supported` where
expected is `not_supported` or `unclear`), `correct_uncertainty` (expected and
answered `unclear`), `decisive` (answer is not `unclear`), `completed`, `seconds`
(manifest), `calls`, `tokens_in`, `tokens_out` and `usage_kind`.

Usage: baselines write it in a `usage` event. For mycelia mode it is read from the
`run_stop` budget snapshot: `reported` if the provider gave token counts (no call
priced from an estimate), `estimated` if any call was estimated, `unavailable` if
there is no snapshot or no tokens. Codex and Claude plan runs report tokens like any
other provider; check `usage_kind` before comparing token counts across providers.

Per config (`metrics` in the JSON, each with numerator and denominator):

| metric | numerator / denominator |
|---|---|
| accuracy | correct / scored |
| serious-error rate | serious errors / scored (not only the not_supported and unclear items) |
| decisive coverage | decisive answers / scored |
| completion rate | scored (success) / all items |
| correct uncertainty | unclear answered unclear / scored items expected unclear |
| median seconds, median calls | over scored rows that have the value; `n` and `missing` reported |
| tokens per usable answer | total tokens of scored rows with usage / correct answers among those rows |

A missing value is missing, never zero: it is left out of medians and token totals
and counted in `missing`. Headline numbers use repeat r0 only.

Paired table: for each pair of configs with the same dataset sha256, the questions
both completed (success on r0), how many each got right, both right, only A right,
only B right (the discordant pairs) and neither. Counts only, no p-values. It is in
the Markdown and in `paired` in the JSON.

### Citations

`--check-citations` (default off, needs the network) extracts PMIDs, NCT ids, ChEMBL
ids and DOIs from each scored answer (the conclusion's `citations` and `statement`;
for mycelia also the findings it cites) and checks each exists: PubMed esummary,
`clinicaltrials.gov/api/v2/studies/<NCT>`, ChEMBL `chembl_id_lookup` (molecule or
target), `doi.org/api/handles`. Per answer: `citations_total` (distinct ids),
`citations_found`, `citations_missing` (the database says no such id),
`citations_unchecked` (lookup failed: unknown, not missing) and, for baselines,
`citations_unidentified` (cited strings with no id). Answers are cached in
`<--json or --md file>.citations_cache.json` (else `<runs>/citations_cache.json`);
failed lookups are not cached.

**Existence is not support.** A real PMID can say the opposite of the claim. Each
citation carries `support: null` in `citation_detail`, and
`citations.verify_support()` is the hook for a later model or human verifier.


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
(`target_id_v2_holdout.jsonl` / `target_id_v2.jsonl` benchmark) when changing labels, so scores stay comparable.
`python3 -m unittest tests.test_evals` validates the schema.

## Development set (`dev_v1.jsonl`)

25 questions for tuning and comparing setups. The final test is a separate
holdout, never used for tuning (see `HOLDOUT_PLAN.md`).

- **Labels:** 12 supported, 6 not supported and 7 unclear.
- **Categories:** easy, ambiguous, negative, recent (evidence after mid-2025) and
  obscure.
- **Each item has:**
  - `category` and `as_of`;
  - `sources`: PMIDs with short quotes, NCT ids, ChEMBL fields or regulator URLs,
    all checked on 2026-12-14;
  - `adjudication`: why the label was chosen;
  - `review`: every item is still pending the founders' scientist reviewer.
- **IL23R in Crohn's disease** (`dev-004`) is labelled on direct IL23R evidence only
  (`evidence_scope: direct`). Evidence on the IL-23 pathway, such as risankizumab on
  p19, is noted but does not decide the label.
- **Its variants:** a paraphrase (`dev-005`), a wrong disease (`dev-006`) and an
  ambiguous name, "p19" (`dev-007`, with `asked_as`).
- **Development cases kept from v1:** ITGB7, TACR1 and NGF. No v2 question is
  reused.

```bash
python evals/run_eval.py --items evals/dev_v1.jsonl --provider codex --mode mycelia --dry-run
```
