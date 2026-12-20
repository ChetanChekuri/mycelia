# Mycelia run report

**Goal:** Is there clinical evidence that PLA2G2A is a valid drug target for acute coronary syndrome?

Cycles: 2 · artifacts: 6 · skills induced: 0 · elapsed: 160.3s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 25 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 16 | 470,203 | 5,877 | 12 |
| review | 5 | 53,723 | 1,322 | 0 |
| plan | 2 | 22,368 | 1,096 | 0 |
| conclude | 2 | 21,947 | 739 | 0 |
| evidence_check | 0 | 0 | 0 | 3 |
| total | 25 | 568,241 | 9,034 | 15 |

Run time 160s

**Jobs** 4 completed · 0 failed · 0 cancelled · 8 open questions

**Distinct results supporting admitted or deferred claims** 4 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that PLA2G2A is a valid drug target for acute coronary syndrome?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is PLA2G2A a valid drug target for acute coronary syndrome: supported, not supported or unclear? | question |
| Target | PLA2G2A | question |
| Disease | acute coronary syndrome | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on PLA2G2A, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "PLA2G2A" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on PLA2G2A for acute coronary syndrome (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on PLA2G2A in acute coronary syndrome: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Not supported.** The phase 3 VISTA-16 trial in acute coronary syndrome was terminated for lack of efficacy [ev-NCT01130246]. ChEMBL records no approval for this indication [find-0015], and varespladib methyl also inhibits other PLA2 targets, so its development cannot be attributed to PLA2G2A alone [find-0009].

- evidence against: `ev-NCT01130246`, `find-0015`, `find-0009`
- strongest evidence for: none found
- strongest evidence against: `ev-NCT01130246`
- evidence status: The evidence found points against.
- missing: no posted results for NCT01130246
- Review: The cited phase 3 trial was terminated for lack of efficacy, and the findings report no approval for acute coronary syndrome or outcome evidence attributable specifically to PLA2G2A.

## Evidence records

- **`ev-NCT01130246`** (cited) [NCT01130246: VISTA-16 Trial: Evaluation of Safety and Efficacy of Short-term A-002 Treatment in Subjects With Acute Coronary Syndrome](https://clinicaltrials.gov/study/NCT01130246) · TERMINATED · completed no · results posted no · stance against (stopped for lack of efficacy)
  - licence: public domain (NLM) · source version 2012-10-31
  - primary endpoint: Primary Objective of the Study
  - why stopped: "Lack of efficacy"
- **`ev-CHEMBL-CHEMBL2105659-CHEMBL3474`** [ChEMBL mechanism: varespladib methyl (CHEMBL2105659) on Phospholipase A2, membrane associated](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL2105659) · mechanism · max phase 3 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Phospholipase A2 group IIA inhibitor"

## Admitted findings

### ChEMBL: drugs on PLA2G2A and approval for acute coronary syndrome  `find-0015`

ChEMBL: 2 drugs with a recorded mechanism on Phospholipase A2, membrane associated (CHEMBL3474). None is recorded as approved for an indication matching 'acute coronary syndrome'.
  VARESPLADIB METHYL (CHEMBL2105659): Phospholipase A2 group IIA inhibitor; highest phase 3; for acute coronary syndrome: 3
  VARESPLADIB (CHEMBL148674): Phospholipase A2 group IIA inhibitor; highest phase 2

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL3474

### Varespladib methyl also inhibits other PLA2 targets  `find-0009`

ChEMBL lists varespladib methyl as an inhibitor of PLA2 group IIA, group X, and group V, so its phase 3 development cannot be attributed to PLA2G2A alone. No clinical outcome evidence is provided here.

- score: 0.90
- review: The cited ChEMBL excerpt lists varespladib methyl as inhibiting PLA2 group IIA, group X, and group V, supporting the qualification that its phase 3 development cannot be attributed to PLA2G2A alone.
- tool: `chembl_target_mechanisms`
- source: https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL2105659/
- quote (verified against tool result): "target CHEMBL4342 — Group X secretory phospholipase A2 inhibitor"

## Other review decisions

- **defer** `find-0006` Clinical precedent without outcome evidence — The excerpt supports clinical development phases, but provides no outcome evidence and does not support the FRANCIS-ACS details.
- **defer** `find-0008` Varespladib methyl reached phase 3 for acute coronary syndrome — The source supports phase 3 development, but that alone does not provide clinical efficacy evidence or establish PLA2G2A target validity.
- **defer** `find-0011` VISTA-16 stopped for lack of efficacy — The excerpt supports that VISTA-16 was terminated for lack of efficacy, but it does not establish that A-002 targeted PLA2G2A.
- **defer** `find-0013` Varespladib phase 3 stopped for lack of efficacy — The excerpt supports the phase 3 trial’s termination for lack of efficacy, but does not support the claim that varespladib also inhibits PLA2 group X and group V.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
