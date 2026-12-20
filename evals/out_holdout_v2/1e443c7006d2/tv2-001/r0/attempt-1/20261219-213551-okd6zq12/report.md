# Mycelia run report

**Goal:** Is there clinical evidence that DPP4 is a valid drug target for type 2 diabetes mellitus?

Cycles: 2 · artifacts: 4 · skills induced: 0 · elapsed: 144.5s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 28 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 21 | 530,251 | 5,506 | 15 |
| review | 3 | 33,383 | 556 | 0 |
| plan | 2 | 22,620 | 790 | 0 |
| conclude | 2 | 24,062 | 548 | 0 |
| evidence_check | 0 | 0 | 0 | 13 |
| total | 28 | 610,316 | 7,400 | 28 |

Run time 144s

**Jobs** 6 completed · 0 failed · 0 cancelled · 4 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that DPP4 is a valid drug target for type 2 diabetes mellitus?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is DPP4 a valid drug target for type 2 diabetes mellitus: supported, not supported or unclear? | question |
| Target | DPP4 | question |
| Disease | type 2 diabetes mellitus | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on DPP4, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "DPP4" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on DPP4 for type 2 diabetes mellitus (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on DPP4 in type 2 diabetes mellitus: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Unclear.** ChEMBL lists seven DPP4 inhibitors approved for type 2 diabetes, and a phase 3 saxagliptin trial reported a significant HbA1c reduction. The dutogliptin trial ended for operational reasons without results, so it does not show an efficacy failure.

- evidence for: `find-0006`, `find-0007`
- strongest evidence for: `ev-FDA-NDA022426`
- strongest evidence against: none found
- evidence status: The evidence found supports the claim.
- missing: no posted results for NCT01968044; no posted results for NCT04564872; no posted results for NCT06107153
- Proposed Supported, downgraded to Unclear: review: The cited findings support the conclusion, but they do not establish the statement about the dutogliptin trial.

## Evidence records

- **`ev-CHEMBL-CHEMBL1201743-CHEMBL284`** [ChEMBL mechanism: saxagliptin (CHEMBL1201743) on Dipeptidyl peptidase 4](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1201743) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Dipeptidyl peptidase IV inhibitor"
- **`ev-CHEMBL-CHEMBL227529-CHEMBL284`** [ChEMBL mechanism: alogliptin benzoate (CHEMBL227529) on Dipeptidyl peptidase 4](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL227529) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Dipeptidyl peptidase IV inhibitor"
- **`ev-CHEMBL-CHEMBL237500-CHEMBL284`** [ChEMBL mechanism: linagliptin (CHEMBL237500) on Dipeptidyl peptidase 4](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL237500) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Dipeptidyl peptidase IV inhibitor"
- **`ev-FDA-NDA022426`** [FDA application NDA022426: ALOGLIPTIN AND PIOGLITAZONE, OSENI (TAKEDA PHARMS USA)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=022426) · approval · approved · stance for (FDA approval 2013-01-25)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2013-01-25"
- **`ev-FDA-NDA201280`** [FDA application NDA201280: TRADJENTA (BOEHRINGER INGELHEIM)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=201280) · approval · approved · stance for (FDA approval 2011-05-02)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2011-05-02"
- **`ev-FDA-NDA201281`** [FDA application NDA201281: JENTADUETO (BOEHRINGER INGELHEIM)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=201281) · approval · approved · stance for (FDA approval 2012-01-30)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2012-01-30"
- **`ev-FDA-NDA206073`** [FDA application NDA206073: GLYXAMBI (BOEHRINGER INGELHEIM)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=206073) · approval · approved · stance for (FDA approval 2015-01-30)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2015-01-30"
- **`ev-FDA-NDA208026`** [FDA application NDA208026: JENTADUETO XR (BOEHRINGER INGELHEIM)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=208026) · approval · approved · stance for (FDA approval 2016-05-27)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2016-05-27"
- **`ev-FDA-NDA212614`** [FDA application NDA212614: TRIJARDY XR (BOEHRINGER INGELHEIM)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=212614) · approval · approved · stance for (FDA approval 2020-01-27)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2020-01-27"
- **`ev-LABEL-3d02a4d4-d312-80b4-05c4-691b8f0aa7aa`** [FDA label for Jentadueto XR (set 3d02a4d4-d312-80b4-05c4-691b8f0aa7aa)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=3d02a4d4-d312-80b4-05c4-691b8f0aa7aa) · label · label found · stance for (indication stated on the FDA label)
  - boxed warning: "WARNING: LACTIC ACIDOSIS Postmarketing cases of metformin-associated lactic acidosis have resulted in death, hypothermia, hypotension, and resistant bradyarrhythmias. The onset of metformin-associated"
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE JENTADUETO XR is indicated as an adjunct to diet and exercise to improve glycemic control in adults with type 2 diabetes mellitus . Limitations of Use JENTADUETO XR is not recommended in patients with type 1 diabetes mellitus. JENTADUETO XR has not been studied in patients wi"
- **`ev-LABEL-642b1e90-701e-42f2-bac6-a4918738e2c9`** [FDA label for Alogliptin and Pioglitazone (set 642b1e90-701e-42f2-bac6-a4918738e2c9)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=642b1e90-701e-42f2-bac6-a4918738e2c9) · label · label found · stance for (indication stated on the FDA label)
  - boxed warning: "WARNING: CONGESTIVE HEART FAILURE Thiazolidinediones, including pioglitazone, which is a component of alogliptin and pioglitazone tablets, cause or exacerbate congestive heart failure in some patients"
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE Alogliptin and pioglitazone tablets are indicated as an adjunct to diet and exercise to improve glycemic control in adults with type 2 diabetes mellitus . Alogliptin and pioglitazone tablets are a combination of alogliptin, a dipeptidyl peptidase-4 inhibitor, and pioglitazone"
- **`ev-NCT00621140`** [NCT00621140: Efficacy and Safety of BI 1356 (Linagliptin) Versus Placebo in Type 2 Diabetic Patients With Insufficient Glycemic Control](https://clinicaltrials.gov/study/NCT00621140) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2014-02-17
  - primary endpoint: HbA1c Change From Baseline at Week 24 (p=<0.0001)
  - primary endpoint: "HbA1c Change From Baseline at Week 24"
- **`ev-NCT01968044`** [NCT01968044: A Phase IIIb Study to Evaluate the Safety and Efficacy of Gemigliptin in Type 2 Diabetes Mellitus Patients With Moderate or Severe Renal Impairment(GUARD Study)](https://clinicaltrials.gov/study/NCT01968044) · COMPLETED · completed yes · results posted no · stance neutral (completed, but no results posted)
  - licence: public domain (NLM) · source version 2016-03-23
  - primary endpoint: HbA1c change
  - scope: conditions (Type 2 DM Patients With Moderate or Severe Renal Impairment) do not match type 2 diabetes mellitus
- **`ev-NCT02856113`** [NCT02856113: Phase 3 Alogliptin Pediatric Study](https://clinicaltrials.gov/study/NCT02856113) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2022-10-19
  - primary endpoint: Change From Baseline in Glycosylated Hemoglobin (HbA1c) at Week 26 (p==0.782)
  - primary endpoint: "Change From Baseline in Glycosylated Hemoglobin (HbA1c) at Week 26"
  - scope: children only
- **`ev-NCT04564872`** [NCT04564872: HSK7653 Metformin Add-on Study in Patients With Type 2 Diabetes Mellitus](https://clinicaltrials.gov/study/NCT04564872) · COMPLETED · completed yes · results posted no · stance neutral (completed, but no results posted)
  - licence: public domain (NLM) · source version 2022-12-12
  - primary endpoint: HbA1c Change From Baseline at Week 24
- **`ev-NCT06107153`** [NCT06107153: Effect of Short-term Basal Insulin Initiation in Newly Diagnosed Type 2 Diabetes on 1-year Glycemic Control](https://clinicaltrials.gov/study/NCT06107153) · COMPLETED · completed yes · results posted no · stance neutral (completed, but no results posted)
  - licence: public domain (NLM) · source version 2025-03-30
  - primary endpoint: Hemoglobin A1c less than 7%
  - primary endpoint: Hemoglobin A1c less than 7%
  - scope: conditions (Type2diabetes) do not match type 2 diabetes mellitus

## Admitted findings

### ChEMBL: drugs on DPP4 and approval for type 2 diabetes mellitus  `find-0013`

ChEMBL: 19 drugs with a recorded mechanism on Dipeptidyl peptidase 4 (CHEMBL284). Approved for an indication matching 'type 2 diabetes mellitus': ALOGLIPTIN BENZOATE (type 2 diabetes mellitus), LINAGLIPTIN (type 2 diabetes mellitus), SAXAGLIPTIN HYDROCHLORIDE (type 2 diabetes mellitus), SITAGLIPTIN FUMARATE (type 2 diabetes mellitus), SITAGLIPTIN HYDROCHLORIDE MONOHYDRATE (type 2 diabetes mellitus), SITAGLIPTIN PHOSPHATE (type 2 diabetes mellitus), VILDAGLIPTIN (type 2 diabetes mellitus).
  ALOGLIPTIN BENZOATE (CHEMBL227529): Dipeptidyl peptidase IV inhibitor; highest phase 4 (approved); for type 2 diabetes mellitus: 4 (approved)
  LINAGLIPTIN (CHEMBL237500): Dipeptidyl peptidase IV inhibitor; highest phase 4 (approved); for type 2 diabetes mellitus: 4 (approved)
  SAXAGLIPTIN HYDROCHLORIDE (CHEMBL1201743): Dipeptidyl peptidase IV inhibitor; highest phase 4 (approved); for type 2 diabetes mellitus: 4 (approved)
  SITAGLIPTIN FUMARATE (CHEMBL5315049): Dipeptidyl peptidase IV inhibitor; highest phase 4 (approved); for type 2 diabetes mellitus: 4 (approved)
  SITAGLIPTIN HYDROCHLORIDE MONOHYDRATE (CHEMBL6068334): Dipeptidyl peptidase IV inhibitor; highest phase 4 (approved); for type 2 diabetes mellitus: 4 (approved)
  SITAGLIPTIN PHOSPHATE (CHEMBL1201174): Dipeptidyl peptidase IV inhibitor; highest phase 4 (approved); for type 2 diabetes mellitus: 4 (approved)
  VILDAGLIPTIN (CHEMBL142703): Dipeptidyl peptidase IV inhibitor; highest phase 4 (approved); for type 2 diabetes mellitus: 4 (approved)
  ANAGLIPTIN (CHEMBL1929396): Dipeptidyl peptidase IV inhibitor; highest phase 4 (approved); for type 2 diabetes mellitus: 3
  EVOGLIPTIN (CHEMBL1779710): Dipeptidyl peptidase IV inhibitor; highest phase 4 (approved); for type 2 diabetes mellitus: 3
  GOSOGLIPTIN (CHEMBL515387): Di

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284

### DPP4 inhibitors approved for type 2 diabetes  `find-0006`

ChEMBL lists seven DPP4 inhibitors as approved for type 2 diabetes mellitus, supporting DPP4 as a drug target for this disease.

- score: 0.98
- review: The excerpt identifies seven DPP4 inhibitors approved for type 2 diabetes, directly supporting DPP4 as a drug target for the disease.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284
- quote (verified against tool result): "Approved for an indication matching 'type 2 diabetes mellitus': ALOGLIPTIN BENZOATE"

### Phase 3 saxagliptin efficacy  `find-0007`

A completed phase 3 trial of saxagliptin plus metformin in adults with type 2 diabetes had posted results. At week 24, the primary HbA1c difference versus placebo plus metformin was −0.42 percentage points (95% CI −0.55 to −0.29; p<0.0001), supporting DPP4 as a drug target. This is one trial result and does not establish broader long-term benefit or safety.

- score: 0.96
- review: The posted Phase 3 results report a statistically significant HbA1c improvement with saxagliptin plus metformin versus placebo plus metformin, providing specific clinical efficacy evidence relevant to DPP4 targeting.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00661362
- quote (verified against tool result): "difference -0.42, 95% CI -0.55 to -0.29, p=<0.0001"

### Dutogliptin phase 3 stopped for operational reasons  `find-0011`

The phase 3 dutogliptin study in type 2 diabetes with renal impairment was terminated for technical/operational issues; no results were posted. This does not establish an efficacy failure or resolve DPP4 target validity.

- score: 0.85
- review: The cited record confirms the phase 3 study was terminated for technical or operational reasons, which is useful context and does not indicate an efficacy failure.
- tool: `clinicaltrials_study`
- source: https://clinicaltrials.gov/study/NCT00958269
- quote (verified against tool result): "why stopped: "Technical/operational issues""

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
