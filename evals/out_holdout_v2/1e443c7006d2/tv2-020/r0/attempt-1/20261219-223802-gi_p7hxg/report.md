# Mycelia run report

**Goal:** Is there clinical evidence that IL13 is a valid drug target for asthma?

Cycles: 2 · artifacts: 7 · skills induced: 0 · elapsed: 179.2s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 26 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 14 | 332,189 | 4,839 | 10 |
| review | 5 | 54,195 | 918 | 0 |
| followup | 3 | 88,632 | 1,301 | 1 |
| plan | 2 | 22,304 | 853 | 0 |
| conclude | 2 | 26,558 | 1,579 | 0 |
| evidence_check | 0 | 0 | 0 | 14 |
| total | 26 | 523,878 | 9,490 | 25 |

Run time 179s

**Jobs** 4 completed · 0 failed · 0 cancelled · 8 open questions

**Distinct results supporting admitted or deferred claims** 4 · **Repeats skipped** 0 · **Cycles since new data** 1

## Research brief

> Is there clinical evidence that IL13 is a valid drug target for asthma?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is IL13 a valid drug target for asthma: supported, not supported or unclear? | question |
| Target | IL13 | question |
| Disease | asthma | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on IL13, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "IL13" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on IL13 for asthma (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on IL13 in asthma: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Unclear.** One lebrikizumab phase 3 asthma trial reported a primary endpoint p=0.0198, but another showed inconsistent efficacy and asthma development was discontinued [ev-NCT01867125] [find-0016] [find-0007]. Tralokinumab’s two phase 3 trials did not show benefit on their primary endpoints, and the recorded approvals are not for asthma, so the evidence does not establish IL13 as a valid asthma drug target [ev-NCT02161757] [ev-NCT02194699] [find-0015].

- evidence for: `ev-NCT01867125`
- evidence against: `find-0016`, `find-0007`, `ev-NCT02161757`, `ev-NCT02194699`, `find-0015`
- strongest evidence for: `ev-FDA-BLA761180`
- strongest evidence against: none found
- evidence status: There is evidence of benefit, with a blocking problem.
- blocking problem: Lebrikizumab asthma development was discontinued [find-0007].
- Review: no decisive answer claimed Follow-up on "What efficacy and safety results led the sponsor to discontinue lebrikizumab asthma development?" ran (1 admitted); first answer was Unclear.

## Evidence records

- **`ev-NCT01867125`** (cited) [NCT01867125: A Study of Lebrikizumab in Participants With Uncontrolled Asthma Who Are on Inhaled Corticosteroids and a Second Controller Medication](https://clinicaltrials.gov/study/NCT01867125) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2026-07-17
  - primary endpoint: Adjusted Exacerbation Rate of Asthma During the 52-Week PCP (p=0.0198)
  - primary endpoint: "Adjusted Exacerbation Rate of Asthma During the 52-Week PCP"
- **`ev-NCT02161757`** (cited) [NCT02161757: A Phase 3 Study to Evaluate the Efficacy and Safety of Tralokinumab in Adults and Adolescents With Uncontrolled Asthma](https://clinicaltrials.gov/study/NCT02161757) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2018-08-28
  - primary endpoint: Annualised Asthma Exacerbation Rate (AAER) up to Week 52 (p=0.5859)
  - primary endpoint: "Annualised Asthma Exacerbation Rate (AAER) up to Week 52"
- **`ev-NCT02194699`** (cited) [NCT02194699: A Phase 3 Study to Evaluate the Efficacy and Safety of Tralokinumab in Adults and Adolescents With Uncontrolled Asthma](https://clinicaltrials.gov/study/NCT02194699) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2018-05-15
  - primary endpoint: Annualised Asthma Exacerbation Rate (AAER) up to Week 52 (p=0.4656)
  - primary endpoint: "Annualised Asthma Exacerbation Rate (AAER) up to Week 52"
- **`ev-CHEMBL-CHEMBL1742985-CHEMBL3580486`** [ChEMBL mechanism: anrukinzumab (CHEMBL1742985) on Interleukin-13](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1742985) · mechanism · max phase 2 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Interleukin-13 inhibitor"
- **`ev-CHEMBL-CHEMBL1743035-CHEMBL3580486`** [ChEMBL mechanism: lebrikizumab (CHEMBL1743035) on Interleukin-13](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1743035) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Interleukin-13 inhibitor"
- **`ev-CHEMBL-CHEMBL1743081-CHEMBL3580486`** [ChEMBL mechanism: tralokinumab (CHEMBL1743081) on Interleukin-13](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1743081) · mechanism · max phase 4 · stance neutral (mechanism of action, not clinical evidence)
  - licence: CC BY-SA 3.0 · source version ChEMBL_37
  - mechanism_of_action: "Interleukin-13 inhibitor"
- **`ev-FDA-BLA761180`** [FDA application BLA761180: ADBRY (LEO PHARMA AS)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761180) · approval · approved · stance for (FDA approval 2021-12-27)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2021-12-27"
- **`ev-FDA-BLA761306`** [FDA application BLA761306: EBGLYSS (ELI LILLY AND CO)](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=761306) · approval · approved · stance for (FDA approval 2024-09-13)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - submissions: "ORIG submission 1 status AP on 2024-09-13"
- **`ev-LABEL-7a774ea2-acde-4aaa-9a8f-ccba5a5b1d5f`** [FDA label for EBGLYSS (set 7a774ea2-acde-4aaa-9a8f-ccba5a5b1d5f)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=7a774ea2-acde-4aaa-9a8f-ccba5a5b1d5f) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE EBGLYSS is indicated for the treatment of moderate-to-severe atopic dermatitis in adults and pediatric patients 12 years of age and older who weigh at least 40 kg whose disease is not adequately controlled with topical prescription therapies or when those therapies are not ad"
  - scope: label indication does not mention asthma
- **`ev-LABEL-d8020b69-3001-44e2-9b5d-5f93d9aaf6e1`** [FDA label for Adbry (set d8020b69-3001-44e2-9b5d-5f93d9aaf6e1)](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=d8020b69-3001-44e2-9b5d-5f93d9aaf6e1) · label · label found · stance for (indication stated on the FDA label)
  - licence: CC0 / public domain (openFDA) · source version 2026-12-18
  - indications_and_usage: "1 INDICATIONS AND USAGE ADBRY is indicated for the treatment of moderate-to-severe atopic dermatitis in adults and pediatric patients 12 years of age and older whose disease is not adequately controlled with topical prescription therapies or when those therapies are not advisable. ADBRY can be used "
  - scope: label indication does not mention asthma
- **`ev-NCT01868061`** [NCT01868061: A Study of Lebrikizumab in Participants With Uncontrolled Asthma on Inhaled Corticosteroids and a Second Controller Medication](https://clinicaltrials.gov/study/NCT01868061) · COMPLETED · completed yes · results posted yes · stance unknown (results posted; read the endpoints before using it)
  - licence: public domain (NLM) · source version 2026-12-18
  - primary endpoint: Adjusted Exacerbation Rate of Asthma During the 52-Week PCP (p=0.0571)
  - primary endpoint: "Adjusted Exacerbation Rate of Asthma During the 52-Week PCP"
- **`ev-NCT01875003`** [NCT01875003: A Study of Lebrikizumab in Adolescent Participants With Uncontrolled Asthma Who Are on Inhaled Corticosteroids and a Second Controller Medication](https://clinicaltrials.gov/study/NCT01875003) · TERMINATED · completed no · results posted yes · stance neutral (stopped for a reason other than efficacy)
  - licence: public domain (NLM) · source version 2026-06-30
  - primary endpoint: Rate of Asthma Exacerbations During 52-Week Placebo Controlled Period
  - why stopped: "Sponsor decision to discontinue lebrikizumab development for the treatment of asthma."
  - scope: children only
- **`ev-NCT02902809`** [NCT02902809: A Study to Evaluate the Safety of Tralokinumab in Adults and Adolescents With Uncontrolled Asthma](https://clinicaltrials.gov/study/NCT02902809) · TERMINATED · completed no · results posted yes · stance neutral (stopped for a reason other than efficacy)
  - licence: public domain (NLM) · source version 2019-09-06
  - primary endpoint: Number of Participants With Adverse Events (AEs) and Serious Adverse Events (SAEs)
  - primary endpoint: Number of Participants With Clinical Laboratory Abnormalities
  - why stopped: "The study was terminated due to the discontinuation of the tralokinumab asthma program (as per the results of the Phase III study \[D2210C00008\])"

## Admitted findings

### ChEMBL: drugs on IL13 and approval for asthma  `find-0015`

ChEMBL: 7 drugs with a recorded mechanism on Interleukin-13 (CHEMBL3580486). None is recorded as approved for an indication matching 'asthma'.
  LEBRIKIZUMAB (CHEMBL1743035): Interleukin-13 inhibitor; highest phase 4 (approved); for asthma: 3
  TRALOKINUMAB (CHEMBL1743081): Interleukin-13 inhibitor; highest phase 4 (approved); for asthma: 3
  ANRUKINZUMAB (CHEMBL1742985): Interleukin-13 inhibitor; highest phase 2; for asthma: 2
  QAX-576 (CHEMBL2109465): Interleukin-13 inhibitor; highest phase 2; for asthma: 2
  CENDAKIMAB (CHEMBL4297864): Interleukin-13 inhibitor; highest phase 3; for asthma: 1
  ROMILKIMAB (CHEMBL4298097): Interleukin-13 inhibitor; highest phase 2
  CNTO-5825 (CHEMBL2109464): Interleukin-13 inhibitor; highest phase 1

- score: 1.00
- review: direct lookup: the finding is the tool output itself
- tool: `chembl_drug_mechanisms`
- source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL3580486

### Lebrikizumab asthma development was discontinued in a phase 3 trial  `find-0007`

A phase 3 trial in adolescents with uncontrolled asthma was terminated after the sponsor decided to discontinue lebrikizumab development for asthma; results were posted. The listing does not report outcome values or say the termination was due to lack of efficacy, so it is a negative development signal, not proof of an efficacy failure.

- score: 0.98
- review: The excerpt directly reports that the phase 3 adolescent asthma trial was terminated after the sponsor discontinued lebrikizumab development for asthma, a material negative development signal.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=asthma&intr=lebrikizumab
- quote (verified against tool result): "TERMINATED · results posted — STOPPED: Sponsor decision to discontinue lebrikizumab development for the treatment of asthma."

### Lebrikizumab asthma development was discontinued  `find-0013`

The phase 3 adolescent asthma trial NCT01875003 was terminated, with results posted. The record says the sponsor discontinued lebrikizumab development for asthma; the supplied result does not include efficacy outcomes, so this does not establish that the trial failed on efficacy.

- score: 0.98
- review: The cited trial record explicitly says the sponsor discontinued lebrikizumab development for asthma, a material counterpoint to target validity, while the claim correctly avoids inferring efficacy failure.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/study/NCT01875003
- quote (verified against tool result): "TERMINATED · results posted — STOPPED: Sponsor decision to discontinue lebrikizumab development for the treatment of asthma."

### Lebrikizumab asthma development was discontinued in a phase 2 trial  `find-0006`

A phase 2 lebrikizumab trial in severe, oral corticosteroid dependent asthma was terminated after the sponsor decided to discontinue asthma development; results were posted. The listing does not give the trial’s outcome values or establish that lack of efficacy caused the decision, so this is a negative development signal rather than a demonstrated efficacy failure.

- score: 0.96
- review: The trial listing directly confirms termination after the sponsor discontinued lebrikizumab asthma development, a relevant negative development signal, while the claim appropriately avoids inferring an efficacy failure.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=asthma&intr=lebrikizumab
- quote (verified against tool result): "TERMINATED · results posted — STOPPED: Sponsor decision to discontinue lebrikizumab development for the treatment of asthma."

### Inconsistent phase 3 efficacy  `find-0016`

In the replicate LAVOLTA phase 3 trials, lebrikizumab did not consistently reduce asthma exacerbations in biomarker-high patients, despite evidence that it blocked IL-13. This supports an efficacy-based reason to discontinue development; the retrieved excerpt does not report the safety results or state the sponsor’s discontinuation rationale.

- score: 0.96
- review: The LAVOLTA excerpt directly reports that lebrikizumab did not consistently significantly reduce exacerbations in biomarker-high patients despite IL-13 blockade, providing relevant counter-evidence on clinical efficacy while not establishing the sponsor’s discontinuation rationale.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=TITLE_ABS%3Alebrikizumab+AND+TITLE_ABS%3Aasthma
- quote (verified against tool result): "Lebrikizumab did not consistently show significant reduction in asthma exacerbations in biomarker-high patients."

## Other review decisions

- **defer** `find-0009` IL13 has clinical development in asthma, but no recorded asthma approval — The excerpt supports asthma development phases and no recorded asthma approval, but the claim mainly reports development status and does not provide clinical outcomes bearing on IL13 target validity.
- **defer** `find-0011` IL13 has clinical development in asthma, without a recorded asthma approval — The excerpt supports asthma clinical development and no recorded asthma approval, but trial records alone do not establish clinical efficacy or target validity.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
