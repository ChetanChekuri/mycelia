# Mycelia run report

**Goal:** Is there clinical evidence that JAK1 is a valid drug target for rheumatoid arthritis?

Cycles: 2 · artifacts: 4 · skills induced: 0 · elapsed: 180.9s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 22 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 7 open questions

**Distinct results supporting admitted or deferred claims** 4 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Serious safety warnings qualify the efficacy claim  `find-0012`

The FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This is a material safety limitation on the clinical case for JAK1 inhibition in rheumatoid arthritis, though it does not contradict the reported week 12 efficacy results.

- score: 0.92
- review: The label directly supports the listed boxed safety warnings and indicates upadacitinib is used for rheumatoid arthritis, making this a material safety qualification to the clinical case.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS"

### RA risk association at a JAK1-mapped locus  `find-0007`

GWAS Catalog reports an association between rs562854285-A and rheumatoid arthritis (p=2.00e-11), with the locus mapped to both JAK1 and LINC01359. This supports genetic involvement near JAK1, but the reported result does not establish which gene is causal or whether the allele’s effect supports or contradicts JAK1 inhibition.

- score: 0.90
- review: The cited catalog supports a specific RA association at a locus mapped to JAK1 and LINC01359, while the claim appropriately qualifies that it does not establish JAK1 causality or inhibition direction.
- tool: `gwas_catalog_associations`
- source: https://www.ebi.ac.uk/gwas/search?mapped_gene=JAK1&efo_trait=rheumatoid+arthritis
- quote (verified against tool result): "p=2.00e-11  rheumatoid arthritis  [rs562854285-A]  gene(s): JAK1, LINC01359"

### Upadacitinib showed efficacy in a pivotal RA trial  `find-0009`

In the phase 3 trial NCT02629159, upadacitinib achieved an ACR20 response at week 12 in 70.5% of participants (95% CI 67.0–74.0), versus 36.4% with placebo and 63.0% with adalimumab. DAS28(CRP)-based clinical remission was 28.7% (95% CI 25.2–32.2), versus 6.1% and 18.0%, respectively. This supports clinical efficacy of a JAK1-containing inhibitor in RA, but the trial alone does not isolate JAK1’s contribution from other mechanism or drug-specific effects.

- score: 0.84
- review: The cited trial directly supports upadacitinib’s efficacy in RA, and the claim appropriately notes that these results alone do not isolate JAK1’s contribution.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT02629159
- quote (verified against tool result): "Upadacitinib n=651: 70.5 (95% CI 67.0–74.0)"

### Upadacitinib improved RA outcomes, but the JAK1 link is unverified here  `find-0014`

In the phase 3 trial, week 12 ACR20 response was 70.5% with upadacitinib (95% CI 67.0–74.0), versus 36.4% with placebo (95% CI 32.7–40.1) and 63.0% with adalimumab (95% CI 57.8–68.2). The ChEMBL result lists phase 4 JAK1 inhibitor records but identifies them only by molecule IDs, so these results do not verify that upadacitinib acts through JAK1 or establish the JAK1–RA hypothesis.

- score: 0.82
- review: The cited trial supports the reported RA outcomes, while its excerpt does not establish that upadacitinib acts through JAK1, making the mechanistic qualification useful and grounded in the source's scope.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT02629159
- quote (verified against tool result): "Upadacitinib n=651: 70.5 (95% CI 67.0–74.0)"

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
