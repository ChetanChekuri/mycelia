# Mycelia decision dossier

**Goal:** Is there clinical evidence that TREM2 is a valid drug target for Alzheimer's disease?

Generated 2026-12-19T22:55:37Z · audit `9a0aa317cb90629e` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 4 (effective stance — support 1, oppose 3, qualify 0, context 0; raw admitted: support 1, oppose 3, qualify 0)
- **Contested groups:** 2 · **diligence-ready:** 0 · **distinct sources:** 3
- **Falsification questions closed:** 1 of 1 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 3

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| TREM2 — Alzheimer disease | Hypothesis | Contested | 26/100 | 1 / 1 / 0 | Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed. |
| TREM2 — Alzheimer's disease | Insufficient | Contested | 0/100 | 0 / 2 / 0 | Insufficient admitted evidence to form a view. |

## TREM2 — Alzheimer disease

**Decision:** Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed.

**Readiness:** Hypothesis (26/100) · **Posture:** Contested

Rubric: evidence breadth 6 · triangulation 5 · translational 5 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0011` **GWAS associations implicate TREM2 in Alzheimer disease** (GWAS associations, critic 0.99) — https://www.ebi.ac.uk/gwas/search?mapped_gene=TREM2&amp;efo_trait=Alzheimer+disease
  GWAS Catalog reports curated TREM2 associations with Alzheimer disease, including rs75932628-T at p=5.00e-28 and rs143332484-T at p=6.00e-26. The result does not state the alleles’ direction of effect or their functional consequences.
  Verified quote: “p=5.00e-28 Alzheimer disease \[rs75932628-T\] gene(s): TREM2”

### Counter-evidence and qualifications

- `find-0016` **CONTRADICTS** — **AL002 failed its primary endpoint** → challenges `find-0011`
  The AL002 Alzheimer’s program provides clinical counter-evidence for TREM2: its Phase 2 long-term extension was terminated because the parent study failed its primary endpoint and showed no treatment effects. This weakens the case for clinical efficacy, though it does not negate the reported genetic association itself.
  Source: https://clinicaltrials.gov/search?cond=Alzheimer+Disease&intr=AL002

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## TREM2 — Alzheimer's disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Contested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0007` **CONTRADICTS** — **AL002 phase 2 showed no significant benefit**
  In the completed phase 2 trial in early Alzheimer’s disease (n=356), AL002 did not improve the primary CDR-SB outcome at week 96: dose differences versus placebo ranged from -0.31 to 0.13, with p-values from 0.6341 to 0.8489. This opposes the TREM2 target hypothesis in this trial; it does not by itself rule out every TREM2 approach.
  Source: https://clinicaltrials.gov/study/NCT04592874
- `find-0008` **CONTRADICTS** — **AL002 extension stopped after parent trial failed**
  The AL002 long-term extension was terminated; the search result states it stopped because the parent study failed its primary endpoint and showed no treatment effects. This is additional negative clinical evidence for TREM2 targeting with AL002 in Alzheimer’s disease.
  Source: https://clinicaltrials.gov/search?cond=Alzheimer+Disease&intr=AL002

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Unresolved conflicts

- `find-0011` vs `find-0016` (opposes): **GWAS associations implicate TREM2 in Alzheimer disease** ↔ **AL002 failed its primary endpoint** — The AL002 Alzheimer’s program provides clinical counter-evidence for TREM2: its Phase 2 long-term extension was terminated because the parent study failed its primary endpoint and showed no treatment effects. This weakens the case for clinical efficacy, though it does not negate the reported genetic association itself.

## Open questions

- `q-0003` [seed] What evidence links TREM2 to Alzheimer's disease pathology in humans, and how does TREM2 expression vary across relevant brain cell types and disease stages?
- `q-0004` [seed] What evidence shows that TREM2 is pharmacologically tractable, including available structural data, binding sites, and selective chemical or antibody modulators?
- `q-0005` [seed] What efficacy or target-engagement signals have TREM2-targeting agents shown in Alzheimer's disease clinical trials, and how do those results compare with prespecified clinical endpoints?
- `q-0006` [seed] What safety liabilities have been observed or are anticipated from modulating TREM2, including effects on microglial function, immune responses, and selectivity relative to related receptors?
- `q-0009` [clinical:job-0001] Check regulatory records to determine whether any TREM2-targeting drug is approved for Alzheimer’s disease.
- `q-0012` [literature:job-0002] Do human genetic and clinical data show that increasing TREM2 activity improves Alzheimer disease outcomes?
- `q-0015` [clinical:job-0004] Did the full trial publication report target engagement, and did it show a pharmacodynamic response despite the neutral clinical outcomes?
- `q-0017` [redteam:job-0003] Check whether AL002’s published trial report identifies safety signals or subgroup effects that could explain the neutral result.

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
