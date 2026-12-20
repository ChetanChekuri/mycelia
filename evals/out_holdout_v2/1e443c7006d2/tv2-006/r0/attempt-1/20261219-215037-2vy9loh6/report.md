# Mycelia run report

**Goal:** Is there clinical evidence that ITGA4 is a valid drug target for relapsing multiple sclerosis?

Cycles: 3 · artifacts: 15 · skills induced: 0 · elapsed: 292.8s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 51 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 32 | 927,859 | 12,604 | 23 |
| review | 14 | 152,964 | 2,412 | 0 |
| plan | 3 | 35,346 | 1,605 | 0 |
| conclude | 2 | 24,698 | 595 | 0 |
| evidence_check | 0 | 0 | 0 | 9 |
| total | 51 | 1,140,867 | 17,216 | 32 |

Run time 293s

**Jobs** 9 completed · 0 failed · 0 cancelled · 15 open questions

**Distinct results supporting admitted or deferred claims** 8 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that ITGA4 is a valid drug target for relapsing multiple sclerosis?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is ITGA4 a valid drug target for relapsing multiple sclerosis: supported, not supported or unclear? | question |
| Target | ITGA4 | question |
| Disease | relapsing multiple sclerosis | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on ITGA4, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "ITGA4" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on ITGA4 for relapsing multiple sclerosis (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on ITGA4 in relapsing multiple sclerosis: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug
- Keep direct evidence on ITGA4 apart from evidence on its pathway (integrins alpha-4/beta-1 and alpha-4/beta-7): a drug on a pathway partner does not by itself validate ITGA4

## Conclusion

**Supported.** Natalizumab is approved for relapsing-remitting multiple sclerosis and acts on the ITGA4-containing α4β1 complex, supporting clinical validity for ITGA4-containing integrin biology. The evidence does not establish selective action on ITGA4 alone; natalizumab’s PML boxed warning qualifies its safety margin but is not reported as a blocking problem.

- evidence for: `find-0039`, `find-0007`
- evidence against: `find-0009`, `find-0022`
- strongest evidence for: `ev-FDA-BLA125104`
- strongest evidence against: none found
- evidence status: The evidence found supports the claim.
- Review: Natalizumab is reported as approved for relapsing-remitting MS and acts on an ITGA4-containing complex; the cited PML warning qualifies safety but reports no blocking development or regulatory action.

## Evidence records

- **`ev-CHEMBL-CHEMBL1201607-CHEMBL1907599`** [ChEMBL mechanism: natalizumab (CHEMBL1201607) on Integrin alpha-4/beta-1](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1201607) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Integrin alpha-4/beta-1 inhibitor"
- **`ev-FDA-BLA125104`** [FDA application BLA125104: TYSABRI (BIOGEN IDEC)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=125104) · approval · approved · stance for (FDA approval 2004-11-23)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2004-11-23"
- **`ev-FDA-BLA125476`** [FDA application BLA125476: ENTYVIO (TAKEDA PHARMS USA)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=125476) · approval · approved · stance for (FDA approval 2014-05-20)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2014-05-20"
- **`ev-FDA-BLA761133`** [FDA application BLA761133: ENTYVIO, ENTYVIO PEN (TAKEDA PHARMS USA)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761133) · approval · approved · stance for (FDA approval 2023-09-27)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2023-09-27"
- **`ev-LABEL-6e94621c-1a95-4af9-98d1-52b9e6f1949c`** [FDA label for ENTYVIO, ENTYVIO Pen (set 6e94621c-1a95-4af9-98d1-52b9e6f1949c)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=6e94621c-1a95-4af9-98d1-52b9e6f1949c) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE ENTYVIO is indicated in adults for the treatment of: moderately to severely active ulcerative colitis (UC). moderately to severely active Crohn's disease (CD). ENTYVIO is an integrin receptor antagonist indicated in adults for the treatment of: moderately to severely active u"
  - scope: label indication does not mention relapsing multiple sclerosis
- **`ev-LABEL-c5fdde91-1989-4dd2-9129-4f3323ea2962`** [FDA label for TYSABRI (set c5fdde91-1989-4dd2-9129-4f3323ea2962)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=c5fdde91-1989-4dd2-9129-4f3323ea2962) · label · label found · stance for (indication stated on the FDA label)
  - boxed warning: "WARNING: PROGRESSIVE MULTIFOCAL LEUKOENCEPHALOPATHY TYSABRI increases the risk of progressive multifocal leukoencephalopathy (PML), an opportunistic viral infection of the brain that usually leads to "
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE TYSABRI is an integrin receptor antagonist indicated for treatment of: Multiple Sclerosis (MS) TYSABRI is indicated as monotherapy for the treatment of relapsing forms of multiple sclerosis, to include clinically isolated syndrome, relapsing-remitting disease, and active seco"
- **`ev-NCT00306592`** [NCT00306592: Natalizumab Re-Initiation of Dosing](https://clinicaltrials.gov/study/NCT00306592) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2017-03-21
  - primary endpoint: Number of Participants With Treatment-Emergent Adverse Events (AEs) and Serious AEs (SAEs)
  - primary endpoint: Number of Participants With Hypersensitivity-related Adverse Events
  - primary endpoint: "Number of Participants With Treatment-Emergent Adverse Events (AEs) and Serious AEs (SAEs)"
- **`ev-NCT01440101`** [NCT01440101: Natalizumab (BG00002, Tysabri) Study in Japanese Participants With Relapsing-Remitting Multiple Sclerosis (RRMS)](https://clinicaltrials.gov/study/NCT01440101) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2014-10-21
  - primary endpoint: Part A: Number of Participants With Adverse Events (AEs)
  - primary endpoint: Part B: Rate of Development of New Active Lesions Over 24 Weeks (p=<0.001)
  - primary endpoint: "Part A: Number of Participants With Adverse Events (AEs)"
  - scope: conditions (Multiple Sclerosis) do not match relapsing multiple sclerosis
- **`ev-NCT05265728`** [NCT05265728: A Study to Evaluate Efficacy, Safety, Pharmacokinetics, and Pharmacodynamics of Multiple Doses of Natalizumab (BG00002) Administered Subcutaneously to Japanese Participants With Relapsing-Remitting Multiple Sclerosis](https://clinicaltrials.gov/study/NCT05265728) · TERMINATED · completed no · results posted yes · stance neutral (stopped for a reason other than efficacy)
  - licence: public domain (NLM) · source version 2025-11-25
  - primary endpoint: Part 1: Cumulative Number of New Active Lesions up to Week 24 Identified Using Brain Magnetic Resonance Imaging (MRI) Scans
  - why stopped: "Due to sponsor decision, not for efficacy or safety reasons."

## Admitted findings

### ChEMBL: drugs on ITGA4 and approval for relapsing multiple sclerosis  `find-0039`

ChEMBL: 5 drugs with a recorded mechanism on Integrin alpha-4 (CHEMBL278) or a complex containing it (Integrin alpha-4/beta-1; Integrin alpha-4/beta-7). Approved for an indication matching 'relapsing multiple sclerosis': NATALIZUMAB (relapsing-remitting multiple sclerosis).
  NATALIZUMAB (CHEMBL1201607): Integrin alpha-4/beta-1 inhibitor (acts on the complex Integrin alpha-4/beta-1); highest phase 4 (approved); for relapsing-remitting multiple sclerosis: 4 (approved)
  FIRATEGRAST (CHEMBL2104967): Integrin alpha-4/beta-1 antagonist (acts on the complex Integrin alpha-4/beta-1); highest phase 2; for relapsing-remitting multiple sclerosis: 1
  VEDOLIZUMAB (CHEMBL1743087): Integrin alpha-4/beta-7 inhibitor (acts on the complex Integrin alpha-4/beta-7); highest phase 4 (approved)
  ABRILUMAB (CHEMBL3137351): Integrin alpha-4/beta-7 inhibitor (acts on the complex Integrin alpha-4/beta-7); highest phase 2
  UCB-1184197 (CHEMBL4297363): Integrin alpha-4 inhibitor; highest phase 2

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL278

### Natalizumab is approved for relapsing-remitting MS  `find-0007`

ChEMBL reports natalizumab as approved for relapsing-remitting multiple sclerosis and acting on the integrin alpha-4/beta-1 complex, which contains ITGA4. This supports ITGA4-containing integrin biology as a drug target in this indication; it does not establish action on ITGA4 alone.

- score: 0.99
- review: ChEMBL identifies natalizumab as approved for relapsing-remitting multiple sclerosis and as inhibiting the ITGA4-containing alpha-4/beta-1 complex, supporting clinical validity of the complex without claiming ITGA4-alone action.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL278
- quote (verified against tool result): "Approved for an indication matching 'relapsing multiple sclerosis': NATALIZUMAB (relapsing-remitting multiple sclerosis)."

### Natalizumab carries a boxed PML warning  `find-0022`

The FDA label warns that natalizumab increases the risk of progressive multifocal leukoencephalopathy, an opportunistic brain infection that usually leads to death or severe disability. This materially qualifies the safety margin for targeting ITGA4 in relapsing multiple sclerosis; it does not refute the drug’s mechanism.

- score: 0.99
- review: The cited label directly states that natalizumab carries a boxed warning for PML, a serious safety liability that materially qualifies ITGA4 targeting in relapsing multiple sclerosis.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c5fdde91-1989-4dd2-9129-4f3323ea2962
- quote (verified against tool result): "increases the risk of progressive multifocal leukoencephalopathy (PML), an opportunistic viral infection of the brain that usually leads to death or severe disability."

### PML boxed warning limits viable use  `find-0035`

The FDA label warns that natalizumab increases the risk of progressive multifocal leukoencephalopathy, which usually leads to death or severe disability. This materially qualifies the safety case for targeting ITGA4 in relapsing multiple sclerosis, though it does not contradict natalizumab binding the α4β1 complex.

- score: 0.99
- review: The cited FDA label directly states that natalizumab increases the risk of PML, which usually causes death or severe disability, establishing a material safety liability for ITGA4-targeting treatment.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c5fdde91-1989-4dd2-9129-4f3323ea2962
- quote (verified against tool result): "increases the risk of progressive multifocal leukoencephalopathy (PML), an opportunistic viral infection of the brain that usually leads to death or severe disability"

### Natalizumab acts on an ITGA4-containing complex  `find-0011`

ChEMBL records natalizumab as an integrin alpha-4/beta-1 inhibitor and reports phase 4 approval for relapsing-remitting multiple sclerosis. This is direct evidence involving an ITGA4-containing complex; it does not establish that natalizumab acts on ITGA4 alone.

- score: 0.98
- review: The excerpt identifies natalizumab as an inhibitor of the ITGA4-containing alpha-4/beta-1 complex and records its approval for relapsing-remitting multiple sclerosis, while the claim appropriately avoids asserting action on ITGA4 alone.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL278
- quote (verified against tool result): "Integrin alpha-4/beta-1 inhibitor (acts on the complex Integrin alpha-4/beta-1)"

### PML boxed warning limits the safety case  `find-0016`

The natalizumab label carries a boxed warning that treatment increases the risk of progressive multifocal leukoencephalopathy, which usually leads to death or severe disability. This materially qualifies the safety margin for targeting α4 integrins in relapsing MS.

- score: 0.98
- review: The cited label directly reports a boxed warning that natalizumab increases PML risk, usually causing death or severe disability, and identifies natalizumab as an α4-integrin binder used for relapsing MS, making this a material safety qualification.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c5fdde91-1989-4dd2-9129-4f3323ea2962
- quote (verified against tool result): "TYSABRI increases the risk of progressive multifocal leukoencephalopathy (PML), an opportunistic viral infection of the brain that usually leads to death or severe disability."

### Natalizumab supports ITGA4-containing complex as a target  `find-0018`

ChEMBL records natalizumab as approved for relapsing-remitting multiple sclerosis and acting as an integrin alpha-4/beta-1 inhibitor. This supports clinical validity for an ITGA4-containing complex; the record does not establish that natalizumab acts on ITGA4 alone.

- score: 0.98
- review: ChEMBL records natalizumab as approved for relapsing-remitting multiple sclerosis and as an inhibitor of the ITGA4-containing alpha-4/beta-1 complex, supporting clinical validity for that complex without establishing ITGA4 alone as the target.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL278
- quote (verified against tool result): "NATALIZUMAB (CHEMBL1201607): Integrin alpha-4/beta-1 inhibitor (acts on the complex Integrin alpha-4/beta-1); highest phase 4 (approved); for relapsing-remitting multiple sclerosis: 4 (approved)"

### ITGA4 pathway has an approved MS precedent  `find-0026`

ChEMBL records natalizumab as an integrin alpha-4/beta-1 inhibitor approved for relapsing-remitting multiple sclerosis, supporting clinical validity of the ITGA4-containing complex.

- score: 0.98
- review: The cited ChEMBL excerpt identifies natalizumab as an approved integrin alpha-4/beta-1 inhibitor for relapsing-remitting multiple sclerosis, supporting clinical validity of the ITGA4-containing complex.
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL278
- quote (verified against tool result): "NATALIZUMAB (CHEMBL1201607): Integrin alpha-4/beta-1 inhibitor (acts on the complex Integrin alpha-4/beta-1); highest phase 4 (approved); for relapsing-remitting multiple sclerosis: 4 (approved)"

### PML boxed warning limits use  `find-0033`

The FDA label warns that natalizumab increases the risk of PML, an opportunistic brain infection that usually leads to death or severe disability. This materially qualifies clinical viability of ITGA4-containing integrin targeting, though it does not negate target validity for relapsing MS.

- score: 0.98
- review: The cited FDA label directly identifies a boxed PML warning, describes potentially severe outcomes, and links natalizumab to the α4 integrin subunit, supporting this material safety qualification.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c5fdde91-1989-4dd2-9129-4f3323ea2962
- quote (verified against tool result): "TYSABRI increases the risk of progressive multifocal leukoencephalopathy (PML), an opportunistic viral infection of the brain that usually leads to death or severe disability."

### Natalizumab reduced new active lesions in a posted RRMS trial  `find-0030`

The completed Japanese RRMS study had posted results. Over 24 weeks, the rate of new active lesions was 0.352 per week with placebo versus 0.058 with natalizumab (p<0.001). This is clinical efficacy evidence for natalizumab in RRMS; these trial results alone do not establish direct ITGA4 action or distinguish which alpha-4-containing integrin complex mediates the effect.

- score: 0.95
- review: The posted trial reports a significantly lower rate of new active lesions with natalizumab than placebo in RRMS, providing specific clinical efficacy evidence while appropriately leaving the integrin mechanism unresolved.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT01440101
- quote (verified against tool result): "Double-Blind Placebo n=47: 0.352 vs Double-Blind Natalizumab n=47: 0.058"

### Natalizumab switch study stopped for business reasons  `find-0019`

The phase 4 natalizumab efficacy-switch study NCT02241785 was terminated before completion; the reported reason was a business decision, which does not establish failure of the ITGA4-containing mechanism.

- score: 0.90
- review: The cited trial record confirms termination for a business decision, so this study does not establish failure of the mechanism.
- tool: `clinicaltrials_study`
- source: https://clinicaltrials.gov/study/NCT02241785
- quote (verified against tool result): "why stopped: "Business Decision""

### Firategrast showed imaging endpoint efficacy  `find-0027`

The phase 2 abstract reports efficacy on imaging endpoints at the highest tested dose and recommends further investigation. This supports the pathway, but does not establish a clinical relapse benefit or explain any later programme discontinuation.

- score: 0.90
- review: The cited phase 2 abstract reports efficacy on imaging endpoints at the highest tested dose, providing specific clinical evidence relevant to α4-integrin blockade in relapsing MS.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3Afirategrast+AND+TITLE_ABS%3Amultiple+sclerosis
- quote (verified against tool result): "This study showed efficacy on imaging endpoints for firategrast at the highest dose tested"

### Standalone ITGA4 inhibition lacks approval in the retrieved record  `find-0009`

The direct Integrin alpha-4 inhibitor record is phase 2, and ChEMBL reports that none of the shown CHEMBL278 mechanism records reached phase 4. This qualifies the evidence: the approved MS example acts on the alpha-4/beta-1 complex, while the retrieved direct ITGA4 record is not approved.

- score: 0.87
- review: The excerpt supports that the shown direct ITGA4 inhibitor record is phase 2 with no phase 4 record, qualifying the evidence for standalone ITGA4 inhibition while appropriately limiting the claim to the retrieved record.
- tool: `chembl_target_mechanisms`
- source: https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL278/
- quote (verified against tool result): "0 of the 1 shown reached phase 4 (approved)."

### Natalizumab acts on the alpha-4/beta-1 complex  `find-0008`

ChEMBL records natalizumab as a phase 4 inhibitor of integrin alpha-4/beta-1. This confirms action on an ITGA4-containing complex, rather than demonstrating selective action on ITGA4 by itself.

- score: 0.85
- review: The excerpt directly records natalizumab as a phase 4 inhibitor of the alpha-4/beta-1 complex, supporting the qualified claim that it acts on an ITGA4-containing complex.
- tool: `chembl_target_mechanisms`
- source: https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL1201607/
- quote (verified against tool result): "target CHEMBL1907599 — Integrin alpha-4/beta-1 inhibitor"

## Other review decisions

- **defer** `find-0012` Posted natalizumab trial outcomes support efficacy — The posted outcomes support natalizumab efficacy, but the excerpt does not establish that its effect is mediated by the ITGA4-containing complex.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
