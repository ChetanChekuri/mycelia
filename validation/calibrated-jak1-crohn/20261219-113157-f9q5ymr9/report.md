# Mycelia run report

**Goal:** Is JAK1 a valid drug target for Crohn disease?

Cycles: 2 · artifacts: 4 · skills induced: 0 · elapsed: 90.9s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 15 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 8 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Serious safety warnings constrain use  `find-0008`

The upadacitinib label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This qualifies the target’s clinical case with significant safety concerns; the supplied evidence does not quantify risk in Crohn disease or establish causation for individual events.

- score: 0.99
- review: The cited label confirms the boxed warnings and Crohn’s disease indication, supporting the claim that serious safety concerns qualify upadacitinib’s clinical case.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "WARNING: SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS"

## Other review decisions

- **defer** `find-0007` Upadacitinib is indicated for Crohn disease — The excerpt confirms upadacitinib is indicated for Crohn disease but does not establish its action on JAK1, which is needed to support the target-validity claim.
- **defer** `find-0010` pubmed_search result for: Assess human genetic evidence linking JAK1 variants or JAK1-pathway va — auto-harvested raw tool output without a worker-synthesized finding — re-run the job and return the findings JSON
- **defer** `find-0012` pubmed_search result for: Report induction and maintenance efficacy and safety outcomes from pha — auto-harvested raw tool output without a worker-synthesized finding — re-run the job and return the findings JSON

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
