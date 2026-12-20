# Mycelia run report

**Goal:** Is there clinical evidence that MYH7 is a valid drug target for heart failure with reduced ejection fraction?

Cycles: 2 · artifacts: 2 · skills induced: 0 · elapsed: 155.4s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 25 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 16 | 399,540 | 4,745 | 12 |
| followup | 4 | 128,479 | 1,074 | 3 |
| plan | 2 | 22,332 | 1,087 | 0 |
| conclude | 2 | 21,738 | 600 | 0 |
| review | 1 | 11,408 | 306 | 0 |
| evidence_check | 0 | 0 | 0 | 2 |
| total | 25 | 583,497 | 7,812 | 17 |

Run time 155s

**Jobs** 4 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 1 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that MYH7 is a valid drug target for heart failure with reduced ejection fraction?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is MYH7 a valid drug target for heart failure with reduced ejection fraction: supported, not supported or unclear? | question |
| Target | MYH7 | question |
| Disease | heart failure with reduced ejection fraction | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on MYH7, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "MYH7" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on MYH7 for heart failure with reduced ejection fraction (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on MYH7 in heart failure with reduced ejection fraction: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Unclear.** The Phase 3 omecamtiv mecarbil result reports a favorable primary composite outcome in HFrEF. The finding says the drug’s action on MYH7 is unverified, so it does not establish clinical validity for MYH7 as the target.

- evidence against: `find-0010`
- strongest evidence for: none found
- strongest evidence against: none found
- evidence status: No evidence record was found.
- missing: lookup failed: chembl_drug_mechanisms: no human single-protein ChEMBL target for 'MYH7'
- Review: no decisive answer claimed Follow-up on "Does omecamtiv mecarbil act on MYH7?" ran (0 admitted); first answer was Unclear.

## Admitted findings

### Phase 3 outcome posted; MYH7 link unverified  `find-0010`

The completed Phase 3 trial of omecamtiv mecarbil in HFrEF posted results. Its primary composite outcome favored omecamtiv (reported difference 0.92, 95% CI 0.86–0.99; p=0.0252), while cardiovascular death was neutral (p=0.8555). The available trial result does not establish that omecamtiv acts on MYH7, so this is clinical evidence for the drug, not sufficient evidence for MYH7 target validity.

- score: 0.92
- review: The excerpt supports the reported Phase 3 composite outcome and neutral cardiovascular-death result, and these drug-level results do not establish MYH7 target validity.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT02929329
- quote (verified against tool result): "has posted results: YES"

## Other review decisions

- **reject** `find-0007` MYH7 linkage is unverified — no tool call produced this — model assertion, not a retrieved fact

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
