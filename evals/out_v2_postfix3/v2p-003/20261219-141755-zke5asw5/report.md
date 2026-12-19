# Mycelia run report

**Goal:** Is there clinical evidence that JAK1 is a valid drug target for rheumatoid arthritis?

Cycles: 2 · artifacts: 4 · skills induced: 0 · elapsed: 156.8s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 22 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Serious safety warnings qualify the target case  `find-0010`

The upadacitinib label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This qualifies the safety case for JAK1-targeting treatment; the available label excerpt does not provide comparative event rates or establish which risks are specific to JAK1 inhibition.

- score: 0.97
- review: The cited label confirms boxed warnings for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis for an RA-indicated JAK inhibitor, supporting a material safety qualification while the claim appropriately limits what this excerpt establishes about JAK1-speci
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "WARNING: SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS"

## Other review decisions

- **defer** `find-0007` JAK1-mapped RA risk association — The association is well sourced but maps to both JAK1 and LINC01359 and provides no effect direction or evidence that JAK1 is causal, so it does not yet materially establish JAK1 target validity.
- **defer** `find-0009` Upadacitinib approval supports JAK1 in rheumatoid arthritis — The label supports upadacitinib’s rheumatoid arthritis indication, but the excerpt identifies it only as a JAK inhibitor and does not establish that it acts on JAK1.
- **defer** `find-0012` Upadacitinib improved rheumatoid arthritis response in a phase 3 trial — The excerpt supports upadacitinib’s phase 3 rheumatoid arthritis efficacy, but does not establish that it acts on JAK1, which is necessary to connect the outcome to target validity.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
