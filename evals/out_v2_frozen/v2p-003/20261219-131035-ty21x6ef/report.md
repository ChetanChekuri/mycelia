# Mycelia run report

**Goal:** Is there clinical evidence that JAK1 is a valid drug target for rheumatoid arthritis?

Cycles: 2 · artifacts: 6 · skills induced: 0 · elapsed: 175.1s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 23 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 8 open questions

**Distinct results supporting admitted or deferred claims** 4 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Label safety warnings  `find-0017`

The upadacitinib label has a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This safety burden qualifies the target’s clinical case and requires a differentiated safety strategy; the label excerpt does not establish that these risks are specific to JAK1.

- score: 0.97
- review: The cited label directly supports the boxed safety warnings and RA indication, while the claim appropriately notes that the excerpt does not establish JAK1-specific risks.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS"

### JAK1-mapped RA association has locus ambiguity  `find-0007`

GWAS Catalog reports an association with rheumatoid arthritis at rs562854285-A (p=2.00e-11), mapped to both JAK1 and LINC01359. This supports a genetic signal at the locus, but the mapping to two genes leaves JAK1’s causal role unresolved.

- score: 0.90
- review: The cited catalog reports an RA association mapped to both JAK1 and LINC01359, supporting a genetic signal while leaving JAK1’s causal role ambiguous.
- tool: `gwas_catalog_associations`
- source: https://www.ebi.ac.uk/gwas/search?mapped_gene=JAK1&efo_trait=rheumatoid+arthritis
- quote (verified against tool result): "p=2.00e-11  rheumatoid arthritis  [rs562854285-A]  gene(s): JAK1, LINC01359"

### Upadacitinib is approved for rheumatoid arthritis with boxed warnings  `find-0010`

The current label indicates upadacitinib for adults with moderately to severely active rheumatoid arthritis after inadequate response or intolerance to one or more TNF blockers. It identifies the drug as a JAK inhibitor and carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. The excerpt does not specify JAK1 selectivity, so it does not independently establish JAK1-specific target validity.

- score: 0.86
- review: The label supports upadacitinib’s rheumatoid arthritis indication, JAK inhibitor classification, and boxed warnings, while the claim appropriately notes that the excerpt does not establish JAK1-specific validity.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "RINVOQ ® is indicated for the treatment of adults with moderately to severely active rheumatoid arthritis"

### Boxed warning qualifies safety margin  `find-0014`

The upadacitinib label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This materially qualifies the safety case for JAK1 inhibition in rheumatoid arthritis, but the returned excerpt gives no hematologic risk details or comparisons by selectivity or dose.

- score: 0.82
- review: The excerpt directly supports the boxed safety warning and rheumatoid arthritis indication for upadacitinib, making it relevant safety evidence for JAK inhibition, though it does not establish JAK1 selectivity.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "WARNING: SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS"

## Other review decisions

- **defer** `find-0009` Filgotinib showed clinical efficacy in rheumatoid arthritis — The excerpt supports filgotinib’s ACR20 benefit, but it does not establish filgotinib as a selective JAK1 inhibitor or show the cited DAS28(CRP) result, so the JAK1 target link is under-supported.
- **defer** `find-0016` Phase 3 efficacy in rheumatoid arthritis — The excerpt supports the reported rheumatoid arthritis outcomes for upadacitinib, but does not establish that the drug acts on JAK1, so the link to JAK1 target validity is under-supported.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
