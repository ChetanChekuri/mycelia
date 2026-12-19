# Mycelia decision dossier

**Goal:** Is there clinical evidence that IL12B is a valid drug target for Crohn disease?

Generated 2026-12-19T17:57:15Z · audit `d57a930e08666d5c` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 1 (effective stance — support 0, oppose 0, qualify 1, context 0; raw admitted: support 0, oppose 0, qualify 1)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 0 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| IL12B — Crohn disease | Insufficient | Qualified | 5/100 | 0 / 0 / 1 | Insufficient admitted evidence to form a view. |

## IL12B — Crohn disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (5/100) · **Posture:** Qualified

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 5 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0012` **QUALIFIES** — **Ustekinumab phase 2 response signal**
  In the completed phase 2 Crohn disease trial, the combined ustekinumab groups had a clinical response in 25 of 51 participants at week 8, compared with 21 of 53 in the combined placebo groups. Clinical remission was reported in 13 of 51 versus 9 of 53. These raw counts provide a limited efficacy signal for IL12B targeting, but the returned results do not provide confidence intervals or a statistical comparison to establish the strength of the difference.
  Source: https://clinicaltrials.gov/study/NCT00265122

### Deferred evidence (excluded from score)

- `find-0007` **Ustekinumab showed phase 3 clinical response in Crohn disease** — The excerpt supports a phase 3 response to ustekinumab, but does not establish that the drug acts on IL12B, so the result alone does not materially support IL12B target validity.  
  In the completed phase 3 study NCT01369329, week 6 clinical response was reported for 84 of 245 participants receiving ustekinumab 130 mg and 84 of 249 receiving approximately 6 mg/kg, versus 53 of 247 receiving placebo. This supports clinical efficacy for the IL12B–Crohn disease hypothesis, though the supplied result does not include confidence intervals or establish the drug’s mechanism.  
  Source: https://clinicaltrials.gov/study/NCT01369329
- `find-0009` **Ustekinumab has a Crohn disease indication** — The excerpt supports ustekinumab-aekn’s Crohn disease indication, but does not establish that it acts on IL12B, so it cannot yet support IL12B target validity.  
  The FDA label indicates ustekinumab-aekn for adults with moderately to severely active Crohn disease. This supports clinical precedent for the indication, but the returned label excerpt does not establish that IL12B is the drug’s target.  
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=052a3fb2-21c3-4c4e-a01e-afdd1accd1cd

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 2 deferred claim(s) (find-0007, find-0009) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Open questions

- `q-0001` [seed] Have any IL12B-targeting drugs, including ustekinumab or briakinumab, been approved for Crohn disease, and what regulatory evidence supports each approval?
- `q-0003` [seed] Do human genetic studies link IL12B variants or altered IL12B function to Crohn disease risk or severity, and what is the direction of the evidence?
- `q-0004` [seed] What evidence links IL12B activity to Crohn disease biology, and where and at what levels is IL12B expressed in relevant human tissues and immune cell types?
- `q-0005` [seed] What structural, biochemical, or medicinal chemistry evidence supports direct IL12B engagement, and what clinical or preclinical chemical matter exists against IL12B?
- `q-0006` [seed] What material safety liabilities are associated with inhibiting IL12B, including risks from blocking both IL-12 and IL-23 signaling, and what selectivity evidence distinguishes IL12B inhibition from inhibition of either…
- `q-0008` [clinical:job-0002] What were the full results and termination reason for the phase 2 briakinumab Crohn disease trial NCT00562887?
- `q-0010` [clinical:job-0001] Verify the mechanisms of ustekinumab and briakinumab and whether either has clinical efficacy evidence specifically attributable to IL12B inhibition in Crohn disease.
- `q-0011` [target:job-0003] Do IL12B variants or genetically predicted IL12B levels associate with Crohn disease risk or severity in primary human genetic studies?
- `q-0013` [clinical:job-0004] What do later phase ustekinumab Crohn disease results show for clinical efficacy and remission?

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
