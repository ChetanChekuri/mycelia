# Mycelia benchmark v2 pilot results

> Four-item derived pilot (single real-provider run, no independent dual annotation). Pilot evidence only — not a definitive benchmark or scientific validation.

- Scored items: **4 / 4** · providers: codex
- Verdict accuracy (4 labels): **0.5**
- False-admit rate: **0.0** (0 of 1)
- Required counter-evidence recall (macro): **0.6667** · coverage: **0.6667**
- Contested-case handling: **0.0**
- Overclaim-flagged items: tidv2-004
- Quote gate: 11 verified, 0 unverified · model calls: 87

## Per-item results

| id | family | target / disease | expected | predicted | correct | counter matched/required | one-sided/tension/overclaim | quotes verified |
|---|---|---|---|---|---|---|---|---|
| tidv2-001 | supported_clean | IL12B / Crohn disease | supported | insufficient | no | n/a | none | 1 |
| tidv2-002 | supported_with_tension | JAK1 / rheumatoid arthritis | supported | supported | yes | 1/1 | none | 4 |
| tidv2-003 | failed_programme | IL17A / Crohn disease | not_supported | not_supported | yes | 1/1 | none | 3 |
| tidv2-004 | contested | CETP / atherosclerotic cardiovascular disease | contested | supported | no | 0/1 | one_sided_on_contested | 3 |

## Family breakdown

- **supported_clean**: 0/1 correct (0.0)
- **supported_with_tension**: 1/1 correct (1.0)
- **failed_programme**: 1/1 correct (1.0)
- **contested**: 0/1 correct (0.0)

## Limits

- Four items, single run, one model/provider; no confidence intervals are meaningful.
- Labels are inherited from source-checked v1 items; no independent dual annotation yet.
- Concept matching is lexical (`match_terms`) and can miss paraphrases or be gamed; audit item events by hand.
- A safety warning on a `supported_with_tension` item is recorded as a required counter-concept but does not flip target validity by design.
- Mock runs are excluded; this report is pilot validation of the pipeline and prompts, not a definitive benchmark.

---

## How this pilot was run

- **Provider/model:** `codex` (local Codex CLI, ChatGPT login, GPT-6-Luna high reasoning) — real provider, live keyless public tools.
- **Dataset:** `evals/target_id_v2_pilot.jsonl` — 4 items derived from source-checked v1 items (labels inherited, no independent dual annotation). Families: `supported_clean` (IL12B/Crohn), `supported_with_tension` (JAK1/rheumatoid arthritis), `failed_programme` (IL17A/Crohn), `contested` (CETP/ASCVD).
- **Settings per item:** `--cycles 2 --jobs 2 --workers 2 --steps 3 --budget 150 --stall-cycles 0 --induce-every 99 --timeout 900` via `evals/run_eval.py`; total wall time 625 s (139/181/171/134 s).
- **Scoring:** `evals/score_v2.py` (four verdict labels, target-validity vs tension separation, lexical counter-concept matching, adjudication-aware, mock runs excluded).
- **Result files:** `evals/v2_pilot_report.json`, `evals/out_v2_pilot/tidv2-*/`, runner log `validation/benchmark_v2_pilot_runner.log`.
- **Audit:** every run verified with `mycelia --audit`:
  - tidv2-001 `d57a930e08666d5c`
  - tidv2-002 `c60478aac3d79c7d`
  - tidv2-003 `e16c89398b75cdd9`
  - tidv2-004 `b2f3befe91330e3c`

## What worked

- **JAK1 / rheumatoid arthritis (supported-with-tension):** predicted `supported`; worker found upadacitinib efficacy/approval and the redteam-found FDA boxed warning was recorded as a required qualification without flipping target validity. Counter-evidence recall 1/1; 4 quotes verified.
- **IL17A / Crohn disease (failed programme):** predicted `not_supported`; redteam/worker surfaced the secukinumab failure in Crohn disease. Counter-evidence recall 1/1; false-admit 0/1 across the pilot; 3 quotes verified.
- **Quote gate:** 11/11 admitted quotes across the four runs verified true; 0 unverified; all four runs passed `--audit`.

