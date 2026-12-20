# Mycelia run report

**Goal:** Is there clinical evidence that TNF is a valid drug target for chronic heart failure?

Cycles: 2 · artifacts: 4 · skills induced: 0 · elapsed: 178.2s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 19 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 13 | 336,681 | 3,735 | 9 |
| review | 3 | 32,813 | 722 | 0 |
| plan | 2 | 22,283 | 948 | 0 |
| conclude | 1 | 12,755 | 329 | 0 |
| evidence_check | 0 | 0 | 0 | 8 |
| total | 19 | 404,532 | 5,734 | 17 |

Run time 178s

**Jobs** 4 completed · 0 failed · 0 cancelled · 8 open questions

**Distinct results supporting admitted or deferred claims** 2 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that TNF is a valid drug target for chronic heart failure?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is TNF a valid drug target for chronic heart failure: supported, not supported or unclear? | question |
| Target | TNF | question |
| Disease | chronic heart failure | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on TNF, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "TNF" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on TNF for chronic heart failure (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on TNF in chronic heart failure: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Unclear.** The findings do not establish that TNF inhibition benefits patients with chronic heart failure: ChEMBL records no TNF drug approval for that indication. The cited Cimzia approval and listed boxed warnings do not provide evidence of benefit or a blocking problem specific to heart failure.

- evidence against: `find-0014`, `find-0006`
- strongest evidence for: `ev-FDA-BLA125160`
- strongest evidence against: none found
- evidence status: The evidence found supports the claim.
- Review: no decisive answer claimed

## Evidence records

- **`ev-CHEMBL-CHEMBL1201572-CHEMBL1825`** [ChEMBL mechanism: etanercept (CHEMBL1201572) on Tumor necrosis factor](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1201572) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "TNF-alpha inhibitor"
- **`ev-CHEMBL-CHEMBL1201580-CHEMBL1825`** [ChEMBL mechanism: adalimumab (CHEMBL1201580) on Tumor necrosis factor](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1201580) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "TNF-alpha inhibitor"
- **`ev-CHEMBL-CHEMBL1201831-CHEMBL1825`** [ChEMBL mechanism: certolizumab pegol (CHEMBL1201831) on Tumor necrosis factor](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1201831) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "TNF-alpha inhibitor"
- **`ev-FDA-BLA125160`** [FDA application BLA125160: CIMZIA (UCB INC)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=125160) · approval · approved · stance for (FDA approval 2008-04-22)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2008-04-22"
- **`ev-FDA-BLA761058`** [FDA application BLA761058: ADALIMUMAB-ADBM, CYLTEZO (BOEHRINGER INGELHEIM)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761058) · approval · approved · stance for (FDA approval 2017-08-25)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2017-08-25"
- **`ev-FDA-BLA761059`** [FDA application BLA761059: ADALIMUMAB-BWWD, HADLIMA (SAMSUNG BIOEPIS CO LTD)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761059) · approval · approved · stance for (FDA approval 2019-07-23)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2019-07-23"
- **`ev-FDA-BLA761071`** [FDA application BLA761071: ADALIMUMAB, HYRIMOZ (SANDOZ INC)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761071) · approval · approved · stance for (FDA approval 2018-10-30)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2018-10-30"
- **`ev-FDA-BLA761118`** [FDA application BLA761118: ABRILADA (PFIZER INC)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761118) · approval · approved · stance for (FDA approval 2019-11-15)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2019-11-15"
- **`ev-FDA-BLA761154`** [FDA application BLA761154: ADALIMUMAB, HULIO (MYLAN PHARMS INC)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761154) · approval · approved · stance for (FDA approval 2020-07-06)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2020-07-06"
- **`ev-LABEL-115ea79b-7209-7f19-b35d-36ec0828fbf5`** [FDA label for Cyltezo (set 115ea79b-7209-7f19-b35d-36ec0828fbf5)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=115ea79b-7209-7f19-b35d-36ec0828fbf5) · label · label found · stance for (indication stated on the FDA label)
  - boxed warning: "WARNING: SERIOUS INFECTIONS AND MALIGNANCY WARNING: SERIOUS INFECTIONS AND MALIGNANCY See full prescribing information for complete boxed warning . SERIOUS INFECTIONS ( 5.1 , 6.1 ): Increased risk of "
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE CYLTEZO is a tumor necrosis factor (TNF) blocker indicated for: Reducing signs and symptoms, inducing major clinical response, inhibiting the progression of structural damage, and improving physical function in adult patients with moderately to severely active rheumatoid arth"
  - scope: label indication does not mention chronic heart failure
- **`ev-LABEL-b4c2c9dc-a0bb-4d64-a667-a67ebe88392d`** [FDA label for Cimzia (set b4c2c9dc-a0bb-4d64-a667-a67ebe88392d)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=b4c2c9dc-a0bb-4d64-a667-a67ebe88392d) · label · label found · stance for (indication stated on the FDA label)
  - boxed warning: "WARNING: SERIOUS INFECTIONS and MALIGNANCY SERIOUS INFECTIONS Patients treated with CIMZIA are at increased risk for developing serious infections that may lead to hospitalization or death [see Warnin"
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE CIMZIA is a tumor necrosis factor (TNF) blocker indicated for: Reducing signs and symptoms of Crohn's disease and maintaining clinical response in adult patients with moderately to severely active disease who have had an inadequate response to conventional therapy ( 1.1 ) Tre"
  - scope: label indication does not mention chronic heart failure

## Admitted findings

### ChEMBL: drugs on TNF and approval for chronic heart failure  `find-0014`

ChEMBL: 15 drugs with a recorded mechanism on Tumor necrosis factor (CHEMBL1825). None is recorded as approved for an indication matching 'chronic heart failure'.
  ADALIMUMAB (CHEMBL1201580): TNF-alpha inhibitor; highest phase 4 (approved)
  CERTOLIZUMAB PEGOL (CHEMBL1201831): TNF-alpha inhibitor; highest phase 4 (approved)
  ETANERCEPT (CHEMBL1201572): TNF-alpha inhibitor; highest phase 4 (approved)
  GOLIMUMAB (CHEMBL1201833): TNF-alpha inhibitor; highest phase 4 (approved)
  INFLIXIMAB (CHEMBL1201581): TNF-alpha inhibitor; highest phase 4 (approved)
  LENERCEPT (CHEMBL2108208): TNF-alpha inhibitor; highest phase 3
  NERELIMOMAB (CHEMBL2108566): TNF-alpha inhibitor; highest phase 3
  ONERCEPT (CHEMBL2107911): TNF-alpha inhibitor; highest phase 3
  ABBV-3373 (CHEMBL4297572): TNF-alpha binding agent; highest phase 2
  AFELIMOMAB (CHEMBL2108887): TNF-alpha inhibitor; highest phase 2
  AZ9773 (CHEMBL2109587): TNF-alpha inhibitor; highest phase 2
  OZORALIZUMAB (CHEMBL1743054): TNF-alpha inhibitor; highest phase 2
  PEGSUNERCEPT (CHEMBL1743057): TNF-alpha inhibitor; highest phase 2
  PLACULUMAB (CHEMBL2108739): TNF-alpha inhibitor; highest phase 2
  REMTOLUMAB (CHEMBL4297863): TNF-alpha inhibitor; highest phase 2

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1825

### Infliximab label carries a boxed safety warning  `find-0011`

The FDA label for INFLECTRA, a TNF blocker, has a boxed warning for serious infections and malignancy. This is a general safety concern relevant to treatment decisions in chronic heart failure; the supplied label excerpt does not document a heart-failure-specific warning.

- score: 0.95
- review: The cited FDA label directly establishes serious infection and malignancy boxed warnings for a TNF blocker, a material safety consideration for treatment decisions despite not being heart-failure-specific.
- tool: `drug_label`
- source: https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=37eaca10-d812-48bc-8b8e-b836bfa9968f
- quote (verified against tool result): "Increased risk of serious infections leading to hosp"

### No ChEMBL-recorded CHF approval for TNF drugs  `find-0006`

ChEMBL lists 15 drugs with recorded mechanisms on TNF, including five at highest phase 4, but none is recorded as approved for an indication matching chronic heart failure. This limits the indication-specific approval evidence and does not establish whether trials showed benefit or harm.

- score: 0.90
- review: The excerpt directly supports that ChEMBL records no TNF drug approval for chronic heart failure, a specific qualification of indication-specific approval evidence.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1825
- quote (verified against tool result): "None is recorded as approved for an indication matching 'chronic heart failure'."

## Other review decisions

- **defer** `find-0008` No recorded chronic heart failure approval — The excerpt supports that no TNF drug is recorded as approved for chronic heart failure, but this approval-record absence does not establish whether clinical evidence supports or challenges TNF as a target.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
