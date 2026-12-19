# Mycelia run report

**Goal:** Is there clinical evidence that EZH2 is a valid drug target for follicular lymphoma?

Cycles: 2 · artifacts: 4 · skills induced: 0 · elapsed: 145.1s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 18 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 1 · **Repeats skipped** 0 · **Cycles since new data** 1

## Admitted findings

### Tazemetostat supports EZH2 as a target in follicular lymphoma  `find-0008`

The FDA label identifies tazemetostat as an EZH2 inhibitor and indicates TAZVERIK for adults with relapsed or refractory follicular lymphoma who either have an EZH2 mutation and received at least two prior systemic therapies, or have no satisfactory alternative treatment options. The label says these indications were approved under accelerated approval based on overall response rate.

- score: 0.98
- review: The cited FDA label identifies tazemetostat as an EZH2 inhibitor and indicates it for relapsed or refractory follicular lymphoma, with accelerated approval based on overall response rate.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=7db07b5f-4e22-467c-9c0a-f830b08dbb1d
- quote (verified against tool result): "These indications are approved under accelerated approval based on overall response"

## Other review decisions

- **reject** `find-0009` Tazemetostat activity in EZH2-mutated follicular lymphoma — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0012` EZH2 Tyr641 mutations occur in follicular lymphoma — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0013` Mutant Tyr641 activity complicates the mechanism — no tool call produced this — model assertion, not a retrieved fact

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
