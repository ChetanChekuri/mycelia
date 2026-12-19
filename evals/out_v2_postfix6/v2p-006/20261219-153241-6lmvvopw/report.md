# Mycelia run report

**Goal:** Is there clinical evidence that PLA2G7 is a valid drug target for stable coronary heart disease?

Cycles: 2 · artifacts: 5 · skills induced: 0 · elapsed: 122.0s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 20 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 10 open questions

**Distinct results supporting admitted or deferred claims** 1 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### STABILITY raw outcome counts do not establish efficacy  `find-0014`

In the STABILITY trial, the primary composite occurred in 769 participants receiving darapladib and 819 receiving placebo; a secondary major coronary events composite occurred in 737 and 814, respectively. These are raw counts without an effect estimate or statistical test, so they do not establish that darapladib improved outcomes or validate PLA2G7 for stable coronary heart disease.

- score: 0.87
- review: The cited results report raw event counts without an effect estimate or statistical test, so the claim appropriately limits what they establish about efficacy.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00799903
- quote (verified against tool result): "Placebo n=7904: 819 vs Darapladib n=7924: 769"

## Other review decisions

- **reject** `find-0007` PLA2G7 variant and coronary event risk — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0009` STABILITY: no significant benefit in stable coronary heart disease — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0010` SOLID-TIMI 52: no reduction in major coronary events after ACS — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0011` SOLID-TIMI 52: more diarrhea reported with darapladib — no tool call produced this — model assertion, not a retrieved fact

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
