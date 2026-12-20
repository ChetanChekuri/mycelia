# Mycelia run report

**Goal:** Is there clinical evidence that CD38 is a valid drug target for multiple myeloma?

Cycles: 2 · artifacts: 5 · skills induced: 0 · elapsed: 140.9s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 29 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 22 | 544,168 | 6,157 | 16 |
| review | 3 | 33,535 | 343 | 0 |
| plan | 2 | 22,634 | 887 | 0 |
| conclude | 2 | 24,345 | 584 | 0 |
| evidence_check | 0 | 0 | 0 | 14 |
| total | 29 | 624,682 | 7,971 | 30 |

Run time 141s

**Jobs** 6 completed · 0 failed · 0 cancelled · 6 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that CD38 is a valid drug target for multiple myeloma?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is CD38 a valid drug target for multiple myeloma: supported, not supported or unclear? | question |
| Target | CD38 | question |
| Disease | multiple myeloma | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on CD38, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "CD38" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on CD38 for multiple myeloma (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on CD38 in multiple myeloma: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Supported.** Daratumumab is an approved CD38-directed treatment for multiple myeloma, and a phase 3 combination trial reported improved progression-free survival. Infusion reactions and increased thrombocytopenia and neutropenia were reported, but the findings say these safety signals do not by themselves negate efficacy or target validity.

- evidence for: `find-0006`, `find-0007`, `ev-FDA-BLA761036`, `ev-LABEL-4bb241af-4299-4373-8762-2d6709515db0`
- evidence against: `find-0013`
- strongest evidence for: `ev-FDA-BLA761036`
- strongest evidence against: none found
- evidence status: The evidence found supports the claim.
- missing: no posted results for NCT03651128; no posted results for NCT07728188; no posted results for NCT05455320; no posted results for NCT04483739; no posted results for NCT05675319; no posted results for NCT06182774
- Review: The findings report CD38-directed daratumumab approval for multiple myeloma and improved progression-free survival in a phase 3 combination trial, with safety signals but no cited blocking development or regulatory problem.

## Evidence records

- **`ev-FDA-BLA761036`** (cited) [FDA application BLA761036: DARZALEX, DARZALEX IV (JANSSEN BIOTECH)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761036) · approval · approved · stance for (FDA approval 2015-11-16)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2015-11-16"
- **`ev-LABEL-4bb241af-4299-4373-8762-2d6709515db0`** (cited) [FDA label for Darzalex Faspro (set 4bb241af-4299-4373-8762-2d6709515db0)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=4bb241af-4299-4373-8762-2d6709515db0) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE DARZALEX FASPRO is a combination of daratumumab, a CD38-directed cytolytic antibody, and hyaluronidase, an endoglycosidase, indicated for the treatment of adult patients with: multiple myeloma in combination with bortezomib, lenalidomide, and dexamethasone for induction and c"
- **`ev-CHEMBL-CHEMBL1743007-CHEMBL4660`** [ChEMBL mechanism: daratumumab (CHEMBL1743007) on ADP-ribosyl cyclase/cyclic ADP-ribose hydrolase 1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1743007) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Lymphocyte differentiation antigen CD38 inhibitor"
- **`ev-CHEMBL-CHEMBL3545131-CHEMBL4660`** [ChEMBL mechanism: isatuximab (CHEMBL3545131) on ADP-ribosyl cyclase/cyclic ADP-ribose hydrolase 1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL3545131) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Lymphocyte differentiation antigen CD38 inhibitor"
- **`ev-CHEMBL-CHEMBL4594579-CHEMBL4660`** [ChEMBL mechanism: felzartamab (CHEMBL4594579) on ADP-ribosyl cyclase/cyclic ADP-ribose hydrolase 1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL4594579) · mechanism · max phase 3 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Lymphocyte differentiation antigen CD38 inhibitor"
- **`ev-FDA-BLA761113`** [FDA application BLA761113: SARCLISA (SANOFI AVENTIS US)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761113) · approval · approved · stance for (FDA approval 2020-03-02)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2020-03-02"
- **`ev-FDA-BLA761145`** [FDA application BLA761145: DARZALEX FASPRO (JANSSEN BIOTECH)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761145) · approval · approved · stance for (FDA approval 2020-05-01)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2020-05-01"
- **`ev-FDA-BLA761445`** [FDA application BLA761445: SARCLISA ESCENA (SANOFI-AVENTIS U.S. LLC)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761445) · approval · approved · stance for (FDA approval 2026-07-09)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2026-07-09"
- **`ev-LABEL-07730e8c-1340-4d30-8d71-e20f850db8da`** [FDA label for Sarclisa Escena (set 07730e8c-1340-4d30-8d71-e20f850db8da)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=07730e8c-1340-4d30-8d71-e20f850db8da) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE SARCLISA ESCENA is indicated: in combination with pomalidomide and dexamethasone, for the treatment of adult patients with multiple myeloma who have received at least 1 prior line of therapy including lenalidomide and a proteasome inhibitor. in combination with carfilzomib an"
- **`ev-NCT03651128`** [NCT03651128: Efficacy and Safety Study of bb2121 Versus Standard Regimens in Subjects With Relapsed and Refractory Multiple Myeloma (RRMM)](https://clinicaltrials.gov/study/NCT03651128) · COMPLETED · completed yes · results posted no · stance neutral (completed, but no results posted)
  - licence: public domain (NLM) · source version 2026-06-22
  - primary endpoint: Progression-free Survival (PFS)
- **`ev-NCT04483739`** [NCT04483739: Isa-KRd vs KRd in Newly Diagnosed Multiple Myeloma Patients Eligible for Autologous Stem Cell Transplantation (IsKia TRIAL)](https://clinicaltrials.gov/study/NCT04483739) · ACTIVE_NOT_RECRUITING · completed no · results posted no · stance neutral (no outcome yet (active_not_recruiting))
  - licence: public domain (NLM) · source version 2026-07-16
  - primary endpoint: Rate of MRD negativity after ASCT consolidation treatment by NGS
- **`ev-NCT05455320`** [NCT05455320: A Study Comparing Talquetamab in Combination With Daratumumab or in Combination With Daratumumab and Pomalidomide Versus Daratumumab in Combination With Pomalidomide and Dexamethasone in Participants With Multiple Myeloma That Returns After Treatment or is Resistant to Treatment](https://clinicaltrials.gov/study/NCT05455320) · ACTIVE_NOT_RECRUITING · completed no · results posted no · stance neutral (no outcome yet (active_not_recruiting))
  - licence: public domain (NLM) · source version 2026-12-18
  - primary endpoint: Progression-Free Survival (PFS)
- **`ev-NCT05675319`** [NCT05675319: Allogeneic Stem Cell Transplantation vs. Conventional Therapy as Salvage Therapy for Relapsed / Progressive Patients With Multiple Myeloma After First-line Therapy](https://clinicaltrials.gov/study/NCT05675319) · TERMINATED · completed no · results posted no · stance neutral (stopped for a reason other than efficacy)
  - licence: public domain (NLM) · source version 2026-01-05
  - primary endpoint: Overall survival at five years after randomization
  - why stopped: "The reason for the end of recruitment is that the recruitment target could not be achieved despite all efforts and the G-BA (financing party) does not consider a continuation of the AlloRelapseMM study to be expedient."
- **`ev-NCT06182774`** [NCT06182774: Fixed Duration vs Continuous Anti-CD38 Antibody Therapy Among Transplant Ineligible Older Adults With Newly-Diagnosed Multiple Myeloma](https://clinicaltrials.gov/study/NCT06182774) · RECRUITING · completed no · results posted no · stance neutral (no outcome yet (recruiting))
  - licence: public domain (NLM) · source version 2026-12-08
  - primary endpoint: Progression-Free Survival
- **`ev-NCT07728188`** [NCT07728188: A Study to Evaluate Adverse Events and Change in Disease Activity With Injected Etentamig Plus Oral Pomalidomide Versus Standard Therapies in Adults With Relapsed or Refractory Multiple Myeloma](https://clinicaltrials.gov/study/NCT07728188) · RECRUITING · completed no · results posted no · stance neutral (no outcome yet (recruiting))
  - licence: public domain (NLM) · source version 2026-11-17
  - primary endpoint: Safety Run-In: Number of Participants With Adverse Events (AE)s
  - primary endpoint: Randomized Portion: Complete Response (CR) or Better Rate Per Independent Review Committee (IRC) Assessment

## Admitted findings

### ChEMBL: drugs on CD38 and approval for multiple myeloma  `find-0015`

ChEMBL: 5 drugs with a recorded mechanism on ADP-ribosyl cyclase/cyclic ADP-ribose hydrolase 1 (CHEMBL4660). Approved for an indication matching 'multiple myeloma': DARATUMUMAB (multiple myeloma), ISATUXIMAB (multiple myeloma).
  DARATUMUMAB (CHEMBL1743007): Lymphocyte differentiation antigen CD38 inhibitor; highest phase 4 (approved); for multiple myeloma: 4 (approved)
  ISATUXIMAB (CHEMBL3545131): Lymphocyte differentiation antigen CD38 inhibitor; highest phase 4 (approved); for multiple myeloma: 4 (approved)
  FELZARTAMAB (CHEMBL4594579): Lymphocyte differentiation antigen CD38 inhibitor; highest phase 3; for multiple myeloma: 3
  MEZAGITAMAB (CHEMBL4297833): Lymphocyte differentiation antigen CD38 binding agent; highest phase 2; for multiple myeloma: 1
  HUMAX-IL15 (CHEMBL2109468): Lymphocyte differentiation antigen CD38 inhibitor; highest phase 2

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL4660

### CD38 drugs approved for multiple myeloma  `find-0006`

ChEMBL reports daratumumab and isatuximab as CD38 inhibitors, each at highest phase 4 and approved for multiple myeloma. This supports CD38 as a clinically validated drug target for the disease.

- score: 0.99
- review: ChEMBL identifies daratumumab and isatuximab as CD38 inhibitors approved for multiple myeloma, directly supporting clinical validation of CD38 as a target for the disease.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL4660
- quote (verified against tool result): "DARATUMUMAB (CHEMBL1743007): Lymphocyte differentiation antigen CD38 inhibitor; highest phase 4 (approved); for multiple myeloma: 4 (approved)"

### Daratumumab combination safety signals  `find-0013`

Published multiple myeloma trial abstracts report infusion-related reactions and higher rates of thrombocytopenia and neutropenia with daratumumab combinations. This qualifies the target’s clinical case by indicating safety liabilities; it does not by itself negate efficacy or target validity.

- score: 0.98
- review: The cited trial abstracts directly report infusion-related reactions and increased thrombocytopenia or neutropenia with daratumumab combinations, supporting a specific safety qualification.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3Adaratumumab+AND+TITLE_ABS%3A%22multiple+myeloma%22
- quote (verified against tool result): "associated with infusion-related reactions and higher rates of thrombocytopenia and neutropenia"

### Phase 3 daratumumab combination improved progression-free survival  `find-0007`

In the completed phase 3 NCT02252172 trial (enrollment 737), daratumumab plus lenalidomide and dexamethasone was favored over lenalidomide and dexamethasone for the primary PFS analysis: difference 0.56 (95% CI 0.43–0.73), p<0.0001. Results were posted. This supports CD38 as a drug target in multiple myeloma; the evidence is for daratumumab in combination therapy.

- score: 0.95
- review: The posted primary PFS analysis reports a significant advantage for the daratumumab combination over the control in a phase 3 multiple myeloma trial, providing direct clinical evidence relevant to CD38 targeting.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT02252172
- quote (verified against tool result): "has posted results: YES
  interventions: Daratumumab IV, Lenalidomide, Dexamethasone, Daratumumab SC
  published conclusion: if values below are raw counts/event terms without an effect estimate, call europepmc_abstracts with TITLE_ABS:<drug> AND TITLE_ABS:<disease> (use the drug name in interventions/title, not the gene symbol)
  posted outcome results:
  [PRIMARY] Progression-free Survival (PFS)"

## Other review decisions

- **reject** `find-0011` Daratumumab programme stopped for participation — the quoted text does not appear in the cited tool result — the summary is not grounded in that excerpt

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
