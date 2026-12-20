# Mycelia decision dossier

**Goal:** Is there clinical evidence that ITGA4 is a valid drug target for relapsing multiple sclerosis?

Generated 2026-12-20T03:55:30Z · audit `85da51d4ddc8c61c` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 3 · **admitted claims:** 14 (effective stance — support 8, oppose 0, qualify 6, context 0; raw admitted: support 8, oppose 0, qualify 6)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 7
- **Falsification questions closed:** 4 of 6 · **open questions:** 12
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 6

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| ITGA4 — relapsing multiple sclerosis | Hypothesis | Qualified | 48/100 | 6 / 0 / 6 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |
| natalizumab — relapsing-remitting multiple sclerosis | Hypothesis | Falsification running | 31/100 | 1 / 0 / 0 | Early hypothesis. Gather independent evidence and run a falsification pass. |
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |

## ITGA4 — relapsing multiple sclerosis

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (48/100) · **Posture:** Qualified

Rubric: evidence breadth 18 · triangulation 15 · translational 0 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent source domains

### Supporting case

- `find-0007` **Natalizumab is approved for relapsing-remitting MS** (Other evidence, critic 0.99) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL278
  ChEMBL reports natalizumab as approved for relapsing-remitting multiple sclerosis and acting on the integrin alpha-4/beta-1 complex, which contains ITGA4. This supports ITGA4-containing integrin biology as a drug target in this indication; it does not establish action on ITGA4 alone.
  Verified quote: “Approved for an indication matching 'relapsing multiple sclerosis': NATALIZUMAB (relapsing-remitting multiple sclerosis).”
- `find-0008` **Natalizumab acts on the alpha-4/beta-1 complex** (Mechanism & clinical phase, critic 0.85) — https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL1201607/
  ChEMBL records natalizumab as a phase 4 inhibitor of integrin alpha-4/beta-1. This confirms action on an ITGA4-containing complex, rather than demonstrating selective action on ITGA4 by itself.
  Verified quote: “target CHEMBL1907599 — Integrin alpha-4/beta-1 inhibitor”
- `find-0011` **Natalizumab acts on an ITGA4-containing complex** (Other evidence, critic 0.98) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL278
  ChEMBL records natalizumab as an integrin alpha-4/beta-1 inhibitor and reports phase 4 approval for relapsing-remitting multiple sclerosis. This is direct evidence involving an ITGA4-containing complex; it does not establish that natalizumab acts on ITGA4 alone.
  Verified quote: “Integrin alpha-4/beta-1 inhibitor (acts on the complex Integrin alpha-4/beta-1)”
- `find-0018` **Natalizumab supports ITGA4-containing complex as a target** (Other evidence, critic 0.98) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL278
  ChEMBL records natalizumab as approved for relapsing-remitting multiple sclerosis and acting as an integrin alpha-4/beta-1 inhibitor. This supports clinical validity for an ITGA4-containing complex; the record does not establish that natalizumab acts on ITGA4 alone.
  Verified quote: “NATALIZUMAB (CHEMBL1201607): Integrin alpha-4/beta-1 inhibitor (acts on the complex Integrin alpha-4/beta-1); highest phase 4 (approved); for relapsing-remitting multiple sclerosis: 4 (approved)”
- `find-0026` **ITGA4 pathway has an approved MS precedent** (Other evidence, critic 0.98) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL278
  ChEMBL records natalizumab as an integrin alpha-4/beta-1 inhibitor approved for relapsing-remitting multiple sclerosis, supporting clinical validity of the ITGA4-containing complex.
  Verified quote: “NATALIZUMAB (CHEMBL1201607): Integrin alpha-4/beta-1 inhibitor (acts on the complex Integrin alpha-4/beta-1); highest phase 4 (approved); for relapsing-remitting multiple sclerosis: 4 (approved)”
- `find-0027` **Firategrast showed imaging endpoint efficacy** (Europe PMC abstracts, critic 0.90) — https://europepmc.org/search?query=TITLE_ABS%3Afirategrast+AND+TITLE_ABS%3Amultiple+sclerosis
  The phase 2 abstract reports efficacy on imaging endpoints at the highest tested dose and recommends further investigation. This supports the pathway, but does not establish a clinical relapse benefit or explain any later programme discontinuation.
  Verified quote: “This study showed efficacy on imaging endpoints for firategrast at the highest dose tested”

### Counter-evidence and qualifications

- `find-0009` **QUALIFIES** — **Standalone ITGA4 inhibition lacks approval in the retrieved record**
  The direct Integrin alpha-4 inhibitor record is phase 2, and ChEMBL reports that none of the shown CHEMBL278 mechanism records reached phase 4. This qualifies the evidence: the approved MS example acts on the alpha-4/beta-1 complex, while the retrieved direct ITGA4 record is not approved.
  Source: https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL278/
