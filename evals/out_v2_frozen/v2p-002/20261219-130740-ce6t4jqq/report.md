# Mycelia run report

**Goal:** Is there clinical evidence that CFTR is a valid drug target for cystic fibrosis?

Cycles: 2 · artifacts: 6 · skills induced: 0 · elapsed: 174.5s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 20 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 8 open questions

**Distinct results supporting admitted or deferred claims** 2 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Pathogenic CFTR variants are linked to cystic fibrosis  `find-0013`

ClinVar reports 1,728 pathogenic or likely pathogenic CFTR records. The displayed examples include frameshift and other variants classified as pathogenic and associated with cystic fibrosis. These are record counts, not patient counts.

- score: 0.90
- review: The cited ClinVar excerpt reports pathogenic CFTR variants associated with cystic fibrosis, providing human genetic evidence relevant to CFTR target validity.
- tool: `clinvar_gene_variants`
- source: https://www.ncbi.nlm.nih.gov/clinvar/?term=CFTR%5Bgene%5D+AND+%28%22clinsig+pathogenic%22%5BProperties%5D+OR+%22clinsig+likely+pathogenic%22%5BProperties%5D%29
- quote (verified against tool result): "1728 pathogenic or likely pathogenic record(s) for CFTR"

### Terminated QBW251 cystic fibrosis trial  `find-0011`

The phase 1/2 QBW251 study in cystic fibrosis was terminated. Day 15 lung-clearance-index changes were mixed across cohorts: 0.27, -0.85, and -0.13 for QBW251 versus 0.28 for placebo. The posted excerpt gives no reason for termination, so this is counter-evidence from a terminated mechanism trial, not proof that CFTR is an invalid target.

- score: 0.83
- review: The excerpt confirms the cystic fibrosis study was terminated and reports the stated mixed Day 15 LCI results; the claim appropriately treats this as qualified counter-evidence, not proof that CFTR is invalid.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT02190604
- quote (verified against tool result): "status: TERMINATED  phase: PHASE1, PHASE2"

## Other review decisions

- **reject** `find-0007` Pathogenic CFTR variants are linked to cystic fibrosis — the quoted text does not appear in the cited tool result — the summary is not grounded in that excerpt
- **reject** `find-0008` CF is associated with CFTR loss of function — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0009` CFTR modulation has clinical support in cystic fibrosis — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0014` Cystic fibrosis is associated with biallelic CFTR loss of function — no tool call produced this — model assertion, not a retrieved fact

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
