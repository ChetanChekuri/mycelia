# Mycelia decision dossier

**Goal:** Is there clinical evidence that IL17A is a valid drug target for Crohn disease?

Generated 2026-12-19T19:16:03Z · audit `c6e04499ed35b013` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 4 (effective stance — support 0, oppose 3, qualify 1, context 0; raw admitted: support 0, oppose 3, qualify 1)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 4
- **Falsification questions closed:** 0 of 0 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 4

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| IL17A — Crohn disease | Insufficient | Contested | 0/100 | 0 / 3 / 1 | Insufficient admitted evidence to form a view. |

## IL17A — Crohn disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Contested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0008` **CONTRADICTS** — **Secukinumab failed in Crohn disease**
  The phase 2 AIN457 trial was terminated. Posted results favored placebo: remission and/or response was 26% with AIN457 versus 65% with placebo; remission was 10% versus 15%; and mean CDAI change was −15.28 versus −52.85. The record lists 6 serious and 36 other adverse-event terms, which are event-term counts, not incidence. This is clinical evidence against IL17A inhibition as a Crohn disease target; the posted excerpt does not provide confidence intervals.
  Source: https://clinicaltrials.gov/study/NCT00584740
- `find-0009` **CONTRADICTS** — **Secukinumab is not labeled for Crohn disease**
  The label search did not find Crohn disease among secukinumab's indications. The excerpt identifies secukinumab as selectively binding IL-17A, but does not establish approval for Crohn disease.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=77c4b13e-7df3-42d4-81db-3d0cddb7f67a
- `find-0012` **CONTRADICTS** — **Brodalumab Crohn trial terminated over worsening disease**
  A phase 2 brodalumab study in Crohn disease was terminated early after an imbalance in worsening disease among active-treatment participants. Posted week 6 results were mixed: remission was 3.1% with placebo and 3.1%, 15.2%, and 9.1% across three brodalumab doses. This is concerning evidence from an IL-17 pathway trial, though the supplied record does not establish that brodalumab specifically inhibits IL17A.
  Source: https://clinicaltrials.gov/search?cond=Crohn+disease&intr=brodalumab
- `find-0014` **QUALIFIES** — **Crohn genetics implicate IL23R, not directly IL17A**
  GWAS Catalog reports 28 curated Crohn disease associations mapped to IL23R, including p=1.00e-159. This supports genetic relevance of an upstream pathway gene, but does not establish IL17A as the causal effector or show that IL17A inhibition would treat Crohn disease.
  Source: https://www.ebi.ac.uk/gwas/search?mapped_gene=IL23R&efo_trait=Crohn+disease

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Open questions

- `q-0004` [seed] What evidence connects IL-17A activity to Crohn disease pathology, and how is IL-17A expressed in affected intestinal tissue compared with controls?
- `q-0005` [seed] What structural data, tractable binding sites, and selective chemical or biologic agents are available for IL-17A?
- `q-0006` [seed] What material safety liabilities have been observed with IL-17A inhibition, including effects on intestinal barrier function or worsening inflammatory bowel disease?
- `q-0007` [seed] What selectivity liabilities or differences among IL-17A, IL-17F, and IL-17 receptor blockade could affect the interpretation of Crohn disease clinical evidence?
- `q-0010` [clinical:job-0001] Review the full posted trial record for outcome definitions, analysis details, and adverse-event terms.
- `q-0011` [literature:job-0002] Check larger human genetic studies of IL-17 signaling pathway genes and Crohn disease risk.
- `q-0013` [redteam:job-0004] Check whether other IL17A-specific inhibitors have been tested in Crohn disease and whether their trial outcomes point in the same direction.
- `q-0015` [target:job-0003] Does human genetic or clinical evidence directly support or oppose IL17A inhibition in Crohn disease?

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
