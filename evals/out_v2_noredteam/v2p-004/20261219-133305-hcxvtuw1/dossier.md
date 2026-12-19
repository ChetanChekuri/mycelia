# Mycelia decision dossier

**Goal:** Is there clinical evidence that IL17A is a valid drug target for Crohn disease?

Generated 2026-12-19T19:34:16Z · audit `7fc3479b0063f3a2` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 2 (effective stance — support 0, oppose 2, qualify 0, context 0; raw admitted: support 0, oppose 2, qualify 0)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 0 · **open questions:** 7
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| IL17A — Crohn disease | Insufficient | Contested | 0/100 | 0 / 2 / 0 | Insufficient admitted evidence to form a view. |

## IL17A — Crohn disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Contested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0007` **CONTRADICTS** — **Secukinumab showed worse secondary outcomes than placebo**
  In a terminated phase II Crohn disease trial, secukinumab (AIN457) had lower reported response and remission/response percentages than placebo (26% vs 65%) and a smaller mean CDAI score reduction (-15.28 vs -52.85). These are posted secondary outcome values; the result does not provide confidence intervals or establish statistical significance. The record lists 6 serious and 36 other adverse-event terms, which are counts, not incidence, and do not establish a safety conclusion.
  Source: https://clinicaltrials.gov/study/NCT00584740
- `find-0008` **CONTRADICTS** — **Secukinumab trial stopped early for futility**
  The phase II secukinumab study NCT00584740 was terminated prematurely after meeting a planned interim futility criterion, which further weighs against IL17A as a Crohn disease target in this trial context.
  Source: https://clinicaltrials.gov/study/NCT00584740

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Open questions

- `q-0002` [seed] Has any IL-17A inhibitor been approved by a regulator for Crohn disease, and what indication-specific evidence supports that status?
- `q-0003` [seed] Do human genetic studies link IL17A variants or genetically altered IL-17A signaling to Crohn disease risk, and what direction of effect do they suggest?
- `q-0004` [seed] How does IL17A expression or IL-17A protein abundance differ between Crohn disease tissue and control tissue, and in which cell types or intestinal regions?
- `q-0005` [seed] What evidence shows that IL-17A is tractable as a drug target, including structures of IL-17A bound to inhibitors and validated chemical or biologic agents?
- `q-0006` [seed] What safety or selectivity liabilities are associated with inhibiting IL-17A, including evidence of new or worsened inflammatory bowel disease or serious infections?
- `q-0009` [clinical:job-0001] Retrieve Crohn disease trial outcomes and termination details for CJM112, including any posted adverse-event results.
- `q-0010` [literature:job-0002] Can a future search check large Crohn disease GWAS datasets for IL17A variants and determine the direction of any association?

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
