# Mycelia run report

**Goal:** Is JAK1 a valid drug target for Crohn disease?

Cycles: 2 · artifacts: 5 · skills induced: 0 · elapsed: 145.0s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 24 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 2 · **Repeats skipped** 0 · **Cycles since new data** 1

## Admitted findings

### Upadacitinib has a significant labeled safety warning  `find-0009`

The FDA label indicates upadacitinib for certain adults with moderately to severely active Crohn disease, while carrying a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This qualifies the therapeutic case with a material safety consideration; the supplied evidence does not establish a JAK1-specific safety liability.

- score: 0.98
- review: The cited label supports both the Crohn disease indication and boxed warning for serious safety risks, which materially qualifies the therapeutic case while the claim appropriately avoids attributing those risks specifically to JAK1.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "WARNING: SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS"

### Boxed safety warning qualifies clinical use  `find-0012`

The current FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This materially qualifies the clinical benefit by adding serious safety concerns to upadacitinib use in Crohn disease.

- score: 0.96
- review: The cited FDA label confirms both the boxed warnings for serious infections, mortality, malignancy, major cardiovascular events, and thrombosis and upadacitinib’s Crohn disease indication, so the safety concerns materially qualify its clinical use.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "WARNING: SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS"

### Upadacitinib showed Crohn disease efficacy  `find-0008`

In a completed phase 3 trial, upadacitinib 45 mg had higher Week 12 clinical remission than placebo (38.9% vs 21.1%) and higher endoscopic response (34.6% vs 3.5%). This supports upadacitinib in Crohn disease, but the supplied results do not independently establish that the benefit is attributable to JAK1 inhibition.

- score: 0.92
- review: The cited trial results directly support upadacitinib efficacy in Crohn disease, and the claim appropriately limits what they establish about JAK1 attribution.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT03345836
- quote (verified against tool result): "Upadacitinib 45 mg n=324: 38.9 (95% CI 33.6–44.2)"

## Other review decisions

- **reject** `find-0014` Crohn-derived intestinal tissue is responsive to JAK1 inhibition ex vivo — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0015` Colonic Crohn tissue shows ex vivo response to JAK1 inhibition — no tool call produced this — model assertion, not a retrieved fact

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
