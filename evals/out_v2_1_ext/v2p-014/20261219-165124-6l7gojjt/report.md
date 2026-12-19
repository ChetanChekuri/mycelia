# Mycelia run report

**Goal:** Is there clinical evidence that TREM2 is a valid drug target for Alzheimer's disease?

Cycles: 2 · artifacts: 6 · skills induced: 0 · elapsed: 252.6s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 23 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 8 open questions

**Distinct results supporting admitted or deferred claims** 4 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### AL002 phase 2 showed no significant benefit  `find-0007`

In the completed phase 2 trial in early Alzheimer’s disease (n=356), AL002 did not improve the primary CDR-SB outcome at week 96: dose differences versus placebo ranged from -0.31 to 0.13, with p-values from 0.6341 to 0.8489. This opposes the TREM2 target hypothesis in this trial; it does not by itself rule out every TREM2 approach.

- score: 0.99
- review: The cited trial results directly show no significant improvement on the primary CDR-SB outcome at week 96, providing specific counter-evidence for AL002 in early Alzheimer’s disease.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT04592874
- quote (verified against tool result): "difference -0.17, 95% CI -1.49 to 1.15, p=0.7975"

### AL002 extension stopped after parent trial failed  `find-0008`

The AL002 long-term extension was terminated; the search result states it stopped because the parent study failed its primary endpoint and showed no treatment effects. This is additional negative clinical evidence for TREM2 targeting with AL002 in Alzheimer’s disease.

- score: 0.99
- review: The trial excerpt directly states that the AL002 extension was terminated because the parent study missed its primary endpoint and showed no treatment effects, providing specific negative clinical evidence.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=Alzheimer+Disease&intr=AL002
- quote (verified against tool result): "STOPPED: Parent study failed to meet the primary endpoint and there were no treatment effects"

### GWAS associations implicate TREM2 in Alzheimer disease  `find-0011`

GWAS Catalog reports curated TREM2 associations with Alzheimer disease, including rs75932628-T at p=5.00e-28 and rs143332484-T at p=6.00e-26. The result does not state the alleles’ direction of effect or their functional consequences.

- score: 0.99
- review: The cited GWAS Catalog excerpt reports both named TREM2 Alzheimer disease associations at the stated p-values, supporting a human genetic link while noting that effect direction and function are unspecified.
- tool: `gwas_catalog_associations`
- source: https://www.ebi.ac.uk/gwas/search?mapped_gene=TREM2&efo_trait=Alzheimer+disease
- quote (verified against tool result): "p=5.00e-28  Alzheimer disease  [rs75932628-T]  gene(s): TREM2"

### AL002 failed its primary endpoint  `find-0016`

The AL002 Alzheimer’s program provides clinical counter-evidence for TREM2: its Phase 2 long-term extension was terminated because the parent study failed its primary endpoint and showed no treatment effects. This weakens the case for clinical efficacy, though it does not negate the reported genetic association itself.

- score: 0.98
- review: The cited trial excerpt directly states that the AL002 extension was terminated after the parent study failed its primary endpoint and showed no treatment effects, providing specific clinical counter-evidence.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=Alzheimer+Disease&intr=AL002
- quote (verified against tool result): "Parent study failed to meet the primary endpoint and there were no treatment effects"

## Other review decisions

- **reject** `find-0010` TREM2-R47H is linked to Alzheimer disease risk and reduced apoE binding — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0014` AL002 missed the primary endpoint without a secondary clinical signal in the reported outcomes — no tool call produced this — model assertion, not a retrieved fact

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