- `find-0016` **QUALIFIES** — **PML boxed warning limits the safety case** → challenges `find-0007`
  The natalizumab label carries a boxed warning that treatment increases the risk of progressive multifocal leukoencephalopathy, which usually leads to death or severe disability. This materially qualifies the safety margin for targeting α4 integrins in relapsing MS.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c5fdde91-1989-4dd2-9129-4f3323ea2962
- `find-0019` **QUALIFIES** — **Natalizumab switch study stopped for business reasons**
  The phase 4 natalizumab efficacy-switch study NCT02241785 was terminated before completion; the reported reason was a business decision, which does not establish failure of the ITGA4-containing mechanism.
  Source: https://clinicaltrials.gov/study/NCT02241785
- `find-0022` **QUALIFIES** — **Natalizumab carries a boxed PML warning** → challenges `find-0011`
  The FDA label warns that natalizumab increases the risk of progressive multifocal leukoencephalopathy, an opportunistic brain infection that usually leads to death or severe disability. This materially qualifies the safety margin for targeting ITGA4 in relapsing multiple sclerosis; it does not refute the drug’s mechanism.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c5fdde91-1989-4dd2-9129-4f3323ea2962
- `find-0033` **QUALIFIES** — **PML boxed warning limits use** → challenges `find-0018`
  The FDA label warns that natalizumab increases the risk of PML, an opportunistic brain infection that usually leads to death or severe disability. This materially qualifies clinical viability of ITGA4-containing integrin targeting, though it does not negate target validity for relapsing MS.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c5fdde91-1989-4dd2-9129-4f3323ea2962
- `find-0035` **QUALIFIES** — **PML boxed warning limits viable use** → challenges `find-0008`
  The FDA label warns that natalizumab increases the risk of progressive multifocal leukoencephalopathy, which usually leads to death or severe disability. This materially qualifies the safety case for targeting ITGA4 in relapsing multiple sclerosis, though it does not contradict natalizumab binding the α4β1 complex.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c5fdde91-1989-4dd2-9129-4f3323ea2962

### Deferred evidence (excluded from score)

- `find-0012` **Posted natalizumab trial outcomes support efficacy** — The posted outcomes support natalizumab efficacy, but the excerpt does not establish that its effect is mediated by the ITGA4-containing complex.  
  The completed Japanese RRMS study is listed as phase 2 and phase 3, with results posted. In its 24-week double-blind comparison, the primary rate of new active lesions was 0.352 with placebo and 0.058 with natalizumab (p&lt;0.001). This supports clinical activity of the ITGA4-containing alpha-4/beta-1 complex, though the result does not isolate ITGA4 from its partner.  
  Source: https://clinicaltrials.gov/study/NCT01440101

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 1 deferred claim(s) (find-0012) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check RCSB and AlphaFold for usable structural coverage

## natalizumab — relapsing-remitting multiple sclerosis

**Decision:** Early hypothesis. Gather independent evidence and run a falsification pass.

**Readiness:** Hypothesis (31/100) · **Posture:** Falsification running

Rubric: evidence breadth 6 · triangulation 5 · translational 10 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** falsification checks are still open; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0030` **Natalizumab reduced new active lesions in a posted RRMS trial** (Posted trial results, critic 0.95) — https://clinicaltrials.gov/study/NCT01440101
  The completed Japanese RRMS study had posted results. Over 24 weeks, the rate of new active lesions was 0.352 per week with placebo versus 0.058 with natalizumab (p&lt;0.001). This is clinical efficacy evidence for natalizumab in RRMS; these trial results alone do not establish direct ITGA4 action or distinguish which alpha-4-containing integrin complex mediates the effect.
  Verified quote: “Double-Blind Placebo n=47: 0.352 vs Double-Blind Natalizumab n=47: 0.058”

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0039` **ChEMBL: drugs on ITGA4 and approval for relapsing multiple sclerosis** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL278
  ChEMBL: 5 drugs with a recorded mechanism on Integrin alpha-4 (CHEMBL278) or a complex containing it (Integrin alpha-4/beta-1; Integrin alpha-4/beta-7). Approved for an indication matching 'relapsing multiple sclerosis': NATALIZUMAB (relapsing-remitting multiple sclerosis). NATALIZUMAB (CHEMBL1201607): Integrin alpha-4/beta-1 inhibitor (acts on the complex Integrin alpha-4/beta-1); highest phase 4 (approved); for relapsing-remitting multiple sclerosis: 4 (approved) FIRATEGRAST (CHEMBL2104967): …

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Unresolved conflicts

