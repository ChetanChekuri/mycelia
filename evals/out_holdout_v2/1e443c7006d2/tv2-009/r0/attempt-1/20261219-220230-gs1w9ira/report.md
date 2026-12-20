# Mycelia run report

**Goal:** Is there clinical evidence that SLC6A9 is a valid drug target for schizophrenia?

Cycles: 2 · artifacts: 5 · skills induced: 0 · elapsed: 161.5s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 22 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 10 | 318,003 | 4,042 | 6 |
| followup | 4 | 87,710 | 1,201 | 2 |
| review | 3 | 32,437 | 682 | 0 |
| conclude | 3 | 34,336 | 1,089 | 0 |
| plan | 2 | 22,265 | 736 | 0 |
| evidence_check | 0 | 0 | 0 | 7 |
| total | 22 | 494,751 | 7,750 | 15 |

Run time 162s

**Jobs** 4 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that SLC6A9 is a valid drug target for schizophrenia?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is SLC6A9 a valid drug target for schizophrenia: supported, not supported or unclear? | question |
| Target | SLC6A9 | question |
| Disease | schizophrenia | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on SLC6A9, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "SLC6A9" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on SLC6A9 for schizophrenia (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on SLC6A9 in schizophrenia: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Not supported.** Bitopertin, an SLC6A9 inhibitor, showed no superior efficacy over placebo in a Phase III report for schizophrenia (find-0015). ChEMBL records no SLC6A9 drug as approved for schizophrenia (find-0014), and the inconclusive PF-03463275 Phase II results do not establish benefit (find-0011).

- evidence against: `find-0015`, `find-0014`, `find-0011`
- strongest evidence for: none found
- strongest evidence against: none found
- evidence status: Trials were found, but none has posted results.
- missing: no posted results for NCT01235559; no posted results for NCT01235585; no posted results for NCT01192880
- Review: The findings report no superior efficacy for bitopertin in a Phase III schizophrenia study, no SLC6A9 drug approved for schizophrenia, and inconclusive PF-03463275 results, supporting the conclusion that clinical evidence does not establish SLC6A9 as a valid target. Follow-up on "What were the efficacy results of the completed bitopertin phase 3 schizophrenia trial NCT01235559?" ran (1 admitted); first answer was Unclear.

## Evidence records

- **`ev-CHEMBL-CHEMBL1171829-CHEMBL2337`** [ChEMBL mechanism: bitopertin (CHEMBL1171829) on Sodium- and chloride-dependent glycine transporter 1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1171829) · mechanism · max phase 3 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Glycine transporter 1 inhibitor"
- **`ev-CHEMBL-CHEMBL4228124-CHEMBL2337`** [ChEMBL mechanism: org-25935 (CHEMBL4228124) on Sodium- and chloride-dependent glycine transporter 1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL4228124) · mechanism · max phase 2 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Glycine transporter 1 inhibitor"
- **`ev-CHEMBL-CHEMBL563251-CHEMBL2337`** [ChEMBL mechanism: pf-03463275 (CHEMBL563251) on Sodium- and chloride-dependent glycine transporter 1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL563251) · mechanism · max phase 2 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Glycine transporter 1 inhibitor"
- **`ev-NCT01192880`** [NCT01192880: A Study to Evaluate Efficacy and Safety of Bitopertin in Participants With Persistent, Predominant Negative Symptoms of Schizophrenia](https://clinicaltrials.gov/study/NCT01192880) · COMPLETED · completed yes · results posted no · stance neutral (completed, but no results posted)
  - licence: public domain (NLM) · source version 2017-02-15
  - primary endpoint: Mean Change From Baseline in the Positive and Negative Syndrome Scale (PANSS) Negative Symptom Factor Score at Week 24
  - primary endpoint: Percentage of Participants with Adverse Events
- **`ev-NCT01235559`** [NCT01235559: A Study of RO4917838 (Bitopertin) in Patients With Sub-optimally Controlled Symptoms of Schizophrenia (WN25305)](https://clinicaltrials.gov/study/NCT01235559) · COMPLETED · completed yes · results posted no · stance neutral (completed, but no results posted)
  - licence: public domain (NLM) · source version 2016-11-02
  - primary endpoint: Positive symptoms factor score assessed by Positive and Negative Syndrome Scale (PANSS)
  - primary endpoint: Safety (incidence of adverse events)
- **`ev-NCT01235585`** [NCT01235585: A Study of RO4917838 (Bitopertin) in Patients With Sub-optimally Controlled Symptoms of Schizophrenia (WN25306)](https://clinicaltrials.gov/study/NCT01235585) · COMPLETED · completed yes · results posted no · stance neutral (completed, but no results posted)
  - licence: public domain (NLM) · source version 2016-11-02
  - primary endpoint: Positive symptoms factor score assessed by Positive and Negative Syndrome Scale (PANSS)
  - primary endpoint: Safety (incidence of adverse events)

## Admitted findings

### ChEMBL: drugs on SLC6A9 and approval for schizophrenia  `find-0014`

ChEMBL: 3 drugs with a recorded mechanism on Sodium- and chloride-dependent glycine transporter 1 (CHEMBL2337). None is recorded as approved for an indication matching 'schizophrenia'.
  BITOPERTIN (CHEMBL1171829): Glycine transporter 1 inhibitor; highest phase 3; for schizophrenia: 3
  ORG-25935 (CHEMBL4228124): Glycine transporter 1 inhibitor; highest phase 2; for schizophrenia: 2
  PF-03463275 (CHEMBL563251): Glycine transporter 1 inhibitor; highest phase 2; for schizophrenia: 2

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2337

### Bitopertin Phase III efficacy  `find-0015`

The published Phase III report found no superior efficacy over placebo at any tested dose in patients with persistent predominant negative symptoms of schizophrenia. The retrieved abstract summary does not identify NCT01235559 by number, so attribution to that specific trial is limited.

- score: 0.96
- review: The excerpt reports that the Phase III studies found no superior efficacy over placebo at any tested bitopertin dose, providing relevant clinical counter-evidence for SLC6A9 target validity.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3Abitopertin+AND+TITLE_ABS%3Aschizophrenia
- quote (verified against tool result): "no evidence for superior efficacy of adjunctive bitopertin in any of the doses tested over placebo"

### PF-03463275 phase 2 outcomes are inconclusive  `find-0011`

NCT01911676 was completed and had posted results. Its primary MCCB outcome lists dose-group scores, but the record provides no effect estimate or published efficacy conclusion, so these results do not establish whether SLC6A9 is a valid schizophrenia target.

- score: 0.88
- review: The trial record lists dose-group outcome scores but no effect estimate or efficacy conclusion, supporting the claim that these outcomes are inconclusive for target validity.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT01911676
- quote (verified against tool result): "has posted results: YES
  interventions: PF-03463275, Placebo"

## Other review decisions

- **defer** `find-0006` Clinical development without recorded approval — The excerpt supports the development phases and lack of recorded approval, but this mainly documents clinical investigation and does not provide efficacy evidence bearing on target validity.
- **defer** `find-0009` Clinical development without approval — The excerpt supports the development phases and lack of approval, but this is evidence of clinical investigation rather than evidence bearing on target validity or efficacy.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
