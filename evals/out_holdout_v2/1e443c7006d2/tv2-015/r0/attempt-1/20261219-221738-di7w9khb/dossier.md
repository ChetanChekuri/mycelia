# Mycelia decision dossier

**Goal:** Is there clinical evidence that IL1B is a valid drug target for atherosclerotic cardiovascular disease?

Generated 2026-12-20T04:21:18Z · audit `39d35e9a0c6769c8` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 5 (effective stance — support 3, oppose 0, qualify 1, context 1; raw admitted: support 3, oppose 0, qualify 1)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 3
- **Falsification questions closed:** 1 of 2 · **open questions:** 7
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| IL1B — atherosclerotic cardiovascular disease | Hypothesis | Qualified | 36/100 | 2 / 0 / 1 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |

## IL1B — atherosclerotic cardiovascular disease

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (36/100) · **Posture:** Qualified

Rubric: evidence breadth 6 · triangulation 5 · translational 10 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0014` **Canakinumab showed a positive MACE result in one dose group** (Posted trial results, critic 0.95) — https://clinicaltrials.gov/study/NCT01327846
  In the completed phase 3 trial, Group II versus placebo had a reported difference of 0.85 (95% CI 0.74 to 0.98; p=0.0241) on the primary MACE outcome, supporting clinical activity of IL1B inhibition in atherosclerotic cardiovascular disease. The other reported dose comparisons were not statistically significant (p=0.0648 and p=0.1895). These results do not identify a failed or stopped programme or give a reason for stopping.
  Verified quote: “Group II vs Group IV: difference 0.85, 95% CI 0.74 to 0.98, p=0.0241”
- `find-0017` **Canakinumab reduced MACE at the 150 mg dose** (Posted trial results, critic 0.98) — https://clinicaltrials.gov/study/NCT01327846
  Results were posted. In completed phase 3 trial NCT01327846, the 150 mg canakinumab group had a reported hazard-rate difference of 0.85 versus placebo (95% CI 0.74–0.98; p=0.0241), supporting clinical activity of IL-1β blockade in atherosclerosis. The 300 mg comparison was not statistically significant (p=0.0648). The returned results summary lists adverse-event terms but does not provide enough safety detail to assess a safety finding.
  Verified quote: “Group II vs Group IV: difference 0.85, 95% CI 0.74 to 0.98, p=0.0241”

### Counter-evidence and qualifications

- `find-0012` **QUALIFIES** — **No matching approved indication recorded**
  ChEMBL records canakinumab as an IL1B inhibitor that reached phase 4 and has an atherosclerosis association, but records no approved indication matching atherosclerotic cardiovascular disease. This is a regulatory limitation; it does not establish a safety problem or clinical failure.
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1909490
- `find-0007` **CONTEXT** — **Canakinumab acts directly on IL1B**
  ChEMBL identifies canakinumab as an IL1B inhibitor at phase 4 overall. This confirms direct target action, but the record alone does not establish approval for atherosclerotic cardiovascular disease.
  Source: https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL1201834/

### Deferred evidence (excluded from score)

- `find-0006` **Canakinumab reached phase 3 for atherosclerosis, with no matching approval recorded** — The source supports that canakinumab reached phase 3 for atherosclerosis, but this establishes clinical investigation rather than efficacy or disease-specific target validity.  
  ChEMBL records canakinumab as an IL1B inhibitor and lists atherosclerosis at phase 3, but says no drug is recorded as approved for an indication matching atherosclerotic cardiovascular disease. This supports clinical investigation of IL1B in the disease area, but does not establish efficacy or an approved indication.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1909490
- `find-0009` **Phase 3 canakinumab showed a positive MACE result at 150 mg** — The excerpt supports a positive 150 mg MACE result, but does not establish that canakinumab acts through IL1B.  
  The completed phase 3 trial NCT01327846 had results posted. For the 150 mg group, the reported comparison was 0.85 (95% CI 0.74 to 0.98; p=0.0241), supporting a clinical efficacy signal for IL1B-directed treatment. The supplied excerpt does not describe multiplicity handling.  
  Source: https://clinicaltrials.gov/study/NCT01327846
- `find-0010` **A phase 2 peripheral artery disease study was terminated after primary endpoint analysis** — The excerpt supports that the study was terminated after primary endpoint analysis, but it does not establish that the endpoint was negative.  
  The phase 2 canakinumab study NCT01731990 was terminated, and results were posted. The search record says it was stopped based on the primary endpoint analysis, which is negative trial precedent; the supplied results do not include the endpoint values or effect estimate.  
  Source: https://clinicaltrials.gov/study/NCT01731990

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 3 deferred claim(s) (find-0006, find-0009, find-0010) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check RCSB and AlphaFold for usable structural coverage

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0020` **ChEMBL: drugs on IL1B and approval for atherosclerotic cardiovascular disease** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1909490
  ChEMBL: 5 drugs with a recorded mechanism on Interleukin-1 beta (CHEMBL1909490). None is recorded as approved for an indication matching 'atherosclerotic cardiovascular disease'. CANAKINUMAB (CHEMBL1201834): Interleukin-1 beta inhibitor; highest phase 4 (approved); for atherosclerosis: 3 RILONACEPT (CHEMBL1201830): Interleukin-1 beta inhibitor; highest phase 4 (approved) GEVOKIZUMAB (CHEMBL1743026): Interleukin-1 beta negative allosteric modulator; highest phase 3 LUTIKIZUMAB (CHEMBL4594518): I…

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Unresolved conflicts

- `find-0014` vs `find-0012` (qualifies): **Canakinumab showed a positive MACE result in one dose group** ↔ **No matching approved indication recorded** — ChEMBL records canakinumab as an IL1B inhibitor that reached phase 4 and has an atherosclerosis association, but records no approved indication matching atherosclerotic cardiovascular disease. This is a regulatory limitation; it does not establish a safety problem or clinical failure.
- `find-0017` vs `find-0012` (qualifies): **Canakinumab reduced MACE at the 150 mg dose** ↔ **No matching approved indication recorded** — ChEMBL records canakinumab as an IL1B inhibitor that reached phase 4 and has an atherosclerosis association, but records no approved indication matching atherosclerotic cardiovascular disease. This is a regulatory limitation; it does not establish a safety problem or clinical failure.

## Open questions

- `q-0002` [seed] What phase 2 and phase 3 trials have tested drugs acting on IL1B in atherosclerotic cardiovascular disease, and what were the results?
- `q-0004` [seed] What human genetic or biomarker evidence links IL1B to atherosclerotic cardiovascular disease?
- `q-0008` [chem:job-0001] What published clinical outcomes were reported for canakinumab in atherosclerosis?
- `q-0011` [clinical:job-0002] What were the posted primary endpoint results for phase 2 studies NCT01731990 and NCT00995930?
- `q-0015` [clinical:job-0003] Which IL1B-directed cardiovascular programmes were stopped or failed, and what reasons did sponsors report?
- `q-0018` [clinical:job-0005] What safety outcomes and longer-term follow-up were reported for canakinumab in NCT01327846?
- `q-0019` [falsification] Try to refute admitted claim find-0017: "Canakinumab reduced MACE at the 150 mg dose". Claim: Results were posted. In completed phase 3 trial NCT01327846, the 150 mg canakinumab group had a reported hazard-rate differen…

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
