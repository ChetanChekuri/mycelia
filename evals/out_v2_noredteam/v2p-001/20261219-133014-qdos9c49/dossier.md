# Mycelia decision dossier

**Goal:** Is there clinical evidence that IL12B is a valid drug target for Crohn disease?

Generated 2026-12-19T19:31:31Z · audit `11ba97864539d675` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 1 (effective stance — support 1, oppose 0, qualify 0, context 0; raw admitted: support 1, oppose 0, qualify 0)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 0 · **open questions:** 6
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 0

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| IL12B — Crohn disease | Hypothesis | Not stress-tested | 26/100 | 1 / 0 / 0 | Early hypothesis. Gather independent evidence and run a falsification pass. |

## IL12B — Crohn disease

**Decision:** Early hypothesis. Gather independent evidence and run a falsification pass.

**Readiness:** Hypothesis (26/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 5 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0007` **Ustekinumab is approved for Crohn disease and targets p40** (FDA label & warnings, critic 0.90) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=052a3fb2-21c3-4c4e-a01e-afdd1accd1cd
  The FDA label lists ustekinumab-aekn for adults with moderately to severely active Crohn disease and says it binds the p40 subunit shared by IL-12 and IL-23. This supports IL12B as a drug target in Crohn disease. In the phase 3 UNITI-2 results, week 6 clinical response counts were 60/209 for placebo, 108/209 for 130 mg ustekinumab, and 116/209 for approximately 6 mg/kg; week 8 remission counts were 41/209, 64/209, and 84/209, respectively. These are descriptive counts; the result excerpt provid…
  Verified quote: “Ustekinumab-aekn is indicated for the treatment of adult patients with moderately to severely active Crohn’s disease.”

### Deferred evidence (excluded from score)

- `find-0008` **Phase 3 posted outcomes show higher response and remission counts** — The excerpt shows higher response and remission counts with ustekinumab, but provides only raw counts and no effect estimate or statistical test, so it does not establish clinical benefit.  
  In the completed phase 3 UNITI-2 study, posted results show more participants with clinical response at week 6 and clinical remission at week 8 in both ustekinumab groups than in the placebo group. The excerpt reports participant counts but no effect estimate or statistical test, so these numbers alone do not establish statistical significance.  
  Source: https://clinicaltrials.gov/study/NCT01369342

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Resolve 1 deferred claim(s) (find-0008) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check ChEMBL mechanisms and potency series for chemical matter

## Open questions

- `q-0002` [seed] What were the efficacy and safety outcomes of clinical trials of briakinumab or other IL12B/p40-targeting drugs in Crohn disease, including any trials that failed or were terminated?
- `q-0003` [seed] Do human genetic studies associate IL12B variants with Crohn disease risk or severity, and what do the direction and strength of those associations imply about inhibiting IL12B?
- `q-0004` [seed] What evidence links IL12B and IL-12/IL-23 signaling to Crohn disease tissue biology, including IL12B expression in affected intestinal tissue compared with controls?
- `q-0005` [seed] What structural or biochemical evidence supports selective binding of IL12B/p40 by drugs such as ustekinumab, and what other IL12B-targeting chemical or biologic matter has demonstrated activity?
- `q-0006` [seed] What material safety or selectivity liabilities have been reported for IL12B/p40 inhibition, including risks from blocking both IL-12 and IL-23 signaling or from effects on host defense?
- `q-0009` [literature:job-0002] Retrieve the complete 2026 Mendelian randomization abstract or paper to check the Crohn-specific IL12B effect estimate, direction, and strength.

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
