# Mycelia decision dossier

**Goal:** Is JAK1 a valid drug target for Crohn disease?

Generated 2026-12-19T17:44:57Z · audit `c6c594ba71deea61` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 3 (effective stance — support 1, oppose 0, qualify 2, context 0; raw admitted: support 1, oppose 0, qualify 2)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 1 of 1 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| JAK1 — Crohn disease | Hypothesis | Qualified | 36/100 | 1 / 0 / 2 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |

## JAK1 — Crohn disease

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (36/100) · **Posture:** Qualified

Rubric: evidence breadth 6 · triangulation 5 · translational 10 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0008` **Upadacitinib showed Crohn disease efficacy** (Posted trial results, critic 0.92) — https://clinicaltrials.gov/study/NCT03345836
  In a completed phase 3 trial, upadacitinib 45 mg had higher Week 12 clinical remission than placebo (38.9% vs 21.1%) and higher endoscopic response (34.6% vs 3.5%). This supports upadacitinib in Crohn disease, but the supplied results do not independently establish that the benefit is attributable to JAK1 inhibition.
  Verified quote: “Upadacitinib 45 mg n=324: 38.9 (95% CI 33.6–44.2)”

### Counter-evidence and qualifications

- `find-0009` **QUALIFIES** — **Upadacitinib has a significant labeled safety warning**
  The FDA label indicates upadacitinib for certain adults with moderately to severely active Crohn disease, while carrying a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This qualifies the therapeutic case with a material safety consideration; the supplied evidence does not establish a JAK1-specific safety liability.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- `find-0012` **QUALIFIES** — **Boxed safety warning qualifies clinical use** → challenges `find-0008`
  The current FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This materially qualifies the clinical benefit by adding serious safety concerns to upadacitinib use in Crohn disease.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Unresolved conflicts

- `find-0008` vs `find-0012` (qualifies): **Upadacitinib showed Crohn disease efficacy** ↔ **Boxed safety warning qualifies clinical use** — The current FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This materially qualifies the clinical benefit by adding serious safety concerns to upadacitinib use in Crohn disease.

## Open questions

- `q-0002` [seed] Do human genetic variants that alter JAK1 function or expression associate with Crohn disease risk or severity, and what direction of effect do they indicate?
- `q-0003` [seed] What evidence links JAK1 activity to Crohn disease biology in human intestinal tissue, including JAK1 expression and pathway activation in affected versus unaffected tissue?
- `q-0004` [seed] Which immune and intestinal cell types express JAK1 in Crohn disease, and how does expression compare with healthy controls?
- `q-0005` [seed] What structural data, validated binding sites, and selective chemical inhibitors are available for JAK1, and what do they show about its pharmacological tractability?
- `q-0006` [seed] What safety liabilities arise from inhibiting JAK1, including effects on host defense, blood cell production, or other cytokine pathways, and how selective are available inhibitors over other JAK family kinases?
- `q-0007` [literature:job-0002] Can a targeted human genetics analysis identify Crohn disease risk variants that alter JAK1 expression or function, and establish the direction of effect?
- `q-0010` [clinical:job-0001] Verify the target mechanism of upadacitinib and filgotinib, then assess the full posted safety outcomes and any terminated Crohn disease trials.
- `q-0013` [redteam:job-0004] How do the serious safety risks compare with alternative therapies for Crohn disease, and what are the rates in the Crohn trials?
- `q-0016` [literature:job-0003] Do peer-reviewed studies directly compare JAK1 expression, phosphorylation, or downstream signaling in affected versus unaffected human Crohn intestinal tissue?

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
