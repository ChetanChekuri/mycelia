# Mycelia run report

**Goal:** Is there clinical evidence that CTLA4 is a valid drug target for melanoma?

Cycles: 3 · artifacts: 8 · skills induced: 0 · elapsed: 231.3s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 40 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 28 | 773,492 | 9,502 | 20 |
| review | 7 | 78,094 | 1,374 | 0 |
| plan | 3 | 34,089 | 1,196 | 0 |
| conclude | 2 | 24,448 | 594 | 0 |
| evidence_check | 0 | 0 | 0 | 12 |
| total | 40 | 910,123 | 12,666 | 32 |

Run time 231s

**Jobs** 8 completed · 0 failed · 0 cancelled · 7 open questions

**Distinct results supporting admitted or deferred claims** 6 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that CTLA4 is a valid drug target for melanoma?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is CTLA4 a valid drug target for melanoma: supported, not supported or unclear? | question |
| Target | CTLA4 | question |
| Disease | melanoma | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on CTLA4, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "CTLA4" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on CTLA4 for melanoma (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on CTLA4 in melanoma: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Supported.** CTLA4 is a clinically validated melanoma drug target: ipilimumab is approved for melanoma, and a phase 3 trial found an overall survival benefit versus gp100. Ipilimumab had worse progression-free and overall survival than pembrolizumab in another phase 3 trial, which qualifies its relative efficacy but does not negate the approved melanoma precedent.

- evidence for: `find-0022`, `find-0007`, `ev-FDA-BLA125377`, `ev-LABEL-2265ef30-253e-11df-8a39-0800200c9a66`
- evidence against: `find-0016`
- strongest evidence for: `ev-FDA-BLA125377`
- strongest evidence against: none found
- evidence status: The evidence found supports the claim.
- missing: no posted results for NCT00257205
- Review: The findings show that ipilimumab, a CTLA4 inhibitor, is approved for melanoma and improved overall survival versus gp100; its weaker results versus pembrolizumab qualify relative efficacy but do not negate that clinical evidence.

## Evidence records

- **`ev-FDA-BLA125377`** (cited) [FDA application BLA125377: YERVOY (BRISTOL MYERS SQUIBB)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=125377) · approval · approved · stance for (FDA approval 2011-03-25)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2011-03-25"
- **`ev-LABEL-2265ef30-253e-11df-8a39-0800200c9a66`** (cited) [FDA label for YERVOY (set 2265ef30-253e-11df-8a39-0800200c9a66)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=2265ef30-253e-11df-8a39-0800200c9a66) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE YERVOY is a human cytotoxic T-lymphocyte antigen 4 (CTLA-4)-blocking antibody indicated for: Melanoma • Treatment of unresectable or metastatic melanoma in adults and pediatric patients 12 years and older as a single agent or in combination with nivolumab. (1.1) • Adjuvant tr"
- **`ev-CHEMBL-CHEMBL1789844-CHEMBL2364164`** [ChEMBL mechanism: ipilimumab (CHEMBL1789844) on Cytotoxic T-lymphocyte protein 4](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1789844) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Cytotoxic T-lymphocyte protein 4 inhibitor"
- **`ev-CHEMBL-CHEMBL2108658-CHEMBL2364164`** [ChEMBL mechanism: tremelimumab (CHEMBL2108658) on Cytotoxic T-lymphocyte protein 4](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL2108658) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Cytotoxic T-lymphocyte protein 4 inhibitor"
- **`ev-CHEMBL-CHEMBL4594456-CHEMBL2364164`** [ChEMBL mechanism: cadonilimab (CHEMBL4594456) on Cytotoxic T-lymphocyte protein 4](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL4594456) · mechanism · max phase 3 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Cytotoxic T-lymphocyte protein 4 inhibitor"
- **`ev-FDA-BLA761289`** [FDA application BLA761289: IMJUDO (ASTRAZENECA AB)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761289) · approval · approved · stance for (FDA approval 2022-10-21)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2022-10-21"
- **`ev-LABEL-6690679c-be2f-4588-a2e4-89fff74dd6be`** [FDA label for IMJUDO (set 6690679c-be2f-4588-a2e4-89fff74dd6be)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=6690679c-be2f-4588-a2e4-89fff74dd6be) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE IMJUDO is a cytotoxic T-lymphocyte-associated antigen 4 (CTLA-4) blocking antibody indicated: • in combination with durvalumab, for the treatment of adult patients with unresectable hepatocellular carcinoma (uHCC). ( 1.1 ) • in combination with durvalumab and platinum-based c"
  - scope: label indication does not mention melanoma
- **`ev-NCT00257205`** [NCT00257205: CP-675,206 Versus Either Dacarbazine Or Temozolomide In Patients Without Prior Therapy](https://clinicaltrials.gov/study/NCT00257205) · COMPLETED · completed yes · results posted no · stance neutral (completed, but no results posted)
  - licence: public domain (NLM) · source version 2012-07-02
  - primary endpoint: overall survival
- **`ev-NCT01515189`** [NCT01515189: Phase 3 Trial in Subjects With Metastatic Melanoma Comparing 3 mg/kg Ipilimumab Versus 10 mg/kg Ipilimumab](https://clinicaltrials.gov/study/NCT01515189) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2019-07-31
  - primary endpoint: Overall Survival (OS) (p=0.0400)
  - primary endpoint: "Overall Survival (OS)"
- **`ev-NCT02714218`** [NCT02714218: A Study of Two Different Dose Combinations of Nivolumab in Combination With Ipilimumab in Subjects With Previously Untreated, Unresectable or Metastatic Melanoma](https://clinicaltrials.gov/study/NCT02714218) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2022-06-24
  - primary endpoint: The Percentage of Participants With Drug-Related Grade 3 - 5 Adverse Events (AEs) (p=0.0144)
  - primary endpoint: "The Percentage of Participants With Drug-Related Grade 3 - 5 Adverse Events (AEs)"
- **`ev-NCT02905266`** [NCT02905266: A Safety and Efficacy Study of Multiple Administration Regimens for Nivolumab Plus Ipilimumab in Subjects With Melanoma](https://clinicaltrials.gov/study/NCT02905266) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2020-12-17
  - primary endpoint: Percentage of Participants Affected by Adverse Events (AEs) in the Broad Scope MedDRA Anaphylactic Reaction Standardized MedDRA Queries (SMQ)
  - primary endpoint: "Percentage of Participants Affected by Adverse Events (AEs) in the Broad Scope MedDRA Anaphylactic Reaction Standardized MedDRA Queries (SMQ)"

## Admitted findings

### ChEMBL: drugs on CTLA4 and approval for melanoma  `find-0022`

ChEMBL: 6 drugs with a recorded mechanism on Cytotoxic T-lymphocyte protein 4 (CHEMBL2364164). Approved for an indication matching 'melanoma': IPILIMUMAB (melanoma).
  IPILIMUMAB (CHEMBL1789844): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 4 (approved); for melanoma: 4 (approved)
  TREMELIMUMAB (CHEMBL2108658): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 4 (approved); for melanoma: 3
  CADONILIMAB (CHEMBL4594456): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 3; for melanoma: 2
  QUAVONLIMAB (CHEMBL4650419): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 3; for melanoma: 1
  ERFONRILIMAB (CHEMBL4650483): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 3
  ZALIFRELIMAB (CHEMBL4297876): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 2

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2364164

### CTLA4 has approved melanoma precedent  `find-0011`

ChEMBL links ipilimumab to CTLA4 inhibition and records it as approved for melanoma, supporting CTLA4 as a clinically validated target in this disease.

- score: 0.99
- review: The excerpt records ipilimumab as a CTLA4 inhibitor approved for melanoma, directly supporting clinical target precedent.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2364164
- quote (verified against tool result): "IPILIMUMAB (CHEMBL1789844): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 4 (approved); for melanoma: 4 (approved)"

### Ipilimumab underperformed pembrolizumab in advanced melanoma  `find-0016`

In a completed phase 3 trial, median PFS was 2.8 months with ipilimumab versus 5.5 months with pembrolizumab Q2W; 12-month OS was 58.2% versus 74.1%. This qualifies CTLA4’s relative clinical efficacy in advanced melanoma, though it does not negate the approved melanoma precedent.

- score: 0.99
- review: The completed phase 3 results directly report worse PFS and 12-month OS with ipilimumab than pembrolizumab, providing specific counter-evidence about CTLA4’s relative clinical efficacy in advanced melanoma.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT01866319
- quote (verified against tool result): "Ipilimumab n=278: 2.8 (95% CI 2.8–2.9) vs Pembrolizumab Q2W n=279: 5.5 (95% CI 3.4–6.9)"

### Phase 3 ipilimumab improved overall survival  `find-0007`

In the completed phase 3 NCT00094653 trial, results were posted. Ipilimumab plus gp100 improved overall survival versus gp100: 9.95 vs 6.44 months; the reported analysis was difference 0.68 (95% CI 0.55 to 0.85, p=0.0004). Ipilimumab monotherapy also improved overall survival versus gp100, with a reported difference of 0.66 (95% CI 0.51 to 0.87, p=0.0026). This clinical efficacy supports CTLA4 as a drug target in melanoma.

- score: 0.98
- review: The cited phase 3 results identify ipilimumab as an anti-CTLA4 intervention and report improved overall survival versus gp100, with statistically significant analyses for combination therapy and monotherapy.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00094653
- quote (verified against tool result): "Ipilimumab Plus gp100 vs gp100: difference 0.68, 95% CI 0.55 to 0.85, p=0.0004"

### CTLA4 has an approved melanoma drug  `find-0006`

ChEMBL lists ipilimumab as a CTLA4 inhibitor, with highest phase 4 and phase 4 approval for melanoma. This supports CTLA4 as a melanoma drug target.

- score: 0.95
- review: The cited ChEMBL excerpt identifies ipilimumab as a CTLA4 inhibitor approved for melanoma, directly supporting clinical validity of CTLA4 as a melanoma drug target.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2364164
- quote (verified against tool result): "IPILIMUMAB (CHEMBL1789844): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 4 (approved); for melanoma: 4 (approved)"

### Botensilimab melanoma study stopped by sponsor decision  `find-0012`

The phase 2 advanced melanoma study was terminated before completion, with the stated reason “Sponsor decision.” The record codes the stop as for a reason other than efficacy; it does not establish whether the decision was driven by safety or business factors, and this result does not independently verify botensilimab's CTLA4 mechanism.

- score: 0.92
- review: The cited trial record supports that the phase 2 advanced melanoma study was terminated for a sponsor decision, while the claim appropriately avoids inferring the reason or verifying CTLA4 mechanism.
- tool: `clinicaltrials_study`
- source: https://clinicaltrials.gov/study/NCT05529316
- quote (verified against tool result): "code stance: neutral (stopped for a reason other than efficacy)"

### Ipilimumab-containing regimen showed a PFS signal  `find-0018`

NCT03033576 was a completed phase 2 trial with results posted. Ipilimumab alone had median PFS of 2.7 months and an objective response rate of 9%; nivolumab plus ipilimumab had median PFS of 3.1 months and an objective response rate of 28%. The PFS comparison favored the combination (reported difference 0.63, 90% CI 0.41 to 0.97, p=0.04). This supports clinical precedent for CTLA4-directed treatment in melanoma, though the combination comparison does not isolate ipilimumab's contribution. Grade 3–5 adverse events related to study drugs were reported for 0 participants on ipilimumab and 1 on the combination, a sparse safety observation.

- score: 0.87
- review: The trial results support the reported PFS comparison and show clinical activity for ipilimumab in melanoma, while the claim appropriately notes that the combination result does not isolate ipilimumab’s contribution.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT03033576
- quote (verified against tool result): "difference 0.63, 90% CI 0.41 to 0.97, p=0.04"

## Other review decisions

- **defer** `find-0019` Bevacizumab addition did not significantly improve ipilimumab outcomes — The trial supports the neutral add-on comparison, but it does not establish whether ipilimumab or CTLA4 targeting is effective for melanoma.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
