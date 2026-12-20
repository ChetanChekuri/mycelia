# Mycelia decision dossier

**Goal:** Is there clinical evidence that DPP4 is a valid drug target for type 2 diabetes mellitus?

Generated 2026-12-20T03:38:15Z · audit `b4d231f793e1fc9f` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 4 (effective stance — support 3, oppose 0, qualify 0, context 1; raw admitted: support 3, oppose 0, qualify 0)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 3
- **Falsification questions closed:** 2 of 2 · **open questions:** 4
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 0

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| DPP4 — type 2 diabetes mellitus | Hypothesis | Falsification passed | 67/100 | 2 / 0 / 0 | Early hypothesis. Gather independent evidence and run a falsification pass. |
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |

## DPP4 — type 2 diabetes mellitus

**Decision:** Early hypothesis. Gather independent evidence and run a falsification pass.

**Readiness:** Hypothesis (67/100) · **Posture:** Falsification passed

Rubric: evidence breadth 12 · triangulation 15 · translational 10 · falsification 20 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0006` **DPP4 inhibitors approved for type 2 diabetes** (Other evidence, critic 0.98) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284
  ChEMBL lists seven DPP4 inhibitors as approved for type 2 diabetes mellitus, supporting DPP4 as a drug target for this disease.
  Verified quote: “Approved for an indication matching 'type 2 diabetes mellitus': ALOGLIPTIN BENZOATE”
- `find-0007` **Phase 3 saxagliptin efficacy** (Posted trial results, critic 0.96) — https://clinicaltrials.gov/study/NCT00661362
  A completed phase 3 trial of saxagliptin plus metformin in adults with type 2 diabetes had posted results. At week 24, the primary HbA1c difference versus placebo plus metformin was −0.42 percentage points (95% CI −0.55 to −0.29; p&lt;0.0001), supporting DPP4 as a drug target. This is one trial result and does not establish broader long-term benefit or safety.
  Verified quote: “difference -0.42, 95% CI -0.55 to -0.29, p=&lt;0.0001”

### What would change our mind / next checks

- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0013` **ChEMBL: drugs on DPP4 and approval for type 2 diabetes mellitus** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284
  ChEMBL: 19 drugs with a recorded mechanism on Dipeptidyl peptidase 4 (CHEMBL284). Approved for an indication matching 'type 2 diabetes mellitus': ALOGLIPTIN BENZOATE (type 2 diabetes mellitus), LINAGLIPTIN (type 2 diabetes mellitus), SAXAGLIPTIN HYDROCHLORIDE (type 2 diabetes mellitus), SITAGLIPTIN FUMARATE (type 2 diabetes mellitus), SITAGLIPTIN HYDROCHLORIDE MONOHYDRATE (type 2 diabetes mellitus), SITAGLIPTIN PHOSPHATE (type 2 diabetes mellitus), VILDAGLIPTIN (type 2 diabetes mellitus). ALOGL…

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Open questions

- `q-0004` [seed] What human genetic or biomarker evidence links DPP4 to type 2 diabetes mellitus?
- `q-0005` [seed] What safety problems have drugs acting on DPP4 shown?
- `q-0008` [clinical:job-0002] Review posted outcomes for the phase 2 sitagliptin trial NCT03359590 to assess its findings.
- `q-0012` [clinical:job-0003] Were any DPP4-directed type 2 diabetes programmes stopped for efficacy or safety reasons?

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
