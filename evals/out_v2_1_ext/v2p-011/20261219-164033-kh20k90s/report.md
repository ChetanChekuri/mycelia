# Mycelia run report

**Goal:** Is there clinical evidence that FGFR2 is a valid drug target for cholangiocarcinoma?

Cycles: 2 · artifacts: 7 · skills induced: 0 · elapsed: 166.6s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 25 · **Stop reason** cycle limit reached

**Jobs** 6 completed · 0 failed · 0 cancelled · 10 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 1

## Admitted findings

### Pemigatinib supports FGFR2 in biomarker-defined cholangiocarcinoma  `find-0007`

The label indicates pemigatinib for adults with previously treated, unresectable locally advanced or metastatic cholangiocarcinoma whose tumors have an FGFR2 fusion or other rearrangement detected by an FDA-approved test. It is an accelerated approval. The label also says pemigatinib targets FGFR1, 2 and 3 with IC50 values below 2 nM.

- score: 0.99
- review: The cited label indicates pemigatinib, which targets FGFR2, for previously treated unresectable or metastatic cholangiocarcinoma with an FGFR2 fusion or rearrangement.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9e1f2222-1d89-4e63-989c-ccebe2ab1eb4
- quote (verified against tool result): "with a fibroblast growth factor receptor 2 (FGFR2) fusion or other rearrangement as detected by an FDA-approved test"

### Pemigatinib showed clinical benefit  `find-0009`

In the phase 3 trial, pemigatinib improved median PFS versus gemcitabine/cisplatin (8.34 vs 6.80 months; difference 0.58, 95% CI 0.39 to 0.87, p=0.0078) and ORR (47.0% vs 15.5%; p<0.0001). This supports clinical activity in cholangiocarcinoma; the posted result excerpt does not specify the alteration eligibility criteria.

- score: 0.84
- review: The excerpt reports a statistically significant PFS improvement with pemigatinib in cholangiocarcinoma, supporting clinical benefit, though it does not substantiate the stated ORR figures or specify alteration eligibility.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT03656536
- quote (verified against tool result): "difference 0.58, 95% CI 0.39 to 0.87, p=0.0078"

## Other review decisions

- **defer** `find-0011` Phase 3 termination was not reported as an efficacy failure — The excerpt supports that the study stopped for lack of enrollment after a change in standard of care, but it does not show the posted outcomes needed to support the claim that they demonstrated benefit.
- **reject** `find-0010` Activity reported in FGFR2-altered cholangiocarcinoma — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0016` FGFR2 fusions or rearrangements support treatment response — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0019` Pemigatinib activity in FGFR2-rearranged cholangiocarcinoma — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0020` Treatment-related mortality reported in the study abstract — no tool call produced this — model assertion, not a retrieved fact

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
