# Mycelia decision dossier

**Goal:** Is there clinical evidence that IL12B is a valid drug target for Crohn disease?

Generated 2026-12-19T19:07:40Z · audit `a7a20ece80e15a6e` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 4 (effective stance — support 2, oppose 1, qualify 1, context 0; raw admitted: support 2, oppose 1, qualify 1)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 4
- **Falsification questions closed:** 2 of 2 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| IL12B — Crohn disease | Hypothesis | Contested | 47/100 | 2 / 1 / 1 | Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed. |

## IL12B — Crohn disease

**Decision:** Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed.

**Readiness:** Hypothesis (47/100) · **Posture:** Contested

Rubric: evidence breadth 12 · triangulation 15 · translational 10 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0009` **Maintenance efficacy** (Posted trial results, critic 0.85) — https://clinicaltrials.gov/study/NCT01369355
  In the completed phase 3 maintenance study, week 44 clinical remission occurred in 63/129 participants on ustekinumab 90 mg every 12 weeks and 68/128 on 90 mg every 8 weeks, versus 47/131 on placebo. These results support sustained clinical efficacy; the reported values are participant counts.
  Verified quote: “Placebo Subcutaneously (SC) n=131: 47 vs Ustekinumab 90 Milligram (mg) SC Every 12 Weeks (q12w) n=129: 63”
- `find-0012` **Genetically proxied IL12B abundance and Crohn disease** (Europe PMC abstracts, critic 0.95) — https://europepmc.org/search?query=%22Genetic+Evaluation+of+IL12B+and+ITGB7+Therapeutic+Pathways%22
  A 2026 two-sample drug-target Mendelian randomization analysis using cis-pQTL instruments found that higher genetically proxied IL12B abundance was associated with increased Crohn disease risk (OR 1.357; 95% CI 1.278–1.441). This supports IL12B as a target hypothesis, with the direction suggesting that lowering IL12B could be beneficial. The result does not identify individual variant IDs or report their separate effects.
  Verified quote: “Higher genetically proxied IL12B abundance was associated with IBD (OR, 1.341; 95% CI, 1.280–1.405), Crohn disease (OR, 1.357; 95% CI, 1.278–1.441)”

### Counter-evidence and qualifications

- `find-0016` **CONTRADICTS** — **Terminated phase II Crohn disease trial of briakinumab** → challenges `find-0012`
  ClinicalTrials.gov lists the briakinumab (ABT-874) dose-ranging study in active Crohn disease as a terminated phase II trial with 246 participants. No outcomes were posted, so the termination is a negative clinical signal but does not establish lack of efficacy or why the trial stopped.
  Source: https://clinicaltrials.gov/search?cond=Crohn+disease&intr=briakinumab
- `find-0017` **QUALIFIES** — **Approved p40 blockade does not isolate IL-12’s contribution** → challenges `find-0012`
  The ustekinumab label identifies Crohn disease as an indication and says the drug binds p40, a subunit shared by IL-12 and IL-23. This supports clinical relevance of shared p40 blockade, but does not establish that the benefit is specifically due to IL12B-mediated IL-12 inhibition rather than IL-23 inhibition.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=052a3fb2-21c3-4c4e-a01e-afdd1accd1cd

### Deferred evidence (excluded from score)

- `find-0008` **Induction efficacy** — The source supports the reported response counts, but it does not establish that ustekinumab targets IL12B-encoded p40.  
  In the completed phase 3 induction study, week 6 clinical response occurred in 84/245 participants receiving ustekinumab 130 mg and 84/249 receiving approximately 6 mg/kg, compared with 53/247 on placebo. This supports clinical activity of the IL12B-encoded p40 targeting approach in Crohn disease; the reported values are participant counts.  
  Source: https://clinicaltrials.gov/study/NCT01369329
- `find-0010` **Safety reporting limitation** — The excerpt does not show the adverse-event counts or reporting limitations, so the claim needs supporting source text.  
  The induction record reports 43 serious and 8 other adverse event terms through up to week 8; the maintenance record reports 233 serious and 33 other event terms through up to week 272. The results explicitly characterize these as event-term counts, not incidence, and the summaries do not provide specific event terms or comparative safety rates. They therefore do not establish a safety margin.  
  Source: https://clinicaltrials.gov/study/NCT01369329

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 2 deferred claim(s) (find-0008, find-0010) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check ChEMBL mechanisms and potency series for chemical matter

## Unresolved conflicts

- `find-0012` vs `find-0016` (opposes): **Genetically proxied IL12B abundance and Crohn disease** ↔ **Terminated phase II Crohn disease trial of briakinumab** — ClinicalTrials.gov lists the briakinumab (ABT-874) dose-ranging study in active Crohn disease as a terminated phase II trial with 246 participants. No outcomes were posted, so the termination is a negative clinical signal but does not establish lack of efficacy or why the trial stopped.
- `find-0012` vs `find-0017` (qualifies): **Genetically proxied IL12B abundance and Crohn disease** ↔ **Approved p40 blockade does not isolate IL-12’s contribution** — The ustekinumab label identifies Crohn disease as an indication and says the drug binds p40, a subunit shared by IL-12 and IL-23. This supports clinical relevance of shared p40 blockade, but does not establish that the benefit is specifically due to IL12B-mediated IL-12 inhibition rather than IL-23 inhibition.

## Open questions

- `q-0001` [seed] What approved Crohn disease therapies directly bind the IL12B-encoded p40 subunit, and what do their FDA or EMA labels say about the indication?
- `q-0003` [seed] What Crohn disease trials of IL12B- or p40-targeting drugs were terminated or failed, and what reasons and outcomes were reported?
- `q-0005` [seed] How does IL12B expression or p40 production differ in Crohn disease intestinal tissue and relevant immune-cell populations compared with controls, and how is it associated with disease activity?
- `q-0006` [seed] What structural and chemical evidence supports selective engagement of IL12B-encoded p40, and how can the effects of IL12B inhibition be distinguished from inhibition of IL23A or IL12A?
- `q-0007` [seed] What material safety or selectivity liabilities have been reported for IL12B/p40 inhibition, including infection risks and effects on IL-12 versus IL-23 signaling?
- `q-0011` [clinical:job-0001] What specific adverse-event terms and arm-level rates were reported in the induction and maintenance studies?
- `q-0013` [literature:job-0002] Which IL12B cis-pQTL variants and regulatory regions drove this Mendelian randomization estimate, and do independent datasets replicate their directions and effects?
- `q-0018` [redteam:job-0005] Why was the briakinumab phase II Crohn disease trial terminated, and are efficacy or safety results available outside the posted results section?
- `q-0019` [redteam:job-0005] Do selective IL-12 or selective IL-23 trials in Crohn disease distinguish the contribution of IL12B-mediated IL-12 blockade?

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
