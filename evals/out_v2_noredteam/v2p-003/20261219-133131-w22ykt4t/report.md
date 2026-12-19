# Mycelia run report

**Goal:** Is there clinical evidence that JAK1 is a valid drug target for rheumatoid arthritis?

Cycles: 1 · artifacts: 4 · skills induced: 0 · elapsed: 93.8s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 14 · **Stop reason** cycle limit reached

**Jobs** 2 completed · 0 failed · 0 cancelled · 7 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Rheumatoid arthritis indication carries a boxed safety warning  `find-0009`

The label excerpt lists a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This is a material safety limitation for treatment with upadacitinib; the supplied excerpt does not establish that these risks are specific to JAK1.

- score: 0.96
- review: The cited label confirms a boxed warning for upadacitinib used in rheumatoid arthritis, establishing a material treatment safety limitation while appropriately noting that the excerpt does not attribute it specifically to JAK1.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "WARNING: SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS"

### Upadacitinib improved rheumatoid arthritis outcomes  `find-0008`

In the phase 3 trial NCT02629159, week 12 ACR20 response was 70.5% with upadacitinib, versus 36.4% with placebo and 63.0% with adalimumab. DAS28(CRP) remission was 28.7%, versus 6.1% and 18.0%, respectively. This supports clinical efficacy of upadacitinib, but the supplied label excerpt identifies it as a JAK inhibitor without specifying JAK1, so the result does not establish JAK1-specific validity.

- score: 0.90
- review: The cited results support upadacitinib’s rheumatoid arthritis efficacy, while the excerpt does not identify JAK1 specifically, making the qualification relevant to target attribution.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT02629159
- quote (verified against tool result): "Placebo n=651: 36.4 (95% CI 32.7–40.1) vs Adalimumab n=327: 63.0 (95% CI 57.8–68.2) vs Upadacitinib n=651: 70.5 (95% CI 67.0–74.0)"

### Baricitinib is approved for a defined rheumatoid arthritis population  `find-0012`

The Olumiant label indicates baricitinib for adults with moderately to severely active rheumatoid arthritis after inadequate response to one or more TNF blockers, and describes it as a JAK inhibitor. This supports regulatory approval of a JAK inhibitor for RA, but the excerpt does not specify JAK1 selectivity or describe the clinical evidence underlying approval, so it does not establish JAK1-specific validity.

- score: 0.88
- review: The label excerpt supports baricitinib as a JAK inhibitor indicated for moderately to severely active rheumatoid arthritis in adults, while the excerpt does not establish JAK1 selectivity.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=7052c055-fedf-453b-86bc-01f5465eb157
- quote (verified against tool result): "OLUMIANT ® is indicated for the treatment of moderately to severely active rheumatoid arthritis in adults who have had an inadequate response to one or more tumor necrosis factor (TNF) blockers."

### Upadacitinib is approved for a defined rheumatoid arthritis population  `find-0011`

The FDA label indicates upadacitinib for adults with moderately to severely active rheumatoid arthritis after inadequate response or intolerance to one or more TNF blockers, and describes it as a JAK inhibitor. This supports regulatory approval of a JAK inhibitor for RA, but the excerpt does not specify JAK1 selectivity or describe the clinical evidence underlying approval, so it does not establish JAK1-specific validity.

- score: 0.84
- review: The label supports approval of upadacitinib for a defined RA population as a JAK inhibitor, while the claim accurately limits that evidence because the excerpt does not establish JAK1-specific action.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "RINVOQ ® is indicated for the treatment of adults with moderately to severely active rheumatoid arthritis who have had an inadequate response or intolerance to one or more TNF blockers."

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
