# Mycelia evals

First scored evaluation: **target identification, v1**. This is a small set built
from public knowledge. It is a smoke-level accuracy check, not a benchmark.

## What it measures

Given a goal like "Is there clinical evidence that TNF is a valid drug target for
Crohn disease?", does Mycelia's critic-admitted record reach the right verdict
(`supported`, `not_supported`, `unclear`)?

`target_id_v1.jsonl` has 40 items: 24 supported (approved drug acting on the
target for that indication), 11 not_supported (failed or withdrawn programmes,
and 2 implausible pairs), 5 unclear. Each item lists its evidence (drug and
ChEMBL id, PMID, NCT id) and `source_checked`. 28 items are source-checked: a
lookup confirmed the ChEMBL mechanism and approved indication, or that the cited
PMID exists and says what we state. The 12 others are not checked. Their notes
say what is unverified (e.g. ChEMBL indication search returned no rows for some
approved drugs, so the approval rests on public label knowledge; for two items
the trial registration was verified but not its outcome). UniProt accessions were
checked against UniProt for all targets.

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

## Run

```
# smoke test, no API key (still calls public databases)
python3 evals/run_eval.py --provider mock --cycles 1 --limit 1

# real run
python3 evals/run_eval.py --provider <p> --cycles 4 --budget 1.0
python3 evals/run_eval.py --only tid-001,tid-030     # specific items
python3 evals/run_eval.py --dry-run                  # print commands

python3 evals/score.py --md evals/report.md --json evals/report.json
```

Runs are sequential and go to `evals/out/<id>/<run dir>/` (git-ignored). Items
with a finished run (a `run_stop` event) are skipped; `--force` reruns. The scorer
reads the newest run dir per item and checks the `run_start` goal equals the item
goal.

## Add items

Append a JSON line to the jsonl with: `id` (unique), `goal`, `disease`,
`target` (`{"symbol","uniprot"}`), `expected`, `evidence` (1 to 3 real
references; never invent PMIDs or NCT ids), `notes`, `source_checked` (true only
if a lookup confirmed the references), and `target_aliases` / `disease_aliases`
(synonyms the scorer matches in finding text). Name the version in the filename
(`target_id_v2.jsonl`) when changing labels, so scores stay comparable.
`python3 -m unittest tests.test_evals` validates the schema.
