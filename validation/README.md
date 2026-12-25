# Live end-to-end validation — Codex provider, JAK1 / Crohn disease

**Date:** 2026-12-19
**Provider:** `codex` (local Codex CLI, logged in via ChatGPT; model GPT-6-Luna, high reasoning)
**Question:** *Is JAK1 a valid drug target for Crohn disease?*
**Run directory:** [`live-jak1-crohn/20261219-105159-lxti8fo7/`](live-jak1-crohn/20261219-105159-lxti8fo7/)
**Final audit id:** `a283fb506ed3bdc9` — `mycelia --audit` verifies all six deliverables.

This is the first validation of the Evidence Court on a **live model provider with live public tools** rather than mocks or the curated snapshot. It used the user's ChatGPT plan through Codex; no API key was configured or copied into the repo.

> **Archived artifact caveats.** This directory is the report as produced on
> 2026-12-19 and has not been regenerated after later fixes. In particular:
> the archived redteam qualification `find-0033` still says "The label search
> did not find Crohn disease among the indications" (the pre-fix false
> negative from `openfda_label`); the possessive-label matching fix and the redteam
> prompt change are verified by unit tests, a live recheck (`matched True`) and
> the later calibrated run, not by rewriting this archived run. Also:
> `quotes_unverified: 0` is admitted-only — `find-0011` is a legacy
> auto-harvested context artifact with no quote and is not counted there; the
> deferred verdict for `find-0014` is not listed in any group's deferred IDs
> (6 of 7 deferred claims are listed); and the report prints "resumed 4x" while
> `events.jsonl` contains three explicit `resumed` events (the initial segment
> plus three resumes).

Follow-up after this run: prompt/claim calibration and a posted-results tool were validated in [`CALIBRATION.md`](CALIBRATION.md), and the four-question benchmark v2 pilot is recorded in [`BENCHMARK_V2_PILOT.md`](BENCHMARK_V2_PILOT.md). The frozen 8-item benchmark v2 with dual independent-context annotation, real-provider results, memory-only baseline, no-redteam ablation and post-fix diagnostic reruns is documented in [`BENCHMARK_V2_FROZEN.md`](BENCHMARK_V2_FROZEN.md) (comparison table: [`BENCHMARK_V2_COMPARISON.md`](BENCHMARK_V2_COMPARISON.md)). The 6-item less prior-leakage v2.1 extension (combined 14-item dataset) is in [`BENCHMARK_V2_1.md`](BENCHMARK_V2_1.md): single real-Codex run 6/6 with 18/18 quotes verified vs memory-only 5/6. The 20-item held-out 3-way comparison (`no_tools`, `plain_agent`, full harness) is in [`BENCHMARK_HOLDOUT_20.md`](BENCHMARK_HOLDOUT_20.md): Mycelia 14/20 vs plain_agent 14/17 scored (3 partial) vs no_tools 19/20, with failure analysis and post-run fixes.

## What was exercised

- Live planner, role-scoped workers (clinical, literature, redteam) and critic on the then-24 keyless public tools (25 enabled after the later posted-results tool).
- 8 cycles, 16 completed jobs, 93 model calls; run time reported by the harness: 606.4 s.
- 23 artifacts: 10 admitted, 7 deferred, 6 rejected.
- **Quote gate on live output:** 9 of 10 admitted claims carried a verbatim quote verified against the cited tool summary; 0 verified false. Quote verification is admitted-only: the one admitted artifact without a quote is the legacy auto-harvest `context` artifact `find-0011` from the first pre-fix run, and it does not appear in `quotes_unverified` because no quote was supplied. A verified quote is evidence of faithful extraction from that summary, not that the summary proves the whole claim.
- **Live redteam pass:** after structured supports were admitted, the loop queued a falsification check, injected a `redteam` job, and the redteam worker called `openfda_label`, `clinicaltrials_search` and `openfda_adverse_events`. The critic admitted a quote-verified qualification `find-0033` (FDA class boxed warning) against `find-0024` (CELEST extension publication).
- **Live expert adjudication:** `mycelia --adjudicate ... --challenge find-0033 --ruling narrow` appended `adj-0041`, rewrote the reports/dossier/ledger, and `--audit` still verified.
- **Dossier outputs:** 3 groups, 1 conflict, expert adjudication section, verified quotes, deferred evidence, 10 open questions, no JavaScript in HTML, CSP present.

## Final ledger summary (after adjudication)

```json
{
  "adjudications": 1,
  "admitted_claims": 10,
  "conflicts": 1,
  "contested_groups": 0,
  "diligence_ready_groups": 0,
  "effective_stances": {"context": 3, "opposes": 0, "qualifies": 6, "supports": 1},
  "falsification_closed": 1,
  "falsification_questions": 1,
  "groups": 3,
  "open_questions": 10,
  "quotes_unverified": 0,
  "quotes_verified": 9,
  "rulings": {"narrow": 1, "reject": 0, "uphold": 0},
  "sources": 8,
  "verdicts": {"admit": 10, "defer": 7, "reject": 6}
}
```

The qualified group (`upadacitinib — Crohn disease`) ended at **hypothesis · qualified · 26/100**, with the decision:

> Narrowed by expert adjudication. Advance only within the narrowed claim and target product profile, with a named mitigation and measurable assay.

