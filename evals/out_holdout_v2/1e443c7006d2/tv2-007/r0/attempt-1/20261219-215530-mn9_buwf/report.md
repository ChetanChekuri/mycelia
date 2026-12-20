# Mycelia run report

**Goal:** Is there clinical evidence that THRB is a valid drug target for metabolic dysfunction-associated steatohepatitis (MASH/NASH)?

Cycles: 3 · artifacts: 8 · skills induced: 0 · elapsed: 240.9s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 40 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 28 | 843,905 | 8,685 | 19 |
| review | 7 | 76,512 | 1,694 | 0 |
| plan | 3 | 34,610 | 1,546 | 0 |
| conclude | 2 | 23,165 | 653 | 0 |
| evidence_check | 0 | 0 | 0 | 7 |
| total | 40 | 978,192 | 12,578 | 26 |

Run time 241s

**Jobs** 8 completed · 0 failed · 0 cancelled · 8 open questions

**Distinct results supporting admitted or deferred claims** 7 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that THRB is a valid drug target for metabolic dysfunction-associated steatohepatitis (MASH/NASH)?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is THRB a valid drug target for metabolic dysfunction-associated steatohepatitis (MASH/NASH): supported, not supported or unclear? | question |
| Target | THRB | question |
| Disease | metabolic dysfunction-associated steatohepatitis (MASH/NASH) | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on THRB, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "THRB" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on THRB for metabolic dysfunction-associated steatohepatitis (MASH/NASH) (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on THRB in metabolic dysfunction-associated steatohepatitis (MASH/NASH): outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Supported.** Resmetirom is a THRB agonist and has an FDA-approved MASH indication, supporting THRB as a clinical drug target. The approval is accelerated and confirmatory benefit remains pending; the earlier ChEMBL finding that it did not link resmetirom to MASH/NASH does not outweigh the explicit FDA label indication.

- evidence for: `find-0023`, `find-0019`, `find-0015`
- evidence against: `find-0006`
- strongest evidence for: `ev-FDA-NDA217785`
- strongest evidence against: none found
- evidence status: The evidence found supports the claim.
- missing: no FDA approval record found for dextrothyroxine; no label found for dextrothyroxine
- Review: The findings identify resmetirom as a THRB agonist with an FDA-approved MASH indication, while noting that accelerated approval leaves confirmatory benefit pending.

## Evidence records

- **`ev-CHEMBL-CHEMBL2035874-CHEMBL1947`** [ChEMBL mechanism: eprotirome (CHEMBL2035874) on Thyroid hormone receptor beta](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL2035874) · mechanism · max phase 3 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Thyroid hormone receptor beta-1 agonist"
- **`ev-CHEMBL-CHEMBL3261331-CHEMBL1947`** [ChEMBL mechanism: resmetirom (CHEMBL3261331) on Thyroid hormone receptor beta](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL3261331) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Thyroid hormone receptor beta-1 agonist"
- **`ev-FDA-NDA217785`** [FDA application NDA217785: REZDIFFRA (MADRIGAL)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=217785) · approval · approved · stance for (FDA approval 2024-03-14)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2024-03-14"
- **`ev-LABEL-e67ea09f-a840-439c-86c8-f98585f978b2`** [FDA label for REZDIFFRA (set e67ea09f-a840-439c-86c8-f98585f978b2)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=e67ea09f-a840-439c-86c8-f98585f978b2) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE REZDIFFRA ® is indicated in conjunction with diet and exercise for the treatment of adults with noncirrhotic metabolic dysfunction-associated steatohepatitis (MASH), formerly known as nonalcoholic steatohepatitis (NASH), with moderate to advanced liver fibrosis (consistent wi"

## Admitted findings

### ChEMBL: drugs on THRB and approval for metabolic dysfunction-associated steatohepatitis (MASH/NASH)  `find-0023`

ChEMBL: 9 drugs with a recorded mechanism on Thyroid hormone receptor beta (CHEMBL1947) or a complex containing it (Thyroid hormone receptor). Approved for an indication matching 'metabolic dysfunction-associated steatohepatitis (MASH/NASH)': RESMETIROM (metabolic dysfunction-associated steatotic liver disease).
  RESMETIROM (CHEMBL3261331): Thyroid hormone receptor beta-1 agonist; highest phase 4 (approved); for metabolic dysfunction-associated steatotic liver disease: 4 (approved)
  EPROTIROME (CHEMBL2035874): Thyroid hormone receptor beta-1 agonist; highest phase 3; for Disorder of lipid metabolism: 2
  DEXTROTHYROXINE (CHEMBL559): Thyroid hormone receptor agonist (acts on the complex Thyroid hormone receptor); highest phase 4 (approved)
  DEXTROTHYROXINE SODIUM (CHEMBL3545058): Thyroid hormone receptor agonist (acts on the complex Thyroid hormone receptor); highest phase 4 (approved)
  LEVOTHYROXINE SODIUM (CHEMBL2103741): Thyroid hormone receptor agonist (acts on the complex Thyroid hormone receptor); highest phase 4 (approved)
  LIOTHYRONINE (CHEMBL1544): Thyroid hormone receptor agonist (acts on the complex Thyroid hormone receptor); highest phase 4 (approved)
  LIOTHYRONINE SODIUM (CHEMBL1201119): Thyroid hormone receptor agonist (acts on the complex Thyroid hormone receptor); highest phase 4 (approved)
  TIRATRICOL (CHEMBL41632): Thyroid hormone receptor agonist (acts on the complex Thyroid hormone receptor); highest phase 3
  MB07811 (CHEMBL471897): Thyroid hormone receptor beta-1 agonist; highest phase 2

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1947

### Accelerated approval leaves efficacy confirmation pending  `find-0019`

The label says resmetirom is indicated for adults with noncirrhotic MASH with F2–F3 fibrosis under accelerated approval based on improvement of MASH and fibrosis; it also says continued approval may be contingent upon further evidence. This materially qualifies the clinical case for THRB in MASH because the regulatory approval is conditional.

- score: 0.96
- review: The cited label directly confirms resmetirom’s MASH indication is under accelerated approval and continued approval may depend on further evidence, materially qualifying the clinical case.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e67ea09f-a840-439c-86c8-f98585f978b2
- quote (verified against tool result): "This indication is approved under accelerated approval based on improvement of MASH and fibrosis"

### Resmetirom NASH trial showed reduced hepatic fat  `find-0014`

NCT02912260 was a completed Phase 2 trial with posted results. MGL-3196 reduced hepatic fat fraction versus placebo at Week 12: difference −22.5 percentage points (95% CI −32.9 to −12.2; p<0.0001). This supports clinical activity relevant to MASH/NASH, though the reported primary endpoint was hepatic fat fraction rather than a histologic outcome.

- score: 0.95
- review: The excerpt reports a statistically significant reduction in hepatic fat fraction versus placebo in a Phase 2 NASH trial, supporting clinical activity relevant to MASH/NASH.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT02912260
- quote (verified against tool result): "has posted results: YES"

### THRB agonist resmetirom has an approved liver disease indication  `find-0008`

ChEMBL identifies resmetirom as a THRB beta-1 agonist and reports approval for metabolic dysfunction-associated steatotic liver disease. This supports clinical relevance of THRB for the broader liver disease area, but the evidence here does not establish MASH-specific trial outcomes.

- score: 0.88
- review: The excerpt identifies approved THRB beta-1 agonist resmetirom for metabolic dysfunction-associated steatotic liver disease, providing relevant clinical evidence while the claim appropriately limits what it establishes about MASH-specific outcomes.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1947
- quote (verified against tool result): "Thyroid hormone receptor beta-1 agonist; highest phase 4 (approved); for metabolic dysfunction-associated steatotic liver disease: 4 (approved)"

### Resmetirom acts as a thyroid hormone receptor beta-1 agonist  `find-0015`

ChEMBL records resmetirom as a Phase 4 agonist of thyroid hormone receptor beta-1, supporting the link between the clinical trial compound and the THRB target hypothesis.

- score: 0.88
- review: The cited ChEMBL excerpt identifies resmetirom as a phase 4 agonist of thyroid hormone receptor beta-1, directly supporting the claimed target link.
- tool: `chembl_target_mechanisms`
- source: https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL3261331/
- quote (verified against tool result): "phase 4  AGONIST  target CHEMBL1947 — Thyroid hormone receptor beta-1 agonist"

### Approval remains contingent on confirmatory benefit  `find-0021`

Resmetirom’s MASH indication received accelerated approval based on improvement in MASH and fibrosis, and continued approval may depend on verification and description of clinical benefit. This qualifies the inference from reduced hepatic fat as clinical evidence: the approval excerpt does not establish that clinical benefit has been confirmed.

- score: 0.87
- review: The label states that approval is accelerated and continued approval may depend on confirmatory verification of clinical benefit, supporting this qualification of the clinical evidence.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e67ea09f-a840-439c-86c8-f98585f978b2
- quote (verified against tool result): "Continued approval for this indication may be contingent upon verification and description of clinical benefit in confirmatory trials."

### Accelerated approval is contingent  `find-0012`

The FDA label describes resmetirom’s MASH indication as accelerated approval based on improvement of MASH and fibrosis, with continued approval potentially contingent on further evidence. This qualifies the approval claim but does not refute the indication.

- score: 0.85
- review: The label directly states that the indication has accelerated approval and that continued approval may be contingent, qualifying the approval claim.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e67ea09f-a840-439c-86c8-f98585f978b2
- quote (verified against tool result): "This indication is approved under accelerated approval based on improvement of MASH and fibrosis [see Clinical Studies (14) ] . Continued approval for this indication may be contingent upon"

### THRB has an approved agonist, but ChEMBL does not link it to MASH/NASH  `find-0006`

ChEMBL lists resmetirom as a thyroid hormone receptor beta-1 agonist at highest phase 4, but reports no drug with a recorded approved indication matching MASH/NASH. This provides clinical development context for THRB, but does not establish an approved MASH/NASH indication in this result.

- score: 0.84
- review: The excerpt identifies resmetirom as an approved THRB beta-1 agonist and directly states that ChEMBL records no matching MASH/NASH indication, supporting this qualified clinical-context finding.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1947
- quote (verified against tool result): "None is recorded as approved for an indication matching 'MASH/NASH'."

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
