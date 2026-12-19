# Mycelia decision dossier

**Goal:** Is JAK1 a valid drug target for Crohn disease?

Generated 2026-12-19T17:33:28Z · audit `cebf17da3d586c85` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 1 (effective stance — support 0, oppose 0, qualify 1, context 0; raw admitted: support 0, oppose 0, qualify 1)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 0 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| JAK1 — Crohn disease | Insufficient | Qualified | 5/100 | 0 / 0 / 1 | Insufficient admitted evidence to form a view. |

## JAK1 — Crohn disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (5/100) · **Posture:** Qualified

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 5 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0008` **QUALIFIES** — **Serious safety warnings constrain use**
  The upadacitinib label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This qualifies the target’s clinical case with significant safety concerns; the supplied evidence does not quantify risk in Crohn disease or establish causation for individual events.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095

### Deferred evidence (excluded from score)

- `find-0007` **Upadacitinib is indicated for Crohn disease** — The excerpt confirms upadacitinib is indicated for Crohn disease but does not establish its action on JAK1, which is needed to support the target-validity claim.  
  The FDA label indicates upadacitinib for adults with moderately to severely active Crohn disease after inadequate response or intolerance to one or more TNF blockers. This supports JAK1-containing inhibition as clinically validated in a defined patient group; the supplied evidence does not report trial efficacy estimates.  
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 1 deferred claim(s) (find-0007) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check ChEMBL mechanisms and potency series for chemical matter

## Open questions

- `q-0002` [seed] Do human genetic studies associate JAK1 variants or JAK1-pathway variants with Crohn disease risk, disease severity, or treatment response, and what findings argue against a causal role?
- `q-0003` [seed] What evidence links JAK1 signaling to Crohn disease biology in patient tissue, including JAK1 expression or activation in affected intestinal tissue compared with healthy controls?
- `q-0004` [seed] What structural and biochemical evidence supports selective inhibition of JAK1, and what potency and selectivity data are available for JAK1 inhibitors in cells relevant to Crohn disease?
- `q-0005` [seed] What JAK1-directed chemical matter has demonstrated target engagement and efficacy in Crohn disease models or clinical studies, and how selective is it against JAK2, JAK3, and TYK2?
- `q-0006` [seed] What material safety liabilities arise from inhibiting JAK1 in Crohn disease, including serious infections, malignancy, thrombosis, or effects caused by inhibiting other JAK family members?
- `q-0009` [clinical:job-0001] What were the induction and maintenance efficacy and safety outcomes in the phase 3 Crohn disease trials of upadacitinib?
- `q-0011` [literature:job-0004] Search for primary studies of JAK1-pathway variants and Crohn disease risk, severity, or treatment response.
- `q-0013` [clinical:job-0003] What were the induction and maintenance efficacy endpoints and safety outcomes in U-EXCEL, U-EXCEED, and U-ENDURE?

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
