# Mycelia run report

**Goal:** Is there clinical evidence that IL12B is a valid drug target for Crohn disease?

Cycles: 2 · artifacts: 3 · skills induced: 0 · elapsed: 142.4s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 19 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 2 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Approved p40 inhibitor for Crohn disease  `find-0009`

The ustekinumab-aekn label indicates treatment of adults with moderately to severely active Crohn disease and says the antibody binds the p40 subunit shared by IL-12 and IL-23. This supports IL12B as a clinically actionable target; the label excerpt does not provide efficacy or safety outcome data.

- score: 0.96
- review: The label indicates ustekinumab-aekn for Crohn disease and states it binds the shared IL-12/IL-23 p40 subunit, supporting IL12B as an in-label drug target.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=052a3fb2-21c3-4c4e-a01e-afdd1accd1cd
- quote (verified against tool result): "bind with specificity to the p40 protein subunit used by both the IL-12 and IL-23 cytokines"

### Phase 2 ustekinumab response in Crohn disease  `find-0013`

The completed phase 2 study NCT00771667 reported clinical response at week 6 in 48 of 131 participants receiving ustekinumab 1 mg/kg versus 31 of 132 receiving placebo. This supports clinical efficacy of the IL12B/p40 inhibitor in Crohn disease; the supplied results excerpt does not include confidence intervals.

- score: 0.90
- review: The cited results report more week-6 clinical responses with ustekinumab than placebo in Crohn disease, supporting clinical efficacy of an IL12B/p40-targeting drug.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00771667
- quote (verified against tool result): "Placebo (IP) n=132: 31 vs Ustekinumab 1 mg/kg (IP) n=131: 48"

## Other review decisions

- **reject** `find-0010` Phase 3 induction efficacy and limited safety detail — The efficacy counts are supported, but the excerpt does not support the stated 23 serious and 5 other adverse-event term counts.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
