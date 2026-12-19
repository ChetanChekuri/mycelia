# Mycelia run report

**Goal:** Is there clinical evidence that VEGFA is a valid drug target for glioblastoma?

Cycles: 2 · artifacts: 5 · skills induced: 0 · elapsed: 145.9s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 24 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 7 open questions

**Distinct results supporting admitted or deferred claims** 5 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Newly diagnosed trial showed longer PFS but similar OS  `find-0011`

In a phase 3 trial of newly diagnosed glioblastoma, median PFS was 10.7 months with bevacizumab versus 7.3 months with placebo, while median OS was 15.7 versus 16.1 months. The returned results do not provide a statistical test for these comparisons, so the PFS difference alone does not establish a survival benefit.

- score: 0.97
- review: The posted phase 3 results support the reported longer median PFS and similar median OS, qualifying the clinical evidence for bevacizumab in newly diagnosed glioblastoma.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00884741
- quote (verified against tool result): "15.7 (95% CI 14.2–16.8)"

### More grade 3+ treatment-related toxicity  `find-0014`

In a phase 3 trial in newly diagnosed glioblastoma, grade 3 or higher treatment-related toxicity affected 97 participants receiving bevacizumab versus 87 receiving placebo. This is a broad safety signal; the supplied results do not identify specific brain-vascular, wound-healing, bleeding, or thrombosis events or establish statistical significance.

- score: 0.91
- review: The trial results support the reported higher count of participants with grade 3+ treatment-related toxicity on bevacizumab, and the claim appropriately limits this to a broad, non-significant safety signal.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00884741
- quote (verified against tool result): "Randomized Arm 1: TMZ+RT + Placebo n=300: 87 vs Randomized Arm 2: TMZ+RT + Bevacizumab n=303: 97"

### Bevacizumab is indicated for recurrent glioblastoma  `find-0010`

The MVASI label lists recurrent glioblastoma in adults as an indication and says bevacizumab products bind VEGF. This supports VEGFA as a drug target in recurrent glioblastoma; the label excerpt does not establish benefit in newly diagnosed disease.

- score: 0.90
- review: The label indicates bevacizumab for recurrent glioblastoma in adults and says it binds VEGF, providing relevant clinical and target evidence while limiting the claim to recurrent disease.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=0a562b4e-67ce-4bab-852c-d9ee71e55fb8
- quote (verified against tool result): "MVASI is indicated for the treatment of recurrent glioblastoma (GBM) in adults."

## Other review decisions

- **defer** `find-0007` Bevacizumab improved reported PFS, but not OS — The trial reports longer median PFS but similar median OS, and the claim itself says the results do not establish statistical significance.
- **defer** `find-0008` Second phase 3 trial also showed a PFS signal without an OS gain — The trial results support the reported PFS and OS values, but the claim says they do not establish statistical significance, so the PFS difference is insufficient as supporting evidence.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
