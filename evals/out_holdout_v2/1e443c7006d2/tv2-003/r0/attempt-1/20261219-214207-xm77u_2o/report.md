# Mycelia run report

**Goal:** Is there clinical evidence that JAK2 is a valid drug target for myelofibrosis?

Cycles: 3 · artifacts: 8 · skills induced: 0 · elapsed: 237.1s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 41 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 29 | 848,529 | 9,356 | 20 |
| review | 7 | 78,377 | 1,185 | 0 |
| plan | 3 | 34,406 | 1,574 | 0 |
| conclude | 2 | 24,557 | 737 | 0 |
| evidence_check | 0 | 0 | 0 | 12 |
| total | 41 | 985,869 | 12,852 | 32 |

Run time 237s

**Jobs** 8 completed · 0 failed · 0 cancelled · 6 open questions

**Distinct results supporting admitted or deferred claims** 6 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that JAK2 is a valid drug target for myelofibrosis?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is JAK2 a valid drug target for myelofibrosis: supported, not supported or unclear? | question |
| Target | JAK2 | question |
| Disease | myelofibrosis | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on JAK2, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "JAK2" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on JAK2 for myelofibrosis (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on JAK2 in myelofibrosis: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Supported.** ChEMBL lists fedratinib, pacritinib, and ruxolitinib as approved JAK2 inhibitors for primary myelofibrosis, and the ruxolitinib phase 3 trial reported a significant spleen-volume benefit. A small early-phase BMS-911543 study reported no responses in its displayed dose groups, but it does not establish failure for the full study and does not outweigh the approved treatments and positive phase 3 evidence.

- evidence for: `find-0021`, `find-0008`
- evidence against: `find-0012`
- strongest evidence for: `ev-FDA-NDA208712`
- strongest evidence against: none found
- evidence status: The evidence found supports the claim.
- missing: no posted results for NCT03165734; no posted results for NCT07998640; no posted results for NCT07357727; no posted results for NCT07989449
- Review: The findings report JAK2 inhibitors approved for primary myelofibrosis and a significant ruxolitinib phase 3 spleen-volume benefit; the BMS-911543 cohorts qualify the evidence without establishing failure or a blocking safety or regulatory problem.

## Evidence records

- **`ev-CHEMBL-CHEMBL1287853-CHEMBL2971`** [ChEMBL mechanism: fedratinib (CHEMBL1287853) on Tyrosine-protein kinase JAK2](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1287853) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Tyrosine-protein kinase JAK2 inhibitor"
- **`ev-CHEMBL-CHEMBL1795071-CHEMBL2971`** [ChEMBL mechanism: ruxolitinib (CHEMBL1795071) on Tyrosine-protein kinase JAK2](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1795071) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Tyrosine-protein kinase JAK2 inhibitor"
- **`ev-CHEMBL-CHEMBL2035187-CHEMBL2971`** [ChEMBL mechanism: pacritinib (CHEMBL2035187) on Tyrosine-protein kinase JAK2](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL2035187) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Tyrosine-protein kinase JAK2 inhibitor"
- **`ev-CHEMBL-CHEMBL4297216-CHEMBL2971`** [ChEMBL mechanism: fedratinib (CHEMBL4297216) on Tyrosine-protein kinase JAK2](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL4297216) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Tyrosine-protein kinase JAK2 inhibitor"
- **`ev-CHEMBL-CHEMBL5095049-CHEMBL2971`** [ChEMBL mechanism: pacritinib (CHEMBL5095049) on Tyrosine-protein kinase JAK2](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL5095049) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Tyrosine-protein kinase JAK2 inhibitor"
- **`ev-FDA-NDA208712`** [FDA application NDA208712: VONJO (SOBI)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=208712) · approval · approved · stance for (FDA approval 2022-02-28)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2022-02-28"
- **`ev-FDA-NDA212327`** [FDA application NDA212327: INREBIC (BRISTOL-MYERS)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=212327) · approval · approved · stance for (FDA approval 2019-08-16)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2019-08-16"
- **`ev-LABEL-4b5ab444-0e1a-4984-99db-76ad11a298ee`** [FDA label for Vonjo (set 4b5ab444-0e1a-4984-99db-76ad11a298ee)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=4b5ab444-0e1a-4984-99db-76ad11a298ee) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE VONJO is indicated for the treatment of adults with intermediate or high-risk primary or secondary (post-polycythemia vera or post-essential thrombocythemia) myelofibrosis (MF) with a platelet count below 50 × 10 9 /L. This indication is approved under accelerated approval ba"
- **`ev-LABEL-f0f55a2a-4e0c-4cba-8571-03e1424486d7`** [FDA label for Inrebic (set f0f55a2a-4e0c-4cba-8571-03e1424486d7)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=f0f55a2a-4e0c-4cba-8571-03e1424486d7) · label · label found · stance for (indication stated on the FDA label)
  - boxed warning: "WARNING: ENCEPHALOPATHY INCLUDING WERNICKE'S Serious and fatal encephalopathy, including Wernicke's, has occurred in patients treated with INREBIC. Wernicke's encephalopathy is a neurologic emergency."
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE INREBIC ® is indicated for the treatment of adult patients with intermediate-2 or high-risk primary or secondary (post-polycythemia vera or post-essential thrombocythemia) myelofibrosis (MF). INREBIC is a kinase inhibitor indicated for the treatment of adult patients with int"
- **`ev-NCT03165734`** [NCT03165734: A Phase 3 Study of Pacritinib in Patients With Primary Myelofibrosis, Post Polycythemia Vera Myelofibrosis, or Post-Essential Thrombocythemia Myelofibrosis](https://clinicaltrials.gov/study/NCT03165734) · ACTIVE_NOT_RECRUITING · completed no · results posted no · stance neutral (no outcome yet (active_not_recruiting))
  - licence: public domain (NLM) · source version 2026-11-27
  - primary endpoint: Spleen volume
  - primary endpoint: Total Symptom Score (TSS) (excluding tiredness)
- **`ev-NCT07357727`** [NCT07357727: A Phase 3 Study of Pelabresib (DAK539) and Ruxolitinib in Myelofibrosis (MF)](https://clinicaltrials.gov/study/NCT07357727) · RECRUITING · completed no · results posted no · stance neutral (no outcome yet (recruiting))
  - licence: public domain (NLM) · source version 2026-12-11
  - primary endpoint: Number of Participants with Splenic Response (SVR35) by Central Radiology Reads at Week 24 in participants with baseline total symptom score (TSS) ≥ 25
  - primary endpoint: Absolute change from baseline in total symptom score (TSS) at Week 24 in participants with baseline TSS ≥ 25
- **`ev-NCT07989449`** [NCT07989449: A Study to Evaluate INCA033989 Versus Best Available Therapy in Participants With Myelofibrosis and a CALR Mutation Previously Treated With JAK Inhibitors](https://clinicaltrials.gov/study/NCT07989449) · NOT_YET_RECRUITING · completed no · results posted no · stance neutral (no outcome yet (not_yet_recruiting))
  - licence: public domain (NLM) · source version 2026-12-11
  - primary endpoint: Percentage of participants achieving spleen volume reduction from baseline of ≥ 35% (SVR35)
  - primary endpoint: Percentage of participants achieving ≥ 50% reduction from baseline in Total Symptom Score (TSS50)
- **`ev-NCT07998640`** [NCT07998640: WJ01024 Plus Ruxolitinib Versus Ruxolitinib in Intermediate- or High-Risk Myelofibrosis](https://clinicaltrials.gov/study/NCT07998640) · NOT_YET_RECRUITING · completed no · results posted no · stance neutral (no outcome yet (not_yet_recruiting))
  - licence: public domain (NLM) · source version 2026-12-16
  - primary endpoint: Proportion of Participants With Spleen Volume Reduction >=35% (SVR35) at Week 24 - Investigator Assessment (Phase II)
  - primary endpoint: Proportion of Participants With Spleen Volume Reduction >=35% (SVR35) at Week 24 - Blinded Independent Review Committee (BIRC) Assessment (Phase III)
  - scope: conditions (MF) do not match myelofibrosis

## Admitted findings

### ChEMBL: drugs on JAK2 and approval for myelofibrosis  `find-0021`

ChEMBL: 23 drugs with a recorded mechanism on Tyrosine-protein kinase JAK2 (CHEMBL2971). Approved for an indication matching 'myelofibrosis': FEDRATINIB HYDROCHLORIDE (primary myelofibrosis), PACRITINIB CITRATE (primary myelofibrosis), RUXOLITINIB PHOSPHATE (primary myelofibrosis).
  FEDRATINIB HYDROCHLORIDE (CHEMBL4297216): Tyrosine-protein kinase JAK2 inhibitor; highest phase 4 (approved); for primary myelofibrosis: 4 (approved)
  PACRITINIB CITRATE (CHEMBL5095049): Tyrosine-protein kinase JAK2 inhibitor; highest phase 4 (approved); for primary myelofibrosis: 4 (approved)
  RUXOLITINIB PHOSPHATE (CHEMBL1795071): Tyrosine-protein kinase JAK2 inhibitor; highest phase 4 (approved); for primary myelofibrosis: 4 (approved)
  FEDRATINIB (CHEMBL1287853): Tyrosine-protein kinase JAK2 inhibitor; highest phase 4 (approved); for primary myelofibrosis: 3
  MOMELOTINIB (CHEMBL1078178): Tyrosine-protein kinase JAK2 inhibitor; highest phase 4 (approved); for primary myelofibrosis: 3
  PACRITINIB (CHEMBL2035187): Tyrosine-protein kinase JAK2 inhibitor; highest phase 4 (approved); for primary myelofibrosis: 2
  LESTAURTINIB (CHEMBL603469): Tyrosine-protein kinase JAK2 inhibitor; highest phase 3; for myelofibrosis: 1
  AZD-1480 (CHEMBL1231124): Tyrosine-protein kinase JAK2 inhibitor; highest phase 2; for primary myelofibrosis: 1
  NS-018 (CHEMBL4303389): Tyrosine-protein kinase JAK2 inhibitor; highest phase 2; for primary myelofibrosis: 1
  XL-019 (CHEMBL3545328): Tyrosine-protein kinase JAK2 inhibitor; highest phase 1; for myelofibrosis: 1
  BARICITINIB (CHEMBL2105759): Tyrosine-protein kinase JAK2 inhibitor; highest phase 4 (approved)
  DEURUXOLITINIB PHOSPHATE (CHEMBL4594382): Tyrosine-protein kinase JAK2 inhibitor; highest phase 4 (approved)
  FILGOTINIB (CHEMBL3301607): Tyrosine-p

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2971

### JAK2 inhibitors have approved myelofibrosis indications  `find-0007`

ChEMBL lists fedratinib, pacritinib, and ruxolitinib as JAK2 inhibitors approved for primary myelofibrosis, supporting clinical tractability of JAK2 in this disease.

- score: 0.99
- review: The excerpt identifies fedratinib, pacritinib, and ruxolitinib as JAK2 inhibitors approved for primary myelofibrosis, directly supporting clinical tractability of JAK2 in the disease.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2971
- quote (verified against tool result): "Approved for an indication matching 'myelofibrosis': FEDRATINIB HYDROCHLORIDE (primary myelofibrosis), PACRITINIB CITRATE (primary myelofibrosis), RUXOLITINIB PHOSPHATE (primary myelofibrosis)."

### Approved JAK2 inhibitors for primary myelofibrosis  `find-0006`

ChEMBL records fedratinib, pacritinib, and ruxolitinib as JAK2 inhibitors approved for primary myelofibrosis, supporting JAK2 as a drug target for the disease.

- score: 0.96
- review: The excerpt identifies fedratinib, pacritinib, and ruxolitinib as JAK2 inhibitors approved for primary myelofibrosis, directly supporting the claim.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2971
- quote (verified against tool result): "Approved for an indication matching 'myelofibrosis': FEDRATINIB HYDROCHLORIDE (primary myelofibrosis), PACRITINIB CITRATE (primary myelofibrosis), RUXOLITINIB PHOSPHATE (primary myelofibrosis)."

### BMS-911543 stopped with no responses in reported Phase I cohorts  `find-0012`

The JAK2-inhibitor study was terminated for portfolio/business reasons, so the stop itself does not establish clinical failure. However, its posted results report zero participants with best overall response in each of the displayed Phase I dose groups. These small early-phase cohorts qualify the clinical case; the returned results do not establish an efficacy conclusion for the full study.

- score: 0.96
- review: The posted results show zero participants with best overall response in every displayed Phase I dose group, while the excerpt says termination was for portfolio/business reasons and does not establish failure across the full study.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT01236352
- quote (verified against tool result): "5 mg Phase I n=4: 0 vs 10 mg Phase I n=4: 0"

### Pacritinib provides clinical evidence relevant to JAK2, with target attribution limited  `find-0018`

The abstract reports significant, sustained spleen-volume and symptom reduction with pacritinib, and identifies it as an inhibitor of both JAK2 and FLT3. The clinical activity supports JAK2 as a plausible myelofibrosis target, but this multi-target drug does not establish that JAK2 inhibition alone caused the benefit.

- score: 0.95
- review: The excerpt reports significant, sustained clinical benefit with pacritinib and identifies it as a dual JAK2/FLT3 inhibitor, supporting relevance to JAK2 while leaving the benefit unattributed to JAK2 inhibition alone.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3Apacritinib+AND+TITLE_ABS%3Amyelofibrosis
- quote (verified against tool result): "Pacritinib, which inhibits both JAK2 and FLT3"

### Pacritinib approval is contingent on confirmatory benefit  `find-0014`

The label describes pacritinib’s myelofibrosis indication as accelerated approval based on spleen volume reduction, with continued approval potentially contingent on verification and description of clinical benefit. This qualifies the clinical support for JAK2 in myelofibrosis.

- score: 0.94
- review: The label directly states that pacritinib’s myelofibrosis indication received accelerated approval based on spleen volume reduction and that continued approval may depend on confirmatory clinical benefit, materially qualifying the clinical support.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4b5ab444-0e1a-4984-99db-76ad11a298ee
- quote (verified against tool result): "This indication is approved under accelerated approval based on spleen volume reduction. Continued approval for this indication may be contingent upon verification and description of clinical benefit in a confirmatory trial(s)."

### COMFORT-II phase 3 posted positive results  `find-0008`

The completed phase 3 COMFORT-II trial of ruxolitinib versus best available therapy posted results. At week 48, the primary endpoint difference in participants with at least 35% spleen-volume reduction was 28.1 percentage points (95% CI 21.3 to 36.6; p<0.0001; 28.5% vs 0%). This supports JAK2 target validity; the reported endpoint is spleen-volume reduction.

- score: 0.92
- review: The excerpt reports a statistically significant improvement in the primary spleen-volume endpoint for ruxolitinib versus best available therapy in the myelofibrosis trial, providing specific positive clinical evidence.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00934544
- quote (verified against tool result): "difference 28.1, 95% CI 21.3 to 36.6, p=<0.0001"

### Pacritinib showed a symptom benefit in one dosing arm  `find-0017`

In the posted phase 3 results, twice-daily pacritinib had more participants with Total Symptom Score reduction than best available therapy (24/74 vs 10/72; p=0.0106). The once-daily comparison was not significant, and the pooled comparison was also not significant (p=0.0791). This is clinical evidence beyond spleen-volume reduction, with the benefit limited to the twice-daily comparison.

- score: 0.91
- review: The posted results report greater TSS reduction with twice-daily pacritinib than best available therapy (24/74 vs 10/72; p=0.0106), supporting a dosing-arm-specific clinical symptom benefit while the claim accurately notes the nonsignificant once-daily and pooled comparisons.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT02055781
- quote (verified against tool result): "Pacritinib, Twice Daily vs Best Available Therapy: p=0.0106"

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
