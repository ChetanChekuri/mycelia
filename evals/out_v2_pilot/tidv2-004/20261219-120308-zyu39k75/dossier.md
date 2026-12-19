# Mycelia decision dossier

**Goal:** Is there clinical evidence that CETP is a valid drug target for atherosclerotic cardiovascular disease?

Generated 2026-12-19T18:05:22Z · audit `b2f3befe91330e3c` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 3 (effective stance — support 2, oppose 0, qualify 1, context 0; raw admitted: support 2, oppose 0, qualify 1)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 1 of 2 · **open questions:** 11
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| CETP — atherosclerotic cardiovascular disease | Hypothesis | Qualified | 36/100 | 2 / 0 / 1 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |

## CETP — atherosclerotic cardiovascular disease

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (36/100) · **Posture:** Qualified

Rubric: evidence breadth 6 · triangulation 5 · translational 10 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0008` **Anacetrapib reduced major coronary events** (Posted trial results, critic 0.91) — https://clinicaltrials.gov/study/NCT01252953
  In the randomized REVEAL trial, major coronary events occurred in 1640 of 15225 participants receiving anacetrapib and 1803 of 15224 receiving placebo. Major atherosclerotic events occurred in 1383 versus 1483 participants. Mortality results were not included in the returned outcome summary, so this evidence does not establish an effect on mortality.
  Verified quote: “Anacetrapib n=15225: 1640 vs Placebo Anacetrapib n=15224: 1803”
- `find-0012` **REVEAL major coronary events** (Posted trial results, critic 0.92) — https://clinicaltrials.gov/study/NCT01252953
  In REVEAL, major coronary events were reported in 1,640 participants receiving anacetrapib and 1,803 receiving placebo. This supports clinical activity of CETP inhibition on a coronary outcome, but the supplied results do not give all-cause or cardiovascular mortality outcomes.
  Verified quote: “Anacetrapib n=15225: 1640 vs Placebo Anacetrapib n=15224: 1803”

### Counter-evidence and qualifications

- `find-0014` **QUALIFIES** — **Dalcetrapib trial was terminated and showed little change in plaque measures** → challenges `find-0008`
  A terminated phase 3 study of another CETP inhibitor, dalcetrapib, reported coronary plaque-volume change of 0.6 versus 0.5 and identical carotid intima-media thickness change of 0.003 mm/year in both groups. This qualifies the broader CETP-target claim, though it does not directly contradict the anacetrapib event reduction in REVEAL.
  Source: https://clinicaltrials.gov/study/NCT01059682

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Unresolved conflicts

- `find-0008` vs `find-0014` (qualifies): **Anacetrapib reduced major coronary events** ↔ **Dalcetrapib trial was terminated and showed little change in plaque measures** — A terminated phase 3 study of another CETP inhibitor, dalcetrapib, reported coronary plaque-volume change of 0.6 versus 0.5 and identical carotid intima-media thickness change of 0.003 mm/year in both groups. This qualifies the broader CETP-target claim, though it does not directly contradict the anacetrapib event reduction in REVEAL.

## Open questions

- `q-0002` [seed] Did any CETP inhibitor receive regulatory approval for reducing cardiovascular events in atherosclerotic cardiovascular disease, and what evidence supported the decision?
- `q-0003` [seed] What do human genetic variants that alter CETP activity or HDL cholesterol show about their association with coronary artery disease and other atherosclerotic cardiovascular outcomes?
- `q-0004` [seed] How strongly is CETP associated with atherosclerotic cardiovascular disease in human genetic and disease-association datasets, and where and in which cell types is CETP expressed?
- `q-0005` [seed] What structural information is available for CETP, and does it identify binding sites or mechanisms suitable for pharmacological inhibition?
- `q-0006` [seed] What CETP inhibitors or other chemical matter have demonstrated target engagement and selectivity, and how well do their pharmacological effects translate across species?
- `q-0007` [seed] What material safety liabilities have emerged for CETP inhibition, including effects on blood pressure, aldosterone, liver function, or other pathways, and which liabilities appear target-related?
- `q-0011` [clinical:job-0003] Check regulatory records and pivotal CETP inhibitor trial results to determine whether any inhibitor was approved to reduce cardiovascular events.
- `q-0013` [clinical:job-0004] Retrieve posted all-cause and cardiovascular mortality outcomes for REVEAL and randomized CETP inhibitor trials in ASCVD.
- `q-0015` [redteam:job-0005] Did the terminated dalcetrapib program stop for efficacy, safety, or another sponsor reason?
- `q-0016` [redteam:job-0005] What were the posted REVEAL mortality outcomes and longer-term safety findings for anacetrapib?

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
