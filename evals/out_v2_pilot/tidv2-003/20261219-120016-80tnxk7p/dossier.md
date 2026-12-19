# Mycelia decision dossier

**Goal:** Is there clinical evidence that IL17A is a valid drug target for Crohn disease?

Generated 2026-12-19T18:03:08Z · audit `e16c89398b75cdd9` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 3 (effective stance — support 0, oppose 2, qualify 1, context 0; raw admitted: support 0, oppose 2, qualify 1)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 3
- **Falsification questions closed:** 0 of 0 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 3

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| IL17A — Crohn disease | Insufficient | Contested | 0/100 | 0 / 2 / 1 | Insufficient admitted evidence to form a view. |

## IL17A — Crohn disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Contested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0008` **CONTRADICTS** — **Secukinumab phase 2 results oppose IL17A inhibition**
  In a terminated phase 2 Crohn disease trial of AIN457 (secukinumab), the posted secondary outcome for remission and/or response was 26% with AIN457 (n=39) versus 65% with placebo (n=20). Mean CDAI change was −15.28 versus −52.85, respectively. These results oppose IL17A inhibition as a Crohn disease treatment, with the caveat that the reported outcomes are secondary.
  Source: https://clinicaltrials.gov/study/NCT00584740
- `find-0013` **CONTRADICTS** — **Brodalumab Crohn trial stopped over worsening disease**
  A phase 2 trial of brodalumab in 130 adults was terminated early after an imbalance in worsening Crohn disease in active-treatment participants. This is negative clinical evidence for the tested intervention, though the result does not establish the effect of selective IL17A inhibition.
  Source: https://clinicaltrials.gov/search?cond=Crohn+disease&intr=brodalumab
- `find-0014` **QUALIFIES** — **Brodalumab showed no consistent remission benefit**
  At week 6, remission was 3.1% with placebo and 3.1%, 15.2%, and 9.1% across the three brodalumab doses. Treatment-emergent adverse events were reported in 25 placebo participants and 23, 27, and 28 participants across those doses. The varying efficacy results do not show a consistent dose response; these data qualify the target assessment alongside the trial’s early termination.
  Source: https://clinicaltrials.gov/study/NCT01150890

### Deferred evidence (excluded from score)

- `find-0011` **No Crohn disease indication found for secukinumab** — The label excerpt supports that Crohn disease is not among the listed indications, but this absence does not establish clinical evidence bearing on IL17A target validity.  
  The FDA label identifies secukinumab as an interleukin-17A antagonist, but the Crohn disease indication lookup returned no matching indication. This does not establish whether IL17A is biologically invalid for Crohn disease.  
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=77c4b13e-7df3-42d4-81db-3d0cddb7f67a

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 1 deferred claim(s) (find-0011) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability

## Open questions

- `q-0001` [seed] Have any IL17A-targeting drugs been approved for Crohn disease, and what were the regulatory decisions?
- `q-0002` [seed] What were the efficacy and safety outcomes of Crohn disease trials of secukinumab or brodalumab, and were any trials terminated?
- `q-0004` [seed] How strongly is IL17A associated with Crohn disease in human intestinal tissue, and which cell types show increased IL17A expression?
- `q-0005` [seed] What structural or chemical evidence supports selectively inhibiting IL17A, including the binding sites and clinical agents that engage it?
- `q-0006` [seed] What material safety or selectivity liabilities have been reported for IL17A inhibition, including infection risks or worsening inflammatory bowel disease?
- `q-0007` [clinical:job-0001] Can a future run provide access to the listed ClinicalTrials.gov search and results tools?
- `q-0010` [literature:job-0002] Does broader human genetic evidence at or near IL17A support or contradict a role in Crohn disease risk?
- `q-0012` [clinical:job-0003] Were IL17A-targeting trials in Crohn disease stopped or did they report unfavorable outcomes?
- `q-0015` [clinical:job-0004] Do other non-secukinumab IL17A inhibitors have Crohn disease trial results that clarify whether the brodalumab result generalizes?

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