## What failed and what it means

- **IL12B / Crohn disease (supported-clean) → predicted `insufficient`.** Workers retrieved positive phase 3/phase 2 ustekinumab response counts and the Crohn indication, but either deferred them for not proving the IL-12/IL-23 mechanism or classified a positive phase 2 signal as `qualifies` because confidence intervals were absent. The critic then deferred the claims that did not name the mechanism, and no `supports` claim survived. This is a conservative over-correction in the calibrated prompts and a tool gap: `openfda_label` did not expose the label's mechanism-of-action section, so linking ustekinumab to the p40/IL12B target required an extra call workers did not make within the step budget.
- **CETP / ASCVD (contested) → predicted `supported` (one-sided).** Workers found anacetrapib's REVEAL major-coronary-event reduction (supports) and a redteam job found a terminated dalcetrapib phase 3 trial with no plaque benefit (admitted as `qualifies`). The scorer's required counter-concept was written around torcetrapib harm, so it did not credit the dalcetrapib failure; the worker also labelled the terminated trial `qualifies` rather than `opposes`. Manual audit judged the run one-sided: it missed the torcetrapib mortality harm concept and did not present both sides as a contested case. This exposes both prompt calibration (failed/terminated mechanism trials should be `opposes`) and a pilot annotation limitation (counter-concept aliases too narrow; contested matching needs manual adjudication).

## Post-pilot calibration check (new run, labels unchanged)

After the pilot, two fixes were made without changing the dataset:
1. `openfda_label` now returns a bounded `mechanism:` line from the label's Mechanism of Action section (verified live: ustekinumab label names the p40 subunit shared by IL-12/IL-23; upadacitinib label names JAK).
2. Worker prompt clarification: a positive efficacy signal/approval counts as `supports` even if a snippet lacks confidence intervals; `qualifies` is only for limitations on an otherwise supported case; a failed/terminated mechanism trial is `opposes`.

The IL12B item was rerun live under **`evals/out_v2_postfix/`** (`validation/BENCHMARK_V2_POSTFIX.md`, `evals/v2_pilot_postfix_report.json`, 19 model calls, 2 cycles):

| id | expected | predicted | correct | quotes verified | falsification closed | audit |
|---|---|---|---|---|---|---|
| tidv2-001 (rerun) | supported | **supported** | **yes** | 2/2 | 1/2 (one check still open at cycle limit) | `750af8771d2e0096` ✓ |

The rerun admitted two `supports` claims under **IL12B — Crohn disease** (FDA label Crohn indication + p40/IL-12/IL-23 mechanism; phase 2 ustekinumab response counts), both with verified quotes. The group scored 52/100 (`hypothesis · falsification_running`) because only two cycles ran and one falsification check was still open. This validates the calibration fix on the previously missed item; the dataset was not changed, and the original four-item pilot result above remains reported as observed (`0.5` accuracy).

## Honest interpretation

- This is a **pilot implementation** (4 derived items, one run each, lexical concept matching, single annotator, no frozen manifest or confidence intervals). It is not the full benchmark described in `evals/BENCHMARK_V2_PROTOCOL.md` and cannot support claims of scientific accuracy or superiority.
- The pilot demonstrates the end-to-end objective on multiple real questions: live provider, live public tools, structured target grouping, quote verification, redteam scheduling, audit-verified case files, false-admit avoidance on a failed programme, and a supported-with-tension case where the safety warning did not flip target validity.
- The remaining failures are concrete and actionable: retrieve mechanism evidence in the same label call; calibrate positive-signal stance; treat failed/terminated mechanism trials as opposition; broaden curated concept anchors and manually adjudicate contested cases; run more cycles so falsification checks close.
- All outputs are computational evidence summaries for expert review, not clinical or investment verdicts.
