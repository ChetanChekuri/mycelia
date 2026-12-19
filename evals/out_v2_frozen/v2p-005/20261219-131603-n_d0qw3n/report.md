# Mycelia run report

**Goal:** Is there clinical evidence that BACE1 is a valid drug target for Alzheimer disease?

Cycles: 2 · artifacts: 4 · skills induced: 0 · elapsed: 142.1s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 20 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 1 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Lanabecestat program stopped for futility  `find-0012`

The large lanabecestat early Alzheimer disease study was terminated after an independent assessment judged it unlikely to meet its primary endpoint, weighing against the BACE1–Alzheimer disease hypothesis.

- score: 0.96
- review: The excerpt identifies a large early Alzheimer disease lanabecestat trial as terminated after an independent assessment found it unlikely to meet its primary endpoint, which is material evidence against BACE1 as a target.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=Alzheimer+disease&intr=lanabecestat
- quote (verified against tool result): "An independent assessment concluded the trial was not likely to meet the primary endpoint"

## Other review decisions

- **reject** `find-0007` Verubecestat showed no cognitive benefit in prodromal Alzheimer disease — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0008` Lanabecestat phase 2/3 trial stopped for predicted lack of efficacy — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0011` Lanabecestat showed no consistent cognitive benefit — no tool call produced this — model assertion, not a retrieved fact

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
