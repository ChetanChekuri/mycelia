# Mycelia run report

**Goal:** Is there clinical evidence that FFAR1 is a valid drug target for type 2 diabetes mellitus?

Cycles: 3 · artifacts: 16 · skills induced: 0 · elapsed: 353.4s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 48 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 27 | 846,864 | 10,167 | 19 |
| review | 11 | 123,393 | 2,282 | 0 |
| followup | 5 | 132,662 | 2,389 | 3 |
| plan | 3 | 34,227 | 1,436 | 0 |
| conclude | 2 | 25,136 | 1,115 | 0 |
| evidence_check | 0 | 0 | 0 | 5 |
| total | 48 | 1,162,282 | 17,389 | 27 |

Run time 353s

**Jobs** 7 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 7 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that FFAR1 is a valid drug target for type 2 diabetes mellitus?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is FFAR1 a valid drug target for type 2 diabetes mellitus: supported, not supported or unclear? | question |
| Target | FFAR1 | question |
| Disease | type 2 diabetes mellitus | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on FFAR1, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "FFAR1" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on FFAR1 for type 2 diabetes mellitus (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on FFAR1 in type 2 diabetes mellitus: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Unclear.** Fasiglifam, an FFAR1 agonist, reduced HbA1c in a Phase 3 trial, supporting clinical efficacy. However, its development for type 2 diabetes was terminated over liver safety concerns, and no FFAR1 drug is recorded as approved for this disease; the findings do not establish whether the safety issue is specific to fasiglifam or reflects FFAR1 targeting more broadly.

- evidence for: `find-0023`
- evidence against: `find-0025`, `find-0029`
- strongest evidence for: none found
- strongest evidence against: none found
- evidence status: There is evidence of benefit, with a blocking problem.
- blocking problem: Fasiglifam development was terminated over potential liver safety concerns [find-0025].
- Review: no decisive answer claimed Follow-up on "Did another FFAR1 drug show positive late-phase results in type 2 diabetes without a safety-related development stop?" ran (0 admitted); first answer was Unclear.

## Evidence records

- **`ev-CHEMBL-CHEMBL1829174-CHEMBL4422`** [ChEMBL mechanism: fasiglifam (CHEMBL1829174) on Free fatty acid receptor 1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1829174) · mechanism · max phase 3 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Free fatty acid receptor 1 positive allosteric modulator"
- **`ev-NCT01609582`** [NCT01609582: Study of TAK-875 in Adults With Type 2 Diabetes and Cardiovascular Disease or Risk Factors for Cardiovascular Disease](https://clinicaltrials.gov/study/NCT01609582) · TERMINATED · completed no · results posted yes · stance neutral (stopped for a reason other than efficacy)
  - licence: public domain (NLM) · source version 2015-10-19
  - primary endpoint: Time to First Occurrence of Any Component of Primary Major Adverse Cardiovascular Event (MACE) Composite
  - why stopped: "Due to potential concerns about liver safety (See Detailed Description)"
  - scope: conditions (Type 2 Diabetes, Cardiovascular Disease) do not match type 2 diabetes mellitus
- **`ev-NCT01647542`** [NCT01647542: Study to Evaluate the Efficacy and Safety of Daily Oral TAK-875 25 and 50mg in Asia Pacific Adults With Type 2 Diabetes](https://clinicaltrials.gov/study/NCT01647542) · TERMINATED · completed no · results posted yes · stance neutral (stopped for a reason other than efficacy)
  - licence: public domain (NLM) · source version 2015-11-11
  - primary endpoint: Change From Baseline in HbA1c at Week 24 (p=<0.001)
  - why stopped: "Due to potential concerns about liver safety (See Detailed Description)"
- **`ev-NCT01834274`** [NCT01834274: Comparison of Fasiglifam (TAK-875) With Sitagliptin When Used in Combination With Metformin in Patients With Type 2 Diabetes](https://clinicaltrials.gov/study/NCT01834274) · TERMINATED · completed no · results posted yes · stance neutral (stopped for a reason other than efficacy)
  - licence: public domain (NLM) · source version 2015-09-28
  - primary endpoint: Change From Baseline in Glycosylated Hemoglobin (HbA1c)
  - why stopped: "Due to potential concerns about liver safety (See Detailed Description)"

## Admitted findings

### ChEMBL: drugs on FFAR1 and approval for type 2 diabetes mellitus  `find-0029`

ChEMBL: 3 drugs with a recorded mechanism on Free fatty acid receptor 1 (CHEMBL4422). None is recorded as approved for an indication matching 'type 2 diabetes mellitus'.
  FASIGLIFAM (CHEMBL1829174): Free fatty acid receptor 1 positive allosteric modulator; highest phase 3; for type 2 diabetes mellitus: 3
  LY2881835 (CHEMBL3915620): Free fatty acid receptor 1 agonist; highest phase 1; for type 2 diabetes mellitus: 1
  SETOGEPRAM (CHEMBL4297635): Free fatty acid receptor 1 agonist; highest phase 2

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL4422

### Fasiglifam development ended over liver safety  `find-0018`

Fasiglifam reached phase 3 in type 2 diabetes, but its clinical development was terminated after liver safety concerns arose. This materially weakens the case for FFAR1 as a viable clinical target, though it does not by itself disprove efficacy or target biology.

- score: 0.98
- review: The cited phase III study excerpt directly states that global clinical development of fasiglifam was terminated after liver safety concerns arose, materially qualifying FFAR1’s clinical viability.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3Afasiglifam+AND+TITLE_ABS%3Adiabetes
- quote (verified against tool result): "concerns about liver safety arose and the clinical development of fasiglifam was terminated after this trial was completed."

### Fasiglifam development stopped over liver safety  `find-0020`

Multiple fasiglifam trials in type 2 diabetes were terminated over potential liver-safety concerns, including a phase 3 study. This qualifies the clinical viability of the FFAR1 approach; it does not refute fasiglifam’s agonist mechanism.

- score: 0.98
- review: The excerpt directly shows multiple type 2 diabetes fasiglifam trials, including phase 3 studies, were terminated over potential liver-safety concerns, materially qualifying clinical viability.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=type+2+diabetes+mellitus&intr=fasiglifam
- quote (verified against tool result): "PHASE3] TERMINATED · results posted — STOPPED: Due to potential concerns about liver safety"

### Fasiglifam is an FFAR1 agonist  `find-0014`

The retrieved abstract describes fasiglifam as a selective FFAR1/GPR40 agonist, linking the drug with the target used in the phase 3 outcome evidence.

- score: 0.96
- review: The excerpt identifies TAK-875 (fasiglifam) as a GPR40 agonist and identifies GPR40 as FFAR1.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3Afasiglifam+AND+TITLE_ABS%3Atype+2+diabetes
- quote (verified against tool result): "Selective free fatty acid receptor 1 (FFAR1)/GPR40 agonist fasiglifam"

### Liver safety concerns ended fasiglifam development  `find-0016`

A retrieved 2015 abstract reports that fasiglifam development was terminated after phase III because of liver safety concerns. This qualifies the target’s clinical case by indicating a safety limitation for this drug; the excerpt does not establish that the liability is caused by FFAR1 activation itself.

- score: 0.96
- review: The cited 2015 abstract reports liver safety concerns and termination of fasiglifam development after the phase III trial, materially qualifying the clinical case while not attributing the liability to FFAR1 activation itself.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3Afasiglifam+AND+TITLE_ABS%3Atype+2+diabetes
- quote (verified against tool result): "clinical development of fasiglifam was terminated after this trial was completed"

### Fasiglifam reduced HbA1c versus placebo in a Phase 3 trial  `find-0023`

The completed Phase 3 NCT01456195 trial had posted results. Compared with placebo, fasiglifam 25 mg reduced HbA1c by 0.48 percentage points (95% CI -0.72 to -0.24, p<0.001), and 50 mg reduced it by 0.76 points (95% CI -1.00 to -0.52, p<0.001). This supports clinically meaningful glycemic efficacy, though the result does not establish long-term benefit or safety.

- score: 0.95
- review: The posted Phase 3 results directly support the stated HbA1c reductions versus placebo, with confidence intervals excluding zero and p<0.001.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT01456195
- quote (verified against tool result): "Placebo vs Fasiglifam 25 mg: difference -0.48, 95% CI -0.72 to -0.24, p=<0.001"

### Liver safety concerns stopped fasiglifam development  `find-0025`

The Phase 3 search lists multiple fasiglifam trials as terminated with results posted because of potential liver safety concerns. The abstract also reports that global clinical development was terminated after a completed trial. This is a material safety limitation on the target's clinical case, despite the positive HbA1c result.

- score: 0.95
- review: The excerpt directly states that liver safety concerns arose in global trials and fasiglifam development was terminated, a material limitation on FFAR1’s clinical case.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3Afasiglifam+AND+TITLE_ABS%3Adiabetes
- quote (verified against tool result): "concerns about liver safety arose and the clinical development of fasiglifam was terminated after this trial was completed."

### Fasiglifam acts as an FFAR1 agonist  `find-0024`

The cited abstract identifies fasiglifam as a selective FFAR1/GPR40 agonist, linking its Phase 3 glycemic results to the target. This is pharmacologic evidence for FFAR1 tractability, not by itself proof that all effects are target-mediated.

- score: 0.91
- review: The excerpt identifies GPR40 as FFAR1 and describes fasiglifam as a GPR40 agonist, supporting the claim that it acts as an FFAR1 agonist.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3Afasiglifam+AND+TITLE_ABS%3Adiabetes
- quote (verified against tool result): "Selective free fatty acid receptor 1 (FFAR1)/GPR40 agonist fasiglifam (TAK-875)"

### Fasiglifam phase 3 program stopped over liver safety  `find-0008`

Multiple phase 3 TAK-875 (fasiglifam) trials in type 2 diabetes were terminated over potential liver safety concerns. One large terminated trial had posted results, but its reported primary MACE values were NA, so this record does not establish an efficacy outcome. The safety-related termination opposes FFAR1 target validity in this indication, while leaving efficacy unresolved.

- score: 0.88
- review: The excerpt directly records multiple phase 3 type 2 diabetes trials terminated over potential liver safety concerns, a material liability for target validity, though it does not support the claim about MACE values being NA.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=type+2+diabetes+mellitus&intr=TAK-875
- quote (verified against tool result): "TERMINATED · results posted — STOPPED: Due to potential concerns about liver safety"

### FFAR1 has reached late-stage clinical development  `find-0006`

ChEMBL records fasiglifam as an FFAR1 positive allosteric modulator with highest phase 3 for type 2 diabetes mellitus, supporting clinical interest in the target. ChEMBL records no drug as approved for an indication matching type 2 diabetes mellitus, so this does not establish an approved treatment or clinical efficacy.

- score: 0.83
- review: ChEMBL records fasiglifam as an FFAR1 modulator that reached phase 3 for type 2 diabetes, providing specific evidence of late-stage clinical development while appropriately making no efficacy claim.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL4422
- quote (verified against tool result): "FASIGLIFAM (CHEMBL1829174): Free fatty acid receptor 1 positive allosteric modulator; highest phase 3; for type 2 diabetes mellitus: 3"

## Other review decisions

- **defer** `find-0013` Fasiglifam improved HbA1c in a phase 3 trial — The excerpt supports fasiglifam’s HbA1c benefit, but does not establish that fasiglifam acts on FFAR1 as the claim asserts.
- **defer** `find-0030` No other recorded FFAR1 drug reached late phase — The phase records support the claim, but it is a bookkeeping summary of drug development stages and does not materially establish FFAR1’s validity for type 2 diabetes.
- **reject** `find-0011` Exploratory FFAR1 methylation association in adolescents with T2D — The excerpt does not mention the adolescent methylation study or support its reported findings.
- **reject** `find-0015` Liver safety concern stopped a phase 2 fasiglifam trial — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0021` Transporter effects may contribute to liver injury — the quoted text does not appear in the cited tool result — the summary is not grounded in that excerpt
- **reject** `find-0031` Fasiglifam had positive phase 3 results but a liver-safety stop — the quoted text does not appear in the cited tool result — the summary is not grounded in that excerpt

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
