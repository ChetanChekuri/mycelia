# Mycelia run report

**Goal:** Is there clinical evidence that IL17A is a valid drug target for Crohn disease?

Cycles: 2 · artifacts: 4 · skills induced: 0 · elapsed: 153.3s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 22 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 8 open questions

**Distinct results supporting admitted or deferred claims** 4 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Secukinumab failed in Crohn disease  `find-0008`

The phase 2 AIN457 trial was terminated. Posted results favored placebo: remission and/or response was 26% with AIN457 versus 65% with placebo; remission was 10% versus 15%; and mean CDAI change was −15.28 versus −52.85. The record lists 6 serious and 36 other adverse-event terms, which are event-term counts, not incidence. This is clinical evidence against IL17A inhibition as a Crohn disease target; the posted excerpt does not provide confidence intervals.

- score: 0.94
- review: The cited trial record reports termination and substantially poorer remission/response and CDAI outcomes with AIN457 than placebo, supporting clinical evidence against IL17A inhibition in Crohn disease.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00584740
- quote (verified against tool result): "AIN457 n=39: 26 vs Placebo n=20: 65"

### Crohn genetics implicate IL23R, not directly IL17A  `find-0014`

GWAS Catalog reports 28 curated Crohn disease associations mapped to IL23R, including p=1.00e-159. This supports genetic relevance of an upstream pathway gene, but does not establish IL17A as the causal effector or show that IL17A inhibition would treat Crohn disease.

- score: 0.90
- review: The excerpt supports Crohn disease associations mapped to IL23R, while appropriately qualifying that this does not establish IL17A as the causal effector or show clinical benefit from IL17A inhibition.
- tool: `gwas_catalog_associations`
- source: https://www.ebi.ac.uk/gwas/search?mapped_gene=IL23R&efo_trait=Crohn+disease
- quote (verified against tool result): "p=1.00e-159  Crohn disease  [rs7517847-A]  gene(s): C1orf141, IL23R"

### Secukinumab is not labeled for Crohn disease  `find-0009`

The label search did not find Crohn disease among secukinumab's indications. The excerpt identifies secukinumab as selectively binding IL-17A, but does not establish approval for Crohn disease.

- score: 0.88
- review: The label excerpt identifies secukinumab as an IL-17A antagonist and reports Crohn disease was not found among its indications, which is relevant counter-evidence about in-label use for Crohn disease.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=77c4b13e-7df3-42d4-81db-3d0cddb7f67a
- quote (verified against tool result): "indications — NOT FOUND in indications"

### Brodalumab Crohn trial terminated over worsening disease  `find-0012`

A phase 2 brodalumab study in Crohn disease was terminated early after an imbalance in worsening disease among active-treatment participants. Posted week 6 results were mixed: remission was 3.1% with placebo and 3.1%, 15.2%, and 9.1% across three brodalumab doses. This is concerning evidence from an IL-17 pathway trial, though the supplied record does not establish that brodalumab specifically inhibits IL17A.

- score: 0.87
- review: The excerpt directly supports early termination of the phase 2 Crohn study because of worsening disease in active-treatment participants, although it does not support the remission percentages or establish brodalumab as an IL17A-specific inhibitor.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=Crohn+disease&intr=brodalumab
- quote (verified against tool result): "The study was terminated early based on an imbalance in worsening Crohn's disease"

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