- `find-0007` vs `find-0016` (qualifies): **Natalizumab is approved for relapsing-remitting MS** ↔ **PML boxed warning limits the safety case** — The natalizumab label carries a boxed warning that treatment increases the risk of progressive multifocal leukoencephalopathy, which usually leads to death or severe disability. This materially qualifies the safety margin for targeting α4 integrins in relapsing MS.
- `find-0008` vs `find-0035` (qualifies): **Natalizumab acts on the alpha-4/beta-1 complex** ↔ **PML boxed warning limits viable use** — The FDA label warns that natalizumab increases the risk of progressive multifocal leukoencephalopathy, which usually leads to death or severe disability. This materially qualifies the safety case for targeting ITGA4 in relapsing multiple sclerosis, though it does not contradict natalizumab binding the α4β1 complex.
- `find-0011` vs `find-0022` (qualifies): **Natalizumab acts on an ITGA4-containing complex** ↔ **Natalizumab carries a boxed PML warning** — The FDA label warns that natalizumab increases the risk of progressive multifocal leukoencephalopathy, an opportunistic brain infection that usually leads to death or severe disability. This materially qualifies the safety margin for targeting ITGA4 in relapsing multiple sclerosis; it does not refute the drug’s mechanism.
- `find-0018` vs `find-0033` (qualifies): **Natalizumab supports ITGA4-containing complex as a target** ↔ **PML boxed warning limits use** — The FDA label warns that natalizumab increases the risk of PML, an opportunistic brain infection that usually leads to death or severe disability. This materially qualifies clinical viability of ITGA4-containing integrin targeting, though it does not negate target validity for relapsing MS.

## Open questions

- `q-0004` [seed] What human genetic or biomarker evidence links ITGA4 to relapsing multiple sclerosis?
- `q-0005` [seed] What safety problems have drugs acting on ITGA4 shown?
- `q-0006` [seed] Which clinical results in relapsing multiple sclerosis come from drugs on ITGA4's pathway (integrins alpha-4/beta-1 and alpha-4/beta-7) rather than on ITGA4 itself?
- `q-0010` [chem:job-0001] Does natalizumab’s approved relapsing-remitting MS label explicitly identify integrin alpha-4 as its mechanism?
- `q-0017` [redteam:job-0004] Can PML risk be reduced enough through patient selection and monitoring to preserve a useful therapeutic window for ITGA4-containing integrin inhibition?
- `q-0021` [clinical:job-0003] What published outcomes are available for firategrast in relapsing-remitting multiple sclerosis?
- `q-0023` [redteam:job-0005] How does natalizumab’s PML risk vary with JC virus antibody status, treatment duration, and prior immunosuppressant use?
- `q-0028` [clinical:job-0007] What reason did GlaxoSmithKline give for discontinuing or not advancing firategrast, and was it a business decision or an efficacy or safety stop?
- `q-0029` [clinical:job-0007] Did any ITGA4-directed relapsing MS programme stop explicitly for efficacy or safety reasons?
- `q-0031` [clinical:job-0006] Retrieve pharmacology evidence linking natalizumab and firategrast to specific ITGA4-containing complexes, distinguishing direct ITGA4 action.

## Method and limits

A deterministic, transparent prioritisation aid over critic-admitted, tool-grounded claims. It is not a probability of truth, a clinical judgement, or an investment recommendation.

- Evidence breadth: 6 points per independent evidence channel supporting the claim, max 30.
- Triangulation: 5 per independent source domain (max 15) + 5 if at least two tools produced support.
- Translational data: 10 clinical + 5 human genetics + 5 safety/regulatory support.
- Falsification: 20 if every supporting claim closed an adversarial check without admitted counter-evidence; 5 if qualified; 0 if contested, running or not run.
- Auditability: 10 if every admitted claim is grounded with a source.

**Levels.** Insufficient: no support or score < 25. Hypothesis: early support. Corroborated: score ≥ 50, ≥ 3 channels and ≥ 2 supporting claims. Diligence-ready: score ≥ 75, ≥ 4 channels, ≥ 3 domains, no blockers and falsification passed.

**Limits.** This rubric counts and organises evidence; it does not weigh study quality statistically or prove truth. Splitting one source into several claims can inflate counts. A passed falsification means scheduled adversarial searches closed without an admitted challenge, not that no contradicting evidence exists. Expert adjudications are recorded human rulings, not new evidence: a rejected challenge is excluded from the score and shown above, a narrowed claim is treated as a qualification, and an upheld challenge stays contested or qualified. Database links do not confirm claims. FAERS report counts are not incidence and do not establish causation. Every result is a computational hypothesis for expert review and, eventually, wet-lab validation.

See also: report.md · report.html · evidence.json
