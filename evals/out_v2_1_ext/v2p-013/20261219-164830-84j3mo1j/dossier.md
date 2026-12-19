# Mycelia decision dossier

**Goal:** Is there clinical evidence that LOXL2 is a valid drug target for idiopathic pulmonary fibrosis?

Generated 2026-12-19T22:51:24Z · audit `cf51ced774c9c2e4` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 1 (effective stance — support 0, oppose 1, qualify 0, context 0; raw admitted: support 0, oppose 1, qualify 0)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 0 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| LOXL2 — idiopathic pulmonary fibrosis | Insufficient | Contested | 0/100 | 0 / 1 / 0 | Insufficient admitted evidence to form a view. |

## LOXL2 — idiopathic pulmonary fibrosis

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Contested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0007` **CONTRADICTS** — **Simtuzumab failed to improve progression-free survival in IPF**
  In the phase 2 IPF trial, simtuzumab did not significantly improve the primary progression-free survival outcome: the reported difference was 1.13 (95% CI 0.88 to 1.45; p=0.329). The trial was terminated for lack of efficacy. This is clinical evidence against LOXL2 inhibition with simtuzumab in IPF.
  Source: https://clinicaltrials.gov/study/NCT01769196

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Open questions

- `q-0002` [seed] What human genetic variants in or near LOXL2 are associated with idiopathic pulmonary fibrosis risk, disease progression, or lung function, and do those associations support or contradict LOXL2 inhibition?
- `q-0003` [seed] What evidence links LOXL2 expression or activity in human IPF lung tissue to fibrosis severity or progression, and which lung cell types show the strongest signal?
- `q-0004` [seed] What structural or biochemical evidence establishes that LOXL2 can be selectively engaged by drugs, and what potent, selective LOXL2 inhibitors or other chemical matter have been reported?
- `q-0005` [seed] What safety liabilities have been observed or predicted for inhibiting LOXL2, including effects on wound healing, connective tissue, or other lysyl oxidase family members?
- `q-0006` [seed] How do the pharmacokinetics and lung target engagement of simtuzumab or other LOXL2 inhibitors relate to their efficacy or lack of efficacy in IPF clinical studies?
- `q-0008` [clinical:job-0001] Did other LOXL2 inhibitors show clinical efficacy or encounter safety limitations in IPF?
- `q-0009` [literature:job-0004] Check published human genetic studies and clinical trial outcomes for LOXL2 inhibition in idiopathic pulmonary fibrosis.
- `q-0011` [literature:job-0003] Which human IPF lung-tissue cell types express LOXL2 most strongly, and does expression correlate with fibrosis severity or progression?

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
