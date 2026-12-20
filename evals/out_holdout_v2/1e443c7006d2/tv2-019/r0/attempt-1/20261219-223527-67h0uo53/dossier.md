# Mycelia decision dossier

**Goal:** Is there clinical evidence that MYH7 is a valid drug target for heart failure with reduced ejection fraction?

Generated 2026-12-20T04:38:02Z · audit `56d39c9aff87e186` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 1 (effective stance — support 0, oppose 0, qualify 1, context 0; raw admitted: support 0, oppose 0, qualify 1)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 0 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| MYH7 — heart failure with reduced ejection fraction | Insufficient | Qualified | 5/100 | 0 / 0 / 1 | Insufficient admitted evidence to form a view. |

## MYH7 — heart failure with reduced ejection fraction

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (5/100) · **Posture:** Qualified

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 5 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0010` **QUALIFIES** — **Phase 3 outcome posted; MYH7 link unverified**
  The completed Phase 3 trial of omecamtiv mecarbil in HFrEF posted results. Its primary composite outcome favored omecamtiv (reported difference 0.92, 95% CI 0.86–0.99; p=0.0252), while cardiovascular death was neutral (p=0.8555). The available trial result does not establish that omecamtiv acts on MYH7, so this is clinical evidence for the drug, not sufficient evidence for MYH7 target validity.
  Source: https://clinicaltrials.gov/study/NCT02929329

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Open questions

- `q-0001` [seed] Which drugs act directly on MYH7, and is any approved for heart failure with reduced ejection fraction?
- `q-0003` [seed] Have any MYH7-directed programmes in heart failure with reduced ejection fraction failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links MYH7 to heart failure with reduced ejection fraction?
- `q-0005` [seed] What safety problems have drugs acting on MYH7 shown?
- `q-0006` [chem:job-0001] Can MYH7 be mapped to a human single-protein ChEMBL target so its direct-acting drugs and indications can be checked?
- `q-0008` [clinical:job-0002] Does an independent target-mechanism source link omecamtiv mecarbil to MYH7 specifically?
- `q-0009` [chem:job-0003] Resolve MYH7 to a supported single-protein ChEMBL target, then check direct-acting drug mechanisms and HFrEF indications or approvals.
- `q-0011` [clinical:job-0004] Does an independent source establish omecamtiv mecarbil’s molecular target as MYH7?
- `q-0012` [clinical:job-0004] Are there Phase 2 HFrEF trials of MYH7-acting drugs, and were their results posted?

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
