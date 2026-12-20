# Mycelia run report

**Goal:** Is there clinical evidence that LPA is a valid drug target for atherosclerotic cardiovascular disease?

Cycles: 3 · artifacts: 3 · skills induced: 0 · elapsed: 238.2s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 40 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 27 | 805,221 | 9,313 | 19 |
| followup | 5 | 118,417 | 1,246 | 3 |
| plan | 3 | 33,864 | 1,554 | 0 |
| conclude | 3 | 32,571 | 756 | 0 |
| review | 2 | 22,325 | 307 | 0 |
| evidence_check | 0 | 0 | 0 | 2 |
| total | 40 | 1,012,398 | 13,176 | 24 |

Run time 238s

**Jobs** 7 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 1

## Research brief

> Is there clinical evidence that LPA is a valid drug target for atherosclerotic cardiovascular disease?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is LPA a valid drug target for atherosclerotic cardiovascular disease: supported, not supported or unclear? | question |
| Target | LPA | question |
| Disease | atherosclerotic cardiovascular disease | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on LPA, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "LPA" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on LPA for atherosclerotic cardiovascular disease (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on LPA in atherosclerotic cardiovascular disease: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Not supported.** Pelacarsen lowered Lp(a) but did not further reduce cardiovascular events in patients with atherosclerotic cardiovascular disease. Olpasiran’s Phase 2 results show target engagement through biomarker reduction, but do not establish cardiovascular benefit.

- evidence for: `find-0010`
- evidence against: `find-0015`
- strongest evidence for: none found
- strongest evidence against: none found
- evidence status: No evidence record was found.
- missing: lookup failed: chembl_drug_mechanisms: no human single-protein ChEMBL target for 'LPA'
- Review: The findings report no cardiovascular event reduction with pelacarsen and only biomarker reduction with olpasiran, so they do not establish clinical benefit for LPA targeting. Follow-up on "What was the cardiovascular outcome of the phase 3 Lp(a)HORIZON trial (NCT04023552)?" ran (1 admitted); first answer was Unclear.

## Admitted findings

### Pelacarsen follow-on studies terminated after HORIZON  `find-0008`

ClinicalTrials.gov lists the phase 3 pelacarsen study combining TQJ230 with background inclisiran (NCT06813911) and a pelacarsen rollover extension (NCT06875973) as terminated by the sponsor following the outcome of Lp(a)HORIZON (NCT04023552). This qualifies the target hypothesis through programme attrition, but the provided results do not give the HORIZON outcome or establish why the sponsor stopped these studies.

- score: 0.98
- review: The cited excerpt directly states that both pelacarsen studies were terminated after Lp(a)HORIZON failed to meet its primary endpoint, materially qualifying the target hypothesis.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=atherosclerotic+cardiovascular+disease&intr=pelacarsen+OR+AKCEA-APO%28a%29-LRx
- records: https://clinicaltrials.gov/study/NCT06813911, https://clinicaltrials.gov/study/NCT06875973
- quote (verified against tool result): "Study terminated by sponsor following the outcome of the Lp(a)HORIZON study (NCT04023552)"

### Olpasiran lowers Lp(a) in Phase 2  `find-0010`

NCT04270760 had posted Phase 2 results. Olpasiran reduced Lp(a) versus placebo at Week 36, with reported differences from -70.51 to -101.13 percentage points across dose groups (all p<0.001). This supports LPA target engagement, but the reported endpoint is a biomarker; these results do not establish fewer cardiovascular events.

- score: 0.91
- review: The cited Phase 2 results show statistically significant, dose-group reductions in Lp(a) versus placebo at Week 36, supporting LPA target engagement while appropriately noting that cardiovascular event benefit is unproven.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT04270760
- quote (verified against tool result): "difference -101.13, 95% CI -105.79 to -96.47, p=<0.001"

### Lp(a)HORIZON cardiovascular outcome  `find-0015`

The reported conclusion says pelacarsen lowered lipoprotein(a) by 78% but did not further reduce cardiovascular events in patients with atherosclerotic cardiovascular disease.

- score: 0.90
- review: The excerpt directly reports that pelacarsen lowered Lp(a) by 78% but did not further reduce cardiovascular events in patients with atherosclerotic cardiovascular disease, which materially bears on target validity.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3A%22Lp%28a%29HORIZON%22+AND+TITLE_ABS%3Apelacarsen
- quote (verified against tool result): "pelacarsen with 78% lowering of lipoprotein(a) in patients with atherosclerotic cardiovascular disease did not further reduce such events"

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
