# Mycelia run report

**Goal:** Is there clinical evidence that IL12B is a valid drug target for Crohn disease?

Cycles: 1 · artifacts: 2 · skills induced: 0 · elapsed: 76.3s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 12 · **Stop reason** cycle limit reached

**Jobs** 2 completed · 0 failed · 0 cancelled · 6 open questions

**Distinct results supporting admitted or deferred claims** 2 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Ustekinumab is approved for Crohn disease and targets p40  `find-0007`

The FDA label lists ustekinumab-aekn for adults with moderately to severely active Crohn disease and says it binds the p40 subunit shared by IL-12 and IL-23. This supports IL12B as a drug target in Crohn disease. In the phase 3 UNITI-2 results, week 6 clinical response counts were 60/209 for placebo, 108/209 for 130 mg ustekinumab, and 116/209 for approximately 6 mg/kg; week 8 remission counts were 41/209, 64/209, and 84/209, respectively. These are descriptive counts; the result excerpt provides no effect estimate or statistical test.

- score: 0.90
- review: The cited label supports that ustekinumab is indicated for Crohn disease and binds p40, the shared IL-12/IL-23 subunit, providing relevant clinical evidence for IL12B.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=052a3fb2-21c3-4c4e-a01e-afdd1accd1cd
- quote (verified against tool result): "Ustekinumab-aekn is indicated for the treatment of adult patients with moderately to severely active Crohn’s disease."

## Other review decisions

- **defer** `find-0008` Phase 3 posted outcomes show higher response and remission counts — The excerpt shows higher response and remission counts with ustekinumab, but provides only raw counts and no effect estimate or statistical test, so it does not establish clinical benefit.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
