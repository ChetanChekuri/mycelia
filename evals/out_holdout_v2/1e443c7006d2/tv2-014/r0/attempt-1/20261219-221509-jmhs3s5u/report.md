# Mycelia run report

**Goal:** Is there clinical evidence that KEAP1 is a valid drug target for diabetic kidney disease?

Cycles: 2 · artifacts: 5 · skills induced: 0 · elapsed: 148.5s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 23 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 16 | 437,042 | 5,031 | 12 |
| review | 4 | 43,415 | 1,083 | 0 |
| plan | 2 | 22,400 | 892 | 0 |
| conclude | 1 | 12,692 | 535 | 0 |
| evidence_check | 0 | 0 | 0 | 8 |
| total | 23 | 515,549 | 7,541 | 20 |

Run time 148s

**Jobs** 4 completed · 0 failed · 0 cancelled · 8 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that KEAP1 is a valid drug target for diabetic kidney disease?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is KEAP1 a valid drug target for diabetic kidney disease: supported, not supported or unclear? | question |
| Target | KEAP1 | question |
| Disease | diabetic kidney disease | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on KEAP1, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "KEAP1" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on KEAP1 for diabetic kidney disease (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on KEAP1 in diabetic kidney disease: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Unclear.** The findings show no approved indication for diabetic kidney disease among the listed KEAP1 inhibitors, and dimethyl fumarate’s label covers multiple sclerosis rather than diabetic kidney disease. They provide no disease-specific trial outcomes, so they are too thin to decide whether KEAP1 is a valid target for this disease.

- evidence against: `find-0014`, `find-0008`, `find-0007`
- strongest evidence for: `ev-FDA-ANDA210305`
- strongest evidence against: none found
- evidence status: The evidence found supports the claim.
- Review: no decisive answer claimed

## Evidence records

- **`ev-CHEMBL-CHEMBL2107333-CHEMBL2069156`** [ChEMBL mechanism: dimethyl (CHEMBL2107333) on Kelch-like ECH-associated protein 1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL2107333) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Kelch-like ECH-associated protein 1 inhibitor"
- **`ev-CHEMBL-CHEMBL3989944-CHEMBL2069156`** [ChEMBL mechanism: diroximel (CHEMBL3989944) on Kelch-like ECH-associated protein 1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL3989944) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Kelch-like ECH-associated protein 1 inhibitor"
- **`ev-CHEMBL-CHEMBL589586-CHEMBL2069156`** [ChEMBL mechanism: monomethyl (CHEMBL589586) on Kelch-like ECH-associated protein 1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL589586) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Kelch-like ECH-associated protein 1 inhibitor"
- **`ev-FDA-ANDA210305`** [FDA application ANDA210305: DIMETHYL FUMARATE (CIPLA)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=210305) · approval · approved · stance for (FDA approval 2020-09-24)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2020-09-24"
- **`ev-FDA-ANDA210377`** [FDA application ANDA210377: DIMETHYL FUMARATE (MACLEODS PHARMS)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=210377) · approval · approved · stance for (FDA approval 2024-06-26)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2024-06-26"
- **`ev-FDA-ANDA210500`** [FDA application ANDA210500: DIMETHYL FUMARATE (HETERO LABS LTD III)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=210500) · approval · approved · stance for (FDA approval 2020-09-24)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2020-09-24"
- **`ev-FDA-ANDA210538`** [FDA application ANDA210538: DIMETHYL FUMARATE (ZYDUS PHARMS)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=210538) · approval · approved · stance for (FDA approval 2020-09-24)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2020-09-24"
- **`ev-FDA-NDA017788`** [FDA application NDA017788: RIMSO-50 (MYLAN INSTITUTIONAL)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=017788) · approval · approved · stance for (FDA approval 1978-04-04)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 1978-04-04"
- **`ev-FDA-NDA211855`** [FDA application NDA211855: VUMERITY (BIOGEN)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=211855) · approval · approved · stance for (FDA approval 2019-10-29)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2019-10-29"
- **`ev-LABEL-074d2820-6cb4-437a-8f6f-a21cb0a8ee02`** [FDA label for Dimethyl Fumarate (set 074d2820-6cb4-437a-8f6f-a21cb0a8ee02)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=074d2820-6cb4-437a-8f6f-a21cb0a8ee02) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE Dimethyl fumarate delayed-release capsules are indicated for the treatment of relapsing forms of multiple sclerosis (MS), to include clinically isolated syndrome, relapsing-remitting disease, and active secondary progressive disease, in adults. Dimethyl fumarate is indicated "
  - scope: label indication does not mention diabetic kidney disease
- **`ev-LABEL-2d74414f-6b83-4ea2-9a95-3cecabbce774`** [FDA label for Vumerity (set 2d74414f-6b83-4ea2-9a95-3cecabbce774)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=2d74414f-6b83-4ea2-9a95-3cecabbce774) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE VUMERITY is indicated for the treatment of relapsing forms of multiple sclerosis (MS), to include clinically isolated syndrome, relapsing-remitting disease, and active secondary progressive disease, in adults. VUMERITY is indicated for the treatment of relapsing forms of mult"
  - scope: label indication does not mention diabetic kidney disease

## Admitted findings

### ChEMBL: drugs on KEAP1 and approval for diabetic kidney disease  `find-0014`

ChEMBL: 3 drugs with a recorded mechanism on Kelch-like ECH-associated protein 1 (CHEMBL2069156). None is recorded as approved for an indication matching 'diabetic kidney disease'.
  DIMETHYL FUMARATE (CHEMBL2107333): Kelch-like ECH-associated protein 1 inhibitor; highest phase 4 (approved)
  DIROXIMEL FUMARATE (CHEMBL3989944): Kelch-like ECH-associated protein 1 inhibitor; highest phase 4 (approved)
  MONOMETHYL FUMARATE (CHEMBL589586): Kelch-like ECH-associated protein 1 inhibitor; highest phase 4 (approved)

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2069156

### Dimethyl fumarate label does not support a DKD indication  `find-0008`

The dimethyl fumarate label lists relapsing forms of multiple sclerosis and does not list diabetic kidney disease. It says the mechanism of therapeutic effect is unknown, so the label does not establish clinical validation of KEAP1 for diabetic kidney disease.

- score: 0.96
- review: The cited label specifies multiple sclerosis indications and states that dimethyl fumarate’s therapeutic mechanism is unknown, supporting the claim that it does not establish a DKD indication or KEAP1 validation.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=074d2820-6cb4-437a-8f6f-a21cb0a8ee02
- quote (verified against tool result): "The mechanism by which dimethyl fumarate (DMF) exerts its therapeutic effect in multiple sclerosis is unknown."

### No recorded diabetic kidney disease indication  `find-0007`

ChEMBL lists dimethyl fumarate, diroximel fumarate, and monomethyl fumarate as KEAP1 inhibitors with phase 4 status, but records no approved indication matching diabetic kidney disease. This does not establish clinical evidence for KEAP1 in that disease.

- score: 0.91
- review: The excerpt directly supports the specific qualification that ChEMBL records no approved indication matching diabetic kidney disease, while the claim appropriately limits what that absence establishes.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2069156
- quote (verified against tool result): "None is recorded as approved for an indication matching 'diabetic kidney disease'."

## Other review decisions

- **defer** `find-0010` Bardoxolone phase 3 stopped over safety concerns — The excerpt confirms the phase 3 trial stopped over safety concerns, but it does not support the claim’s inference about KEAP1 modulation.
- **defer** `find-0012` No recorded diabetic kidney disease approval — The excerpt supports that ChEMBL records no diabetic kidney disease approval, but this is an absence in the database and does not establish clinical evidence about KEAP1 target validity.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
