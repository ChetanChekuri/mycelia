# Mycelia run report

**Goal:** Is there clinical evidence that NR1H4 is a valid drug target for non-alcoholic steatohepatitis?

Cycles: 3 · artifacts: 6 · skills induced: 0 · elapsed: 255.6s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 36 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 22 | 627,092 | 7,907 | 16 |
| review | 5 | 56,125 | 1,297 | 0 |
| followup | 4 | 124,214 | 1,074 | 3 |
| plan | 3 | 34,006 | 1,696 | 0 |
| conclude | 2 | 24,986 | 1,534 | 0 |
| evidence_check | 0 | 0 | 0 | 10 |
| total | 36 | 866,423 | 13,508 | 29 |

Run time 256s

**Jobs** 6 completed · 0 failed · 0 cancelled · 11 open questions

**Distinct results supporting admitted or deferred claims** 5 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that NR1H4 is a valid drug target for non-alcoholic steatohepatitis?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is NR1H4 a valid drug target for non-alcoholic steatohepatitis: supported, not supported or unclear? | question |
| Target | NR1H4 | question |
| Disease | non-alcoholic steatohepatitis | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on NR1H4, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "NR1H4" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on NR1H4 for non-alcoholic steatohepatitis (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on NR1H4 in non-alcoholic steatohepatitis: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Unclear.** OCA showed some evidence of benefit in a phase 3 NASH trial, including improved secondary fibrosis outcomes and a borderline primary outcome result at 25 mg, but the trial was terminated after an FDA complete response letter. No finding establishes an approved NASH treatment, and the separate CTEXLI approval is for cerebrotendinous xanthomatosis, so the evidence does not establish NR1H4 as a valid target for NASH.

- evidence for: `find-0009`
- evidence against: `find-0012`, `find-0016`, `find-0019`
- strongest evidence for: `ev-FDA-NDA219488`
- strongest evidence against: none found
- evidence status: There is evidence of benefit, with a blocking problem.
- missing: no FDA approval record found for obeticholic acid; no label found for obeticholic acid
- blocking problem: OCA’s NASH trial was terminated after an FDA complete response letter: find-0012.
- Review: no decisive answer claimed Follow-up on "What reason did the FDA give for the complete response letter on obeticholic acid’s NASH application?" ran (0 admitted); first answer was Unclear.

## Evidence records

- **`ev-CHEMBL-CHEMBL3746388-CHEMBL2047`** [ChEMBL mechanism: tern-101 (CHEMBL3746388) on Bile acid receptor](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL3746388) · mechanism · max phase 2 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Bile acid receptor FXR agonist"
- **`ev-CHEMBL-CHEMBL4297613-CHEMBL2047`** [ChEMBL mechanism: cilofexor (CHEMBL4297613) on Bile acid receptor](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL4297613) · mechanism · max phase 3 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Bile acid receptor FXR agonist"
- **`ev-CHEMBL-CHEMBL566315-CHEMBL2047`** [ChEMBL mechanism: obeticholic acid (CHEMBL566315) on Bile acid receptor](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL566315) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Bile acid receptor FXR agonist"
- **`ev-FDA-NDA219488`** [FDA application NDA219488: CTEXLI (MIRUM)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=219488) · approval · approved · stance for (FDA approval 2025-02-21)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2025-02-21"
- **`ev-LABEL-015384e7-4ac5-4782-a309-e40cd1421c5b`** [FDA label for CTEXLI (set 015384e7-4ac5-4782-a309-e40cd1421c5b)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=015384e7-4ac5-4782-a309-e40cd1421c5b) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE CTEXLI is indicated for the treatment of cerebrotendinous xanthomatosis (CTX) in adults. CTEXLI is a bile acid indicated for treatment of cerebrotendinous xanthomatosis (CTX) in adults. ( 1 )"
  - scope: label indication does not mention non-alcoholic steatohepatitis
- **`ev-NCT02548351`** [NCT02548351: Randomized Global Phase 3 Study to Evaluate the Impact on NASH With Fibrosis of Obeticholic Acid Treatment](https://clinicaltrials.gov/study/NCT02548351) · TERMINATED · completed no · results posted yes · stance neutral (stopped for a reason other than efficacy)
  - licence: public domain (NLM) · source version 2024-10-01
  - primary endpoint: Time to the First Adjudicated Event for Clinical Outcome Composite Endpoint: Percentage of Participants With an Event (p=0.1028)
  - why stopped: "The FDA issued a CRL in response to Intercept's NDA for OCA for the treatment of NASH. Sponsor decided to terminate 747-303 before the planned completion date."
- **`ev-NCT03439254`** [NCT03439254: Study Evaluating the Efficacy and Safety of Obeticholic Acid in Subjects With Compensated Cirrhosis Due to Nonalcoholic Steatohepatitis](https://clinicaltrials.gov/study/NCT03439254) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2023-10-23
  - primary endpoint: DB Phase: Number of Participants Who Were Responders and Showed Improvement in Fibrosis by at Least 1 Stage Without Worsening of Nonalcoholic Steatohepatitis (NASH) (p=0.6172)
  - primary endpoint: OLE Phase: Number of Participants With Non-serious Adverse Events (AEs) and Serious Adverse Events (SAEs)
  - primary endpoint: "DB Phase: Number of Participants Who Were Responders and Showed Improvement in Fibrosis by at Least 1 Stage Without Worsening of Nonalcoholic Steatohepatitis (NASH)"
  - scope: conditions (Compensated Cirrhosis, Nonalcoholic Steatohepatitis) do not match non-alcoholic steatohepatitis

## Admitted findings

### ChEMBL: drugs on NR1H4 and approval for non-alcoholic steatohepatitis  `find-0019`

ChEMBL: 9 drugs with a recorded mechanism on Bile acid receptor (CHEMBL2047). None is recorded as approved for an indication matching 'non-alcoholic steatohepatitis'.
  OBETICHOLIC ACID (CHEMBL566315): Bile acid receptor FXR agonist; highest phase 4 (approved); for non-alcoholic steatohepatitis: 3
  CILOFEXOR (CHEMBL4297613): Bile acid receptor FXR agonist; highest phase 3; for non-alcoholic steatohepatitis: 2
  TERN-101 (CHEMBL3746388): Bile acid receptor FXR agonist; highest phase 2; for non-alcoholic steatohepatitis: 2
  TROPIFEXOR (CHEMBL4298169): Bile acid receptor FXR agonist; highest phase 2; for non-alcoholic steatohepatitis: 2
  CHENODIOL (CHEMBL240597): Bile acid receptor FXR agonist; highest phase 4 (approved)
  URSODIOL (CHEMBL1551): Bile acid receptor FXR agonist; highest phase 4 (approved)
  NIDUFEXOR (CHEMBL4297626): Bile acid receptor FXR agonist; highest phase 2
  PX-102 (CHEMBL3822773): Bile acid receptor FXR agonist; highest phase 2
  TUROFEXORATE ISOPROPYL (CHEMBL454138): Bile acid receptor FXR agonist; highest phase 2

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2047

### Primary clinical outcome was not significant at the lower dose  `find-0016`

In the terminated phase 3 trial, OCA 10 mg did not significantly improve the primary clinical outcome composite versus placebo (difference 0.814, 95% CI 0.635–1.043; p=0.1028). OCA 25 mg had a borderline significant result (difference 0.772, 95% CI 0.600–0.994; p=0.0444), while secondary fibrosis outcomes favored both doses. This qualifies the clinical efficacy claim because the primary outcome was not significant at one dose and the result at the other was modest.

- score: 0.98
- review: The posted phase 3 results directly show the primary outcome was not significant for OCA 10 mg (p=0.1028), while the 25 mg result was modestly significant and secondary fibrosis outcomes favored both doses, providing specific qualifying clinical evidence.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT02548351
- quote (verified against tool result): "OCA 10 Milligrams (mg) vs Placebo: difference 0.814, 95% CI 0.635 to 1.043, p=0.1028"

### Obeticholic acid faced an FDA regulatory setback  `find-0012`

The phase 3 obeticholic acid NASH trial was terminated after the FDA issued a complete response letter to Intercept’s NDA. The result does not give the reason for the CRL, so it is a drug-specific regulatory concern and does not establish a target-related problem.

- score: 0.96
- review: The cited trial record directly states that the phase 3 NASH trial was terminated after FDA issued a CRL for obeticholic acid, a material drug-specific regulatory concern that does not by itself establish a target-related problem.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=non-alcoholic+steatohepatitis&intr=obeticholic+acid
- quote (verified against tool result): "The FDA issued a CRL in response to Intercept's NDA for OCA for the treatment of NASH."

### NCT02548351 phase 3 posted outcomes  `find-0009`

The terminated phase 3 trial posted results. On the primary clinical outcome composite, OCA 10 mg versus placebo had a difference of 0.814 (95% CI 0.635–1.043; p=0.1028), while OCA 25 mg had a difference of 0.772 (95% CI 0.600–0.994; p=0.0444). Secondary fibrosis improvement was 17.1% and 19.5% for OCA 10 mg and 25 mg versus 10.0% for placebo (both p<0.0001). These results support NR1H4 as a target, with the primary endpoint signal limited to the 25 mg comparison and the trial record reporting termination after an FDA CRL.

- score: 0.84
- review: The excerpt supports the reported primary and fibrosis outcome results, which provide clinical evidence relevant to target validity, though it does not establish the stated FDA CRL reason for termination.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT02548351
- quote (verified against tool result): "OCA 25 mg vs Placebo: difference 0.772, 95% CI 0.600 to 0.994, p=0.0444"

## Other review decisions

- **defer** `find-0007` NR1H4 has clinical development evidence in NASH — The excerpt supports FXR agonists entering clinical development for NASH, but this is development-status evidence and does not establish efficacy or otherwise materially validate the target.
- **defer** `find-0013` Posted trial data do not establish a safety signal — The excerpt supports that the event-term counts do not establish a safety conclusion, but this absence of a conclusion does not materially bear on target validity.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
