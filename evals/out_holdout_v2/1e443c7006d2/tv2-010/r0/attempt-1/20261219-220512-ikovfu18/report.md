# Mycelia run report

**Goal:** Is there clinical evidence that MSTN is a valid drug target for Duchenne muscular dystrophy?

Cycles: 2 · artifacts: 7 · skills induced: 0 · elapsed: 155.9s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 23 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 13 | 353,397 | 5,264 | 9 |
| review | 6 | 65,759 | 1,566 | 0 |
| plan | 2 | 22,380 | 950 | 0 |
| conclude | 2 | 22,484 | 627 | 0 |
| evidence_check | 0 | 0 | 0 | 3 |
| total | 23 | 464,020 | 8,407 | 12 |

Run time 156s

**Jobs** 4 completed · 0 failed · 0 cancelled · 6 open questions

**Distinct results supporting admitted or deferred claims** 5 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that MSTN is a valid drug target for Duchenne muscular dystrophy?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is MSTN a valid drug target for Duchenne muscular dystrophy: supported, not supported or unclear? | question |
| Target | MSTN | question |
| Disease | Duchenne muscular dystrophy | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on MSTN, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "MSTN" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on MSTN for Duchenne muscular dystrophy (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on MSTN in Duchenne muscular dystrophy: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Not supported.** The clinical findings do not support MSTN as a valid drug target for Duchenne muscular dystrophy: domagrozumab’s phase 2 study and its extension were terminated for lack of efficacy. ChEMBL also records no MSTN drug approved for this disease.

- evidence against: `find-0011`, `find-0009`, `find-0016`
- strongest evidence for: none found
- strongest evidence against: none found
- evidence status: No evidence record was found.
- Review: The cited phase 2 study and extension were terminated for lack of efficacy, and ChEMBL records no MSTN drug approved for Duchenne muscular dystrophy, supporting the conclusion that the findings do not support MSTN as a valid target.

## Evidence records

- **`ev-CHEMBL-CHEMBL2108674-CHEMBL3407325`** [ChEMBL mechanism: ramatercept (CHEMBL2108674) on Growth/differentiation factor 8](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL2108674) · mechanism · max phase 2 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Growth/differentiation factor 8 inhibitor"
- **`ev-CHEMBL-CHEMBL3544991-CHEMBL3407325`** [ChEMBL mechanism: domagrozumab (CHEMBL3544991) on Growth/differentiation factor 8](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL3544991) · mechanism · max phase 2 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Growth/differentiation factor 8 inhibitor"

## Admitted findings

### ChEMBL: drugs on MSTN and approval for Duchenne muscular dystrophy  `find-0016`

ChEMBL: 7 drugs with a recorded mechanism on Growth/differentiation factor 8 (CHEMBL3407325). None is recorded as approved for an indication matching 'Duchenne muscular dystrophy'.
  DOMAGROZUMAB (CHEMBL3544991): Growth/differentiation factor 8 inhibitor; highest phase 2; for Duchenne muscular dystrophy: 2
  RAMATERCEPT (CHEMBL2108674): Growth/differentiation factor 8 inhibitor; highest phase 2; for Duchenne muscular dystrophy: 2
  APITEGROMAB (CHEMBL4594326): Growth/differentiation factor 8 inhibitor; highest phase 3
  LANDOGROZUMAB (CHEMBL3545072): Growth/differentiation factor 8 inhibitor; highest phase 2
  STAMULUMAB (CHEMBL2108051): Growth/differentiation factor 8 inhibitor; highest phase 2
  TREVOGRUMAB (CHEMBL3545374): Growth/differentiation factor 8 inhibitor; highest phase 2
  PF-03446879 (CHEMBL2109522): Growth/differentiation factor 8 inhibitor; highest phase -1

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL3407325

### PF-06252616 phase 2 stopped for lack of efficacy  `find-0008`

The phase 2 Duchenne muscular dystrophy study of PF-06252616 (NCT02310763) was terminated; results were posted, and the listed reason was lack of efficacy. This is negative clinical evidence for myostatin-directed treatment, though the search result does not provide outcome measurements.

- score: 0.99
- review: The cited trial record states that the Duchenne study of PF-06252616 was terminated for lack of efficacy, providing specific negative clinical evidence for myostatin-directed treatment.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/study/NCT02310763
- quote (verified against tool result): "Reason for termination: Lack of Efficacy"

### PF-06252616 extension phase 2 stopped for lack of efficacy  `find-0009`

The open-label extension study (NCT02907619) was terminated for lack of efficacy, with results posted. The search also found no phase 3 trials matching Duchenne muscular dystrophy, MSTN, and posted results; that search result alone does not establish whether other phase 3 studies exist under different terms.

- score: 0.99
- review: The cited trial record states that the PF-06252616 extension in boys with Duchenne muscular dystrophy was terminated for lack of efficacy, providing relevant clinical counter-evidence.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/study/NCT02907619
- quote (verified against tool result): "Reason for termination: Lack of Efficacy"

### Domagrozumab phase 2 failed for lack of efficacy  `find-0011`

The domagrozumab phase 2 study NCT02310763 was terminated for lack of efficacy, and results were posted. This opposes MSTN as a Duchenne muscular dystrophy target based on this trial.

- score: 0.90
- review: The cited trial excerpt directly identifies a Phase 2 Duchenne muscular dystrophy study and states it was terminated for lack of efficacy, providing relevant counter-evidence about the target.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/study/NCT02310763
- quote (verified against tool result): "Reason for termination: Lack of Efficacy"

### NCT02907619 displayed outcomes are safety measures  `find-0014`

The retrieved excerpt shows ten primary safety outcomes: dose reduction or temporary discontinuation due to AEs (0 in each sequence; total 0/59); severe TEAEs (3, 0, 1; total 4/59); discontinuations due to TEAEs (0, 0, 1; total 1/59); and hematology abnormalities (0, 0, 0; total 0), coagulation abnormalities (0, 0, 1; total 1), liver abnormalities (0, 0, 0; total 0), renal abnormalities (0, 0, 0; total 0), electrolyte abnormalities (0, 0, 0; total 0), hormone abnormalities (0, 0, 0; total 0), and clinical chemistry abnormalities (0, 0, 0; total 0). This open-label extension excerpt does not show an efficacy endpoint or efficacy result and therefore does not establish clinical efficacy for MSTN targeting in Duchenne muscular dystrophy.

- score: 0.87
- review: The excerpt supports the reported safety outcomes, including severe TEAEs in 4/59 participants and one TEAE-related discontinuation, which are relevant safety evidence; the displayed results provide no efficacy endpoint or result.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT02907619
- quote (verified against tool result): "50 outcome measures posted; showing first 10"

## Other review decisions

- **defer** `find-0006` MSTN has been tested in DMD, with no recorded approval — The excerpt supports phase 2 development and no recorded approval, but provides no clinical outcome showing whether MSTN targeting benefits DMD.
- **defer** `find-0013` NCT02310763 displayed outcomes are safety measures — The excerpt supports that the displayed outcomes are safety measures, but it does not establish that no efficacy endpoint or result was reported for the trial.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
