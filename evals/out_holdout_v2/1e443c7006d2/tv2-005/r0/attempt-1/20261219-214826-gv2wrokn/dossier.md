# Mycelia decision dossier

**Goal:** Is there clinical evidence that C5 is a valid drug target for paroxysmal nocturnal hemoglobinuria?

Generated 2026-12-20T03:50:37Z · audit `18c0a1058f5c79b2` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 2 (effective stance — support 0, oppose 0, qualify 2, context 0; raw admitted: support 0, oppose 0, qualify 2)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 0 of 0 · **open questions:** 6
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| C5 — paroxysmal nocturnal hemoglobinuria | Insufficient | Qualified | 5/100 | 0 / 0 / 2 | Insufficient admitted evidence to form a view. |

## C5 — paroxysmal nocturnal hemoglobinuria

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (5/100) · **Posture:** Qualified

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 5 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0007` **QUALIFIES** — **Phase 3 switch trial favored pegcetacoplan over eculizumab for hemoglobin**
  NCT03500549 was completed with results posted. In the randomized comparison, the primary hemoglobin outcome favored pegcetacoplan-to-pegcetacoplan over eculizumab-to-pegcetacoplan: difference 3.84 g/dL (95% CI 2.33 to 5.34; p&lt;0.0001). This qualifies C5 as a PNH target because it shows a benefit for switching from the C5 inhibitor eculizumab to pegcetacoplan, but the trial does not establish the efficacy of initiating C5-directed treatment.
  Source: https://clinicaltrials.gov/study/NCT03500549
- `find-0009` **QUALIFIES** — **Boxed warning for serious meningococcal infections**
  The eculizumab label carries a boxed warning that complement inhibition increases the risk of serious meningococcal infection, with life-threatening and fatal infections reported. This is a material safety limitation for C5-directed treatment of PNH and requires a safety strategy; it qualifies the target’s clinical viability without negating the label’s PNH indication.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=002f9748-b0e8-4b6e-a38b-56930a839491

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Open questions

- `q-0001` [seed] Which drugs act directly on C5, and is any approved for paroxysmal nocturnal hemoglobinuria?
- `q-0003` [seed] Have any C5-directed programmes in paroxysmal nocturnal hemoglobinuria failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links C5 to paroxysmal nocturnal hemoglobinuria?
- `q-0006` [chem:job-0001] For CHEMBL2364163 (Complement C5), which drugs act directly on C5, and are any approved for paroxysmal nocturnal hemoglobinuria?
- `q-0008` [clinical:job-0002] Retrieve posted outcomes and primary endpoints for the terminated phase 2 PNH studies, and identify which interventions directly target C5.
- `q-0010` [redteam:job-0004] What precautions and residual infection risks are reported for C5 inhibitors used in PNH?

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
