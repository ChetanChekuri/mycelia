# Mycelia decision dossier

**Goal:** Is there clinical evidence that TNF is a valid drug target for chronic heart failure?

Generated 2026-12-20T04:02:29Z · audit `cd5c52ebd5918016` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 3 (effective stance — support 1, oppose 0, qualify 2, context 0; raw admitted: support 1, oppose 0, qualify 2)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 0 of 0 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |
| TNF — chronic heart failure | Insufficient | Qualified | 5/100 | 0 / 0 / 2 | Insufficient admitted evidence to form a view. |

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0014` **ChEMBL: drugs on TNF and approval for chronic heart failure** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1825
  ChEMBL: 15 drugs with a recorded mechanism on Tumor necrosis factor (CHEMBL1825). None is recorded as approved for an indication matching 'chronic heart failure'. ADALIMUMAB (CHEMBL1201580): TNF-alpha inhibitor; highest phase 4 (approved) CERTOLIZUMAB PEGOL (CHEMBL1201831): TNF-alpha inhibitor; highest phase 4 (approved) ETANERCEPT (CHEMBL1201572): TNF-alpha inhibitor; highest phase 4 (approved) GOLIMUMAB (CHEMBL1201833): TNF-alpha inhibitor; highest phase 4 (approved) INFLIXIMAB (CHEMBL1201581…

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## TNF — chronic heart failure

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (5/100) · **Posture:** Qualified

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 5 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0006` **QUALIFIES** — **No ChEMBL-recorded CHF approval for TNF drugs**
  ChEMBL lists 15 drugs with recorded mechanisms on TNF, including five at highest phase 4, but none is recorded as approved for an indication matching chronic heart failure. This limits the indication-specific approval evidence and does not establish whether trials showed benefit or harm.
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1825
- `find-0011` **QUALIFIES** — **Infliximab label carries a boxed safety warning**
  The FDA label for INFLECTRA, a TNF blocker, has a boxed warning for serious infections and malignancy. This is a general safety concern relevant to treatment decisions in chronic heart failure; the supplied label excerpt does not document a heart-failure-specific warning.
  Source: https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=37eaca10-d812-48bc-8b8e-b836bfa9968f

### Deferred evidence (excluded from score)

- `find-0008` **No recorded chronic heart failure approval** — The excerpt supports that no TNF drug is recorded as approved for chronic heart failure, but this approval-record absence does not establish whether clinical evidence supports or challenges TNF as a target.  
  ChEMBL lists 15 drugs with recorded mechanisms on TNF, including several approved TNF inhibitors, but none is recorded as approved for an indication matching chronic heart failure. This does not establish phase 2 or phase 3 trial outcomes.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1825

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 1 deferred claim(s) (find-0008) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability

## Open questions

- `q-0002` [seed] What phase 2 and phase 3 trials have tested drugs acting on TNF in chronic heart failure, and what were the results?
- `q-0003` [seed] Have any TNF-directed programmes in chronic heart failure failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links TNF to chronic heart failure?
- `q-0007` [chem:job-0001] Did TNF inhibitors show benefit or harm in clinical trials for chronic heart failure?
- `q-0009` [clinical:job-0002] Search ClinicalTrials.gov using specific TNF-directed drug names and heart failure terms, then retrieve posted outcomes for any phase 2 or phase 3 trials found.
- `q-0010` [clinical:job-0003] Search ClinicalTrials.gov for the etanercept heart failure trials by trial name or NCT number, then retrieve their posted outcomes.
- `q-0012` [literature:job-0004] Does the full infliximab label specify worsening heart failure or dose restrictions?
- `q-0013` [literature:job-0004] What heart-failure outcomes were reported in trials of TNF-directed drugs?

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
