# Mycelia run report

**Goal:** Is there clinical evidence that IL17A is a valid drug target for Crohn disease?

Cycles: 2 · artifacts: 4 · skills induced: 0 · elapsed: 171.3s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 20 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 4 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Brodalumab showed no consistent remission benefit  `find-0014`

At week 6, remission was 3.1% with placebo and 3.1%, 15.2%, and 9.1% across the three brodalumab doses. Treatment-emergent adverse events were reported in 25 placebo participants and 23, 27, and 28 participants across those doses. The varying efficacy results do not show a consistent dose response; these data qualify the target assessment alongside the trial’s early termination.

- score: 0.97
- review: The cited results support the remission and adverse-event figures, and the non-monotonic remission rates plus terminated status materially qualify clinical evidence for IL17A in Crohn disease.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT01150890
- quote (verified against tool result): "Placebo n=32: 3.1 vs Brodalumab 210 mg n=32: 3.1 vs Brodalumab 350 mg n=33: 15.2 vs Brodalumab 700 mg n=33: 9.1"

### Secukinumab phase 2 results oppose IL17A inhibition  `find-0008`

In a terminated phase 2 Crohn disease trial of AIN457 (secukinumab), the posted secondary outcome for remission and/or response was 26% with AIN457 (n=39) versus 65% with placebo (n=20). Mean CDAI change was −15.28 versus −52.85, respectively. These results oppose IL17A inhibition as a Crohn disease treatment, with the caveat that the reported outcomes are secondary.

- score: 0.96
- review: The excerpt reports worse secondary remission/response and CDAI change with secukinumab than placebo in a terminated phase 2 Crohn disease trial, directly supporting the claim that these results oppose IL17A inhibition, with the stated secondary-outcome caveat.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00584740
- quote (verified against tool result): "AIN457 n=39: 26 vs Placebo n=20: 65"

### Brodalumab Crohn trial stopped over worsening disease  `find-0013`

A phase 2 trial of brodalumab in 130 adults was terminated early after an imbalance in worsening Crohn disease in active-treatment participants. This is negative clinical evidence for the tested intervention, though the result does not establish the effect of selective IL17A inhibition.

- score: 0.90
- review: The excerpt supports early termination of the 130-participant brodalumab Crohn trial over worsening disease, a negative clinical outcome relevant to IL-17 pathway targeting, while the claim appropriately limits what it establishes about selective IL17A inhibition.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=Crohn+disease&intr=brodalumab
- quote (verified against tool result): "The study was terminated early based on an imbalance in worsening Crohn's disease"

## Other review decisions

- **defer** `find-0011` No Crohn disease indication found for secukinumab — The label excerpt supports that Crohn disease is not among the listed indications, but this absence does not establish clinical evidence bearing on IL17A target validity.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
