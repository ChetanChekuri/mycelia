# Mycelia run report

**Goal:** Is there clinical evidence that IL12B is a valid drug target for Crohn disease?

Cycles: 2 · artifacts: 3 · skills induced: 0 · elapsed: 139.0s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 22 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Ustekinumab phase 2 response signal  `find-0012`

In the completed phase 2 Crohn disease trial, the combined ustekinumab groups had a clinical response in 25 of 51 participants at week 8, compared with 21 of 53 in the combined placebo groups. Clinical remission was reported in 13 of 51 versus 9 of 53. These raw counts provide a limited efficacy signal for IL12B targeting, but the returned results do not provide confidence intervals or a statistical comparison to establish the strength of the difference.

- score: 0.86
- review: The excerpt supports the week-8 response counts and the claim’s limited-efficacy interpretation, though it does not show the cited remission counts.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00265122
- quote (verified against tool result): "Placebo SC and IV Combined n=53: 21 vs Population 1: Ustekinumab SC and IV Combined n=51: 25"

## Other review decisions

- **defer** `find-0007` Ustekinumab showed phase 3 clinical response in Crohn disease — The excerpt supports a phase 3 response to ustekinumab, but does not establish that the drug acts on IL12B, so the result alone does not materially support IL12B target validity.
- **defer** `find-0009` Ustekinumab has a Crohn disease indication — The excerpt supports ustekinumab-aekn’s Crohn disease indication, but does not establish that it acts on IL12B, so it cannot yet support IL12B target validity.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
