# Mycelia run report

**Goal:** Is there clinical evidence that IL17A is a valid drug target for Crohn disease?

Cycles: 1 · artifacts: 2 · skills induced: 0 · elapsed: 71.7s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 12 · **Stop reason** cycle limit reached

**Jobs** 2 completed · 0 failed · 0 cancelled · 7 open questions

**Distinct results supporting admitted or deferred claims** 2 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Secukinumab trial stopped early for futility  `find-0008`

The phase II secukinumab study NCT00584740 was terminated prematurely after meeting a planned interim futility criterion, which further weighs against IL17A as a Crohn disease target in this trial context.

- score: 0.98
- review: The cited trial excerpt directly states that NCT00584740 was terminated prematurely after meeting a planned interim futility criterion, which is relevant negative clinical evidence for IL17A in Crohn disease.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/study/NCT00584740
- quote (verified against tool result): "The study was terminated prematurely after futility criterion was met at planned interim"

### Secukinumab showed worse secondary outcomes than placebo  `find-0007`

In a terminated phase II Crohn disease trial, secukinumab (AIN457) had lower reported response and remission/response percentages than placebo (26% vs 65%) and a smaller mean CDAI score reduction (-15.28 vs -52.85). These are posted secondary outcome values; the result does not provide confidence intervals or establish statistical significance. The record lists 6 serious and 36 other adverse-event terms, which are counts, not incidence, and do not establish a safety conclusion.

- score: 0.91
- review: The posted trial results directly show lower AIN457 response/remission percentages and a smaller mean CDAI reduction than placebo, providing relevant counter-evidence while appropriately avoiding a claim of statistical significance or safety conclusions.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00584740
- quote (verified against tool result): "AIN457 n=39: 26 vs Placebo n=20: 65"

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
