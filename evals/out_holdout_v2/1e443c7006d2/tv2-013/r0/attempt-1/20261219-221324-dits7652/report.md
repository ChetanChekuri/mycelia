# Mycelia run report

**Goal:** Is there clinical evidence that BRD4 is a valid drug target for acute coronary syndrome in type 2 diabetes?

Cycles: 2 · artifacts: 0 · skills induced: 0 · elapsed: 105.0s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 18 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 16 | 436,034 | 3,517 | 12 |
| plan | 2 | 22,280 | 994 | 0 |
| evidence_check | 0 | 0 | 0 | 1 |
| total | 18 | 458,314 | 4,511 | 13 |

Run time 105s

**Jobs** 4 completed · 0 failed · 0 cancelled · 6 open questions

**Distinct results supporting admitted or deferred claims** 0 · **Repeats skipped** 0 · **Cycles since new data** 2

## Research brief

> Is there clinical evidence that BRD4 is a valid drug target for acute coronary syndrome in type 2 diabetes?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is BRD4 a valid drug target for acute coronary syndrome in type 2 diabetes: supported, not supported or unclear? | question |
| Target | BRD4 | question |
| Disease | acute coronary syndrome in type 2 diabetes | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on BRD4, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "BRD4" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on BRD4 for acute coronary syndrome in type 2 diabetes (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on BRD4 in acute coronary syndrome in type 2 diabetes: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Unclear.** No grounded finding was admitted, so the run cannot answer its goal.

- strongest evidence for: none found
- strongest evidence against: none found
- evidence status: No evidence record was found.
- no admitted grounded findings

## Admitted findings

_None admitted._

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
