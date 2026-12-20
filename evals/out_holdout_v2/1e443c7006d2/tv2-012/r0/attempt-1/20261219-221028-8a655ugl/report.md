# Mycelia run report

**Goal:** Is there clinical evidence that SOAT1 is a valid drug target for coronary atherosclerosis?

Cycles: 2 · artifacts: 4 · skills induced: 0 · elapsed: 175.4s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 26 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 15 | 416,750 | 4,652 | 11 |
| followup | 4 | 151,605 | 1,171 | 2 |
| conclude | 3 | 32,853 | 962 | 0 |
| plan | 2 | 22,232 | 882 | 0 |
| review | 2 | 21,526 | 572 | 0 |
| evidence_check | 0 | 0 | 0 | 4 |
| total | 26 | 644,966 | 8,239 | 17 |

Run time 175s

**Jobs** 4 completed · 0 failed · 0 cancelled · 8 open questions

**Distinct results supporting admitted or deferred claims** 2 · **Repeats skipped** 0 · **Cycles since new data** 1

## Research brief

> Is there clinical evidence that SOAT1 is a valid drug target for coronary atherosclerosis?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is SOAT1 a valid drug target for coronary atherosclerosis: supported, not supported or unclear? | question |
| Target | SOAT1 | question |
| Disease | coronary atherosclerosis | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on SOAT1, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "SOAT1" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on SOAT1 for coronary atherosclerosis (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on SOAT1 in coronary atherosclerosis: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Not supported.** The phase 2 coronary disease trial found that pactimibe did not improve percent atheroma volume and adversely affected two major secondary IVUS measures. ChEMBL also records no SOAT1 drug approved for an indication matching coronary atherosclerosis.

- evidence against: `find-0012`, `find-0011`
- strongest evidence for: none found
- strongest evidence against: none found
- evidence status: No evidence record was found.
- missing: no FDA approval record found for benfluorex; no label found for benfluorex
- Review: The cited findings report no primary efficacy benefit, adverse secondary measures, and no SOAT1 drug approved for a matching indication, supporting the conclusion that clinical evidence does not support the target. Follow-up on "What were the clinical outcomes of pactimibe’s phase 2 trial for coronary artery disease?" ran (1 admitted); first answer was Unclear.

## Evidence records

- **`ev-CHEMBL-CHEMBL478858-CHEMBL2782`** [ChEMBL mechanism: pactimibe (CHEMBL478858) on Sterol O-acyltransferase 1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL478858) · mechanism · max phase 2 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Acyl coenzyme A:cholesterol acyltransferase 1 inhibitor"

## Admitted findings

### ChEMBL: drugs on SOAT1 and approval for coronary atherosclerosis  `find-0011`

ChEMBL: 3 drugs with a recorded mechanism on Sterol O-acyltransferase 1 (CHEMBL2782). None is recorded as approved for an indication matching 'coronary atherosclerosis'.
  PACTIMIBE (CHEMBL478858): Acyl coenzyme A:cholesterol acyltransferase 1 inhibitor; highest phase 2; for coronary artery disease: 2
  BENFLUOREX (CHEMBL400599): Acyl coenzyme A:cholesterol acyltransferase 1 inhibitor; highest phase 4 (approved)
  NEVANIMIBE (CHEMBL46423): Acyl coenzyme A:cholesterol acyltransferase 1 inhibitor; highest phase 2

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2782

### Pactimibe did not improve coronary atherosclerosis  `find-0012`

In the phase 2 coronary disease trial, ACAT inhibition did not improve the primary efficacy measure, percent atheroma volume, and adversely affected two major secondary IVUS measures.

- score: 0.98
- review: The cited coronary disease trial reports that ACAT inhibition failed to improve percent atheroma volume and worsened two major secondary IVUS measures, directly providing clinical evidence against the target strategy.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3Apactimibe+AND+TITLE_ABS%3Acoronary
- quote (verified against tool result): "did not improve the primary efficacy variable (percent atheroma volume) and adversely affected two major secondary efficacy measures"

## Other review decisions

- **defer** `find-0006` Phase 2 precedent without outcome evidence — The excerpt supports pactimibe’s phase 2 status for coronary artery disease, but this is clinical-testing precedent without outcome evidence and does not establish target validity.
- **defer** `find-0009` SOAT1 inhibitors reached clinical development, with no matching coronary indication approval — The excerpt supports phase 2 development and no matching approval, but those facts alone do not establish clinical efficacy or materially resolve SOAT1 target validity.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