This is deliberately not a "diligence-ready" result. The live planner and workers spent most of their cycles on trial existence, publication availability and narrow safety questions rather than assembling a decisive target-validity case. The rubric resisted overclaiming and surfaced the gaps instead. That is a useful validation of the guardrails, and it identifies the next product quality target: calibrating planner/worker prompts so a target-validity question produces a decisive, properly grouped claim rather than bookkeeping qualifications.

## Real failures found and fixed during this validation

1. **Workers could never close after using their last tool call.**
   With a 3-step cap, Codex made three tool calls and the loop ended without giving it a final turn to emit structured JSON, so the salvage path admitted a `context` artifact and no falsification was queued. Fixed in `Worker.run` (`mycelia/agents.py`): after the last tool call the worker gets one final turn with **no tools** and an explicit instruction to return the findings JSON. Regression test: `tests/test_falsification.py::WorkerClosingTurnTests::test_worker_gets_a_final_no_tool_turn_after_last_tool_call`.

2. **`--audit` failed on a resumed live run because open-question order depended on priority.**
   Resume intentionally does not persist priorities, so replaying an otherwise unchanged run reordered `open_questions` and failed the audit comparison. Fixed in `build_ledger`: open questions are sorted by immutable `(opened, id)`, not mutable priority. Regression test: `tests/test_evidence.py::ResumeRoundTripTests::test_open_question_order_is_stable_across_resume_and_priority_changes`.

3. **`openfda_label(indication="Crohn disease")` falsely reported "NOT FOUND".**
   The live label text says “Crohn’s disease”; the old substring match missed the possessive and the redteam summary repeated the false negative (the pre-fix text remains in the archived `find-0033`). Fixed with token/boundary matching that tolerates possessive `'s`/`’s` and punctuation (`mycelia/tools/translational.py::_indication_positions`). Regression test: `tests/test_translational.py::OpenFDATests::test_label_indication_matching_handles_possessives`. A live recheck returned `matched True` and the Crohn’s Disease section excerpt, and the later calibrated run matched the same label; this archived live report/dossier was not regenerated with the fix.

## Commands run

```sh
# 1. Initial live run (revealed the missing closing turn)
python3 -m mycelia --provider codex --cycles 2 --jobs 2 --workers 2 --steps 3 \
  --budget 50 --stall-cycles 0 --induce-every 99 --plain --no-color \
  --run-dir validation/live-jak1-crohn "Is JAK1 a valid drug target for Crohn disease?"

# 2. Resume with a larger budget; still too small before the closing-turn fix
python3 -m mycelia --resume validation/live-jak1-crohn/20261219-105159-lxti8fo7 \
  --provider codex --cycles 4 --jobs 2 --workers 2 --steps 5 --budget 100 \
  --stall-cycles 0 --induce-every 99 --plain --no-color

# 3. Resume after the closing-turn fix (structured claims + quotes admitted; falsification queued)
python3 -m mycelia --resume validation/live-jak1-crohn/20261219-105159-lxti8fo7 \
  --provider codex --cycles 6 --jobs 2 --workers 2 --steps 3 --budget 200 \
  --stall-cycles 0 --induce-every 99 --plain --no-color

# 4. Resume to run the queued redteam check (admitted challenge find-0033)
python3 -m mycelia --resume validation/live-jak1-crohn/20261219-105159-lxti8fo7 \
  --provider codex --cycles 8 --jobs 2 --workers 2 --steps 3 --budget 300 \
  --stall-cycles 0 --induce-every 99 --plain --no-color

# 5. Record the human ruling and verify the rewritten run
python3 -m mycelia --adjudicate validation/live-jak1-crohn/20261219-105159-lxti8fo7 \
  --challenge find-0033 --ruling narrow \
  --note "Narrow the tolerability claim: the 30-month CELEST extension does not remove the class boxed warning; carry the FDA label warnings as a safety qualification." \
  --reviewer "Live validation reviewer"
python3 -m mycelia --audit validation/live-jak1-crohn/20261219-105159-lxti8fo7 --no-color
```

Logs: [`logs/live_run.log`](logs/live_run.log), [`logs/live_resume.log`](logs/live_resume.log), [`logs/live_resume2.log`](logs/live_resume2.log), [`logs/live_resume3.log`](logs/live_resume3.log).

## Verification after fixes

```text
python3 -m unittest discover -s tests  -> Ran 546 tests ... OK
node --test tests/console.test.cjs     -> 3 pass, 0 fail
python3 -m mycelia --audit validation/live-jak1-crohn/20261219-105159-lxti8fo7 --no-color
  ✓ verified
  audit id   a283fb506ed3bdc9
  provider   codex · cycle 8
  ledger     10 admitted · 3 groups · 1 conflicts · 1 expert rulings · 1/1 falsification checks closed
  files      events.jsonl ok · report.md ok · report.html ok · dossier.md ok · dossier.html ok · evidence.json ok
```

## Honest limits of this validation

- One live run on one question, with a non-deterministic subscription model. It is validation evidence, not a benchmark or accuracy measurement.
- The run used the user's ChatGPT plan through Codex; usage limits apply and future runs may differ.
- Live public APIs can rate-limit or change; this run used keyless public endpoints.
- No scientific claim in the resulting dossier has been wet-lab validated. The adjudication is a recorded human ruling, not new evidence.
