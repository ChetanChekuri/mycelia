# Mycelia run report

**Goal:** Is there clinical evidence that IL1B is a valid drug target for atherosclerotic cardiovascular disease?

Cycles: 3 · artifacts: 8 · skills induced: 0 · elapsed: 220.5s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 34 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 22 | 717,916 | 8,459 | 16 |
| review | 7 | 77,110 | 1,765 | 0 |
| plan | 3 | 33,907 | 1,603 | 0 |
| conclude | 2 | 23,263 | 838 | 0 |
| evidence_check | 0 | 0 | 0 | 7 |
| total | 34 | 852,196 | 12,665 | 23 |

Run time 220s

**Jobs** 6 completed · 0 failed · 0 cancelled · 7 open questions

**Distinct results supporting admitted or deferred claims** 6 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that IL1B is a valid drug target for atherosclerotic cardiovascular disease?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is IL1B a valid drug target for atherosclerotic cardiovascular disease: supported, not supported or unclear? | question |
| Target | IL1B | question |
| Disease | atherosclerotic cardiovascular disease | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on IL1B, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "IL1B" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on IL1B for atherosclerotic cardiovascular disease (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on IL1B in atherosclerotic cardiovascular disease: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Supported.** Canakinumab showed a statistically significant reduction in MACE at the 150 mg dose in a completed phase 3 trial, supporting clinical activity of IL1B inhibition in atherosclerotic cardiovascular disease. ChEMBL records no approved indication matching this disease, but that regulatory limitation does not negate the positive trial result; the findings report no blocking problem for the drug that showed benefit.

- evidence for: `find-0017`, `find-0014`
- evidence against: `find-0020`, `find-0012`
- strongest evidence for: `ev-FDA-BLA125249`
- strongest evidence against: none found
- evidence status: The evidence found supports the claim.
- Review: The findings report a significant MACE reduction for canakinumab at 150 mg and no blocking development or regulatory problem, while noting that the available safety summary is insufficient to assess safety.

## Evidence records

- **`ev-CHEMBL-CHEMBL1201834-CHEMBL1909490`** [ChEMBL mechanism: canakinumab (CHEMBL1201834) on Interleukin-1 beta](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1201834) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Interleukin-1 beta inhibitor"
- **`ev-FDA-BLA125249`** [FDA application BLA125249: ARCALYST (KINIKSA PHARMACEUTICALS (UK), LTD.)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=125249) · approval · approved · stance for (FDA approval 2008-02-27)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2008-02-27"
- **`ev-FDA-BLA125319`** [FDA application BLA125319: ILARIS (NOVARTIS PHARMS)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=125319) · approval · approved · stance for (FDA approval 2009-06-17)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2009-06-17"
- **`ev-LABEL-0fd0dcef-79c6-4489-a533-996aa5331d9c`** [FDA label for GUNA-HEMORRHOIDS (set 0fd0dcef-79c6-4489-a533-996aa5331d9c)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=0fd0dcef-79c6-4489-a533-996aa5331d9c) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "Take 15 minutes before meals."
  - scope: label indication does not mention atherosclerotic cardiovascular disease
- **`ev-LABEL-ad965f38-dd22-4607-a673-2fb92f3b527a`** [FDA label for Arcalyst (set ad965f38-dd22-4607-a673-2fb92f3b527a)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=ad965f38-dd22-4607-a673-2fb92f3b527a) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE ARCALYST (rilonacept) is an interleukin-1 blocker indicated for: Treatment of Cryopyrin-Associated Periodic Syndromes (CAPS), including Familial Cold Autoinflammatory Syndrome (FCAS), and Muckle-Wells Syndrome (MWS) in adults and children 12 years and older ( 1.1 , 14.1 ) Mai"
  - scope: label indication does not mention atherosclerotic cardiovascular disease
- **`ev-NCT01327846`** [NCT01327846: Cardiovascular Risk Reduction Study (Reduction in Recurrent Major CV Disease Events)](https://clinicaltrials.gov/study/NCT01327846) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2020-01-22
  - primary endpoint: Analysis of Core Phase First CEC Confirmed Major Adverse Cardiovascular Events (MACE) and Its Components (p=0.0648)
  - primary endpoint: Substudy 1 (Core Phase): Change From Baseline in Carotid Plaque Burden in the Bifurcation Region of the Index Carotid Artery
  - primary endpoint: "Analysis of Core Phase First CEC Confirmed Major Adverse Cardiovascular Events (MACE) and Its Components"
  - scope: conditions (Atherosclerosis) do not match atherosclerotic cardiovascular disease

## Admitted findings

### ChEMBL: drugs on IL1B and approval for atherosclerotic cardiovascular disease  `find-0020`

ChEMBL: 5 drugs with a recorded mechanism on Interleukin-1 beta (CHEMBL1909490). None is recorded as approved for an indication matching 'atherosclerotic cardiovascular disease'.
  CANAKINUMAB (CHEMBL1201834): Interleukin-1 beta inhibitor; highest phase 4 (approved); for atherosclerosis: 3
  RILONACEPT (CHEMBL1201830): Interleukin-1 beta inhibitor; highest phase 4 (approved)
  GEVOKIZUMAB (CHEMBL1743026): Interleukin-1 beta negative allosteric modulator; highest phase 3
  LUTIKIZUMAB (CHEMBL4594518): Interleukin-1 beta inhibitor; highest phase 3
  CDP-484 (CHEMBL2109459): Interleukin-1 beta inhibitor; highest phase 1

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1909490

### Canakinumab reduced MACE at the 150 mg dose  `find-0017`

Results were posted. In completed phase 3 trial NCT01327846, the 150 mg canakinumab group had a reported hazard-rate difference of 0.85 versus placebo (95% CI 0.74–0.98; p=0.0241), supporting clinical activity of IL-1β blockade in atherosclerosis. The 300 mg comparison was not statistically significant (p=0.0648). The returned results summary lists adverse-event terms but does not provide enough safety detail to assess a safety finding.

- score: 0.98
- review: The posted phase 3 results report lower MACE hazard with canakinumab 150 mg versus placebo (0.85; 95% CI 0.74–0.98; p=0.0241), supporting clinical activity of IL-1β blockade in atherosclerosis.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT01327846
- quote (verified against tool result): "Group II vs Group IV: difference 0.85, 95% CI 0.74 to 0.98, p=0.0241"

### Canakinumab showed a positive MACE result in one dose group  `find-0014`

In the completed phase 3 trial, Group II versus placebo had a reported difference of 0.85 (95% CI 0.74 to 0.98; p=0.0241) on the primary MACE outcome, supporting clinical activity of IL1B inhibition in atherosclerotic cardiovascular disease. The other reported dose comparisons were not statistically significant (p=0.0648 and p=0.1895). These results do not identify a failed or stopped programme or give a reason for stopping.

- score: 0.95
- review: The cited trial results report a significant reduction in primary MACE for the 150 mg canakinumab group versus placebo (difference 0.85, 95% CI 0.74–0.98; p=0.0241), supporting clinical activity of IL1B inhibition.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT01327846
- quote (verified against tool result): "Group II vs Group IV: difference 0.85, 95% CI 0.74 to 0.98, p=0.0241"

### Canakinumab acts directly on IL1B  `find-0007`

ChEMBL identifies canakinumab as an IL1B inhibitor at phase 4 overall. This confirms direct target action, but the record alone does not establish approval for atherosclerotic cardiovascular disease.

- score: 0.90
- review: The cited ChEMBL record identifies canakinumab as an IL1B inhibitor, supporting the claim of direct target action.
- tool: `chembl_target_mechanisms`
- source: https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL1201834/
- quote (verified against tool result): "phase 4  INHIBITOR  target CHEMBL1909490 — Interleukin-1 beta inhibitor"

### No matching approved indication recorded  `find-0012`

ChEMBL records canakinumab as an IL1B inhibitor that reached phase 4 and has an atherosclerosis association, but records no approved indication matching atherosclerotic cardiovascular disease. This is a regulatory limitation; it does not establish a safety problem or clinical failure.

- score: 0.84
- review: The excerpt directly supports that ChEMBL records no approved indication matching atherosclerotic cardiovascular disease, a useful regulatory-status qualification that does not claim clinical failure or a safety problem.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1909490
- quote (verified against tool result): "None is recorded as approved for an indication matching 'atherosclerotic cardiovascular disease'."

## Other review decisions

- **defer** `find-0006` Canakinumab reached phase 3 for atherosclerosis, with no matching approval recorded — The source supports that canakinumab reached phase 3 for atherosclerosis, but this establishes clinical investigation rather than efficacy or disease-specific target validity.
- **defer** `find-0009` Phase 3 canakinumab showed a positive MACE result at 150 mg — The excerpt supports a positive 150 mg MACE result, but does not establish that canakinumab acts through IL1B.
- **defer** `find-0010` A phase 2 peripheral artery disease study was terminated after primary endpoint analysis — The excerpt supports that the study was terminated after primary endpoint analysis, but it does not establish that the endpoint was negative.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
