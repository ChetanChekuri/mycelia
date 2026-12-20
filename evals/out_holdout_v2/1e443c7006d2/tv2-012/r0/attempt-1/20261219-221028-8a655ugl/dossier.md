# Mycelia decision dossier

**Goal:** Is there clinical evidence that SOAT1 is a valid drug target for coronary atherosclerosis?

Generated 2026-12-20T04:13:24Z · audit `9fa00699228522be` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 2 (effective stance — support 1, oppose 1, qualify 0, context 0; raw admitted: support 1, oppose 1, qualify 0)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 0 of 0 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |
| SOAT1 — coronary atherosclerosis | Insufficient | Contested | 0/100 | 0 / 1 / 0 | Insufficient admitted evidence to form a view. |

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0011` **ChEMBL: drugs on SOAT1 and approval for coronary atherosclerosis** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2782
  ChEMBL: 3 drugs with a recorded mechanism on Sterol O-acyltransferase 1 (CHEMBL2782). None is recorded as approved for an indication matching 'coronary atherosclerosis'. PACTIMIBE (CHEMBL478858): Acyl coenzyme A:cholesterol acyltransferase 1 inhibitor; highest phase 2; for coronary artery disease: 2 BENFLUOREX (CHEMBL400599): Acyl coenzyme A:cholesterol acyltransferase 1 inhibitor; highest phase 4 (approved) NEVANIMIBE (CHEMBL46423): Acyl coenzyme A:cholesterol acyltransferase 1 inhibitor; high…

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## SOAT1 — coronary atherosclerosis

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Contested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0012` **CONTRADICTS** — **Pactimibe did not improve coronary atherosclerosis**
  In the phase 2 coronary disease trial, ACAT inhibition did not improve the primary efficacy measure, percent atheroma volume, and adversely affected two major secondary IVUS measures.
  Source: https://europepmc.org/search?query=TITLE_ABS%3Apactimibe+AND+TITLE_ABS%3Acoronary

### Deferred evidence (excluded from score)

- `find-0006` **Phase 2 precedent without outcome evidence** — The excerpt supports pactimibe’s phase 2 status for coronary artery disease, but this is clinical-testing precedent without outcome evidence and does not establish target validity.  
  ChEMBL records SOAT1 inhibitor pactimibe at phase 2 for coronary artery disease. This establishes clinical testing precedent, but the available evidence does not report trial outcomes or show that SOAT1 is clinically effective for coronary atherosclerosis.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2782
- `find-0009` **SOAT1 inhibitors reached clinical development, with no matching coronary indication approval** — The excerpt supports phase 2 development and no matching approval, but those facts alone do not establish clinical efficacy or materially resolve SOAT1 target validity.  
  ChEMBL records pactimibe as an acyl coenzyme A:cholesterol acyltransferase 1 inhibitor at phase 2 for coronary artery disease. It reports no drug approved for an indication matching coronary atherosclerosis. This supports clinical investigation of SOAT1 but does not establish clinical efficacy or approval for the disease.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2782

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Resolve 2 deferred claim(s) (find-0006, find-0009) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability

## Open questions

- `q-0001` [seed] Which drugs act directly on SOAT1, and is any approved for coronary atherosclerosis?
- `q-0002` [seed] What phase 2 and phase 3 trials have tested drugs acting on SOAT1 in coronary atherosclerosis, and what were the results?
- `q-0003` [seed] Have any SOAT1-directed programmes in coronary atherosclerosis failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links SOAT1 to coronary atherosclerosis?
- `q-0005` [seed] What safety problems have drugs acting on SOAT1 shown?
- `q-0007` [clinical:job-0002] Identify the phase 2 pactimibe trial and retrieve its posted or published outcomes.
- `q-0008` [clinical:job-0003] Retrieve the published pactimibe trial abstract and assess its coronary artery disease outcomes.
- `q-0010` [chem:job-0004] Did pactimibe show clinical efficacy in coronary artery disease trials?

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
