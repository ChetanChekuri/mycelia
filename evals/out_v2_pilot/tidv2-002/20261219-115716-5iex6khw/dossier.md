# Mycelia decision dossier

**Goal:** Is there clinical evidence that JAK1 is a valid drug target for rheumatoid arthritis?

Generated 2026-12-19T18:00:16Z · audit `c60478aac3d79c7d` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 4 (effective stance — support 1, oppose 0, qualify 3, context 0; raw admitted: support 1, oppose 0, qualify 3)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 3
- **Falsification questions closed:** 1 of 1 · **open questions:** 7
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 3

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| JAK1 — rheumatoid arthritis | Hypothesis | Qualified | 36/100 | 1 / 0 / 3 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |

## JAK1 — rheumatoid arthritis

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (36/100) · **Posture:** Qualified

Rubric: evidence breadth 6 · triangulation 5 · translational 10 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0009` **Upadacitinib showed efficacy in a pivotal RA trial** (Posted trial results, critic 0.84) — https://clinicaltrials.gov/study/NCT02629159
  In the phase 3 trial NCT02629159, upadacitinib achieved an ACR20 response at week 12 in 70.5% of participants (95% CI 67.0–74.0), versus 36.4% with placebo and 63.0% with adalimumab. DAS28(CRP)-based clinical remission was 28.7% (95% CI 25.2–32.2), versus 6.1% and 18.0%, respectively. This supports clinical efficacy of a JAK1-containing inhibitor in RA, but the trial alone does not isolate JAK1’s contribution from other mechanism or drug-specific effects.
  Verified quote: “Upadacitinib n=651: 70.5 (95% CI 67.0–74.0)”

### Counter-evidence and qualifications

- `find-0007` **QUALIFIES** — **RA risk association at a JAK1-mapped locus**
  GWAS Catalog reports an association between rs562854285-A and rheumatoid arthritis (p=2.00e-11), with the locus mapped to both JAK1 and LINC01359. This supports genetic involvement near JAK1, but the reported result does not establish which gene is causal or whether the allele’s effect supports or contradicts JAK1 inhibition.
  Source: https://www.ebi.ac.uk/gwas/search?mapped_gene=JAK1&efo_trait=rheumatoid+arthritis
- `find-0012` **QUALIFIES** — **Serious safety warnings qualify the efficacy claim** → challenges `find-0009`
  The FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This is a material safety limitation on the clinical case for JAK1 inhibition in rheumatoid arthritis, though it does not contradict the reported week 12 efficacy results.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- `find-0014` **QUALIFIES** — **Upadacitinib improved RA outcomes, but the JAK1 link is unverified here**
  In the phase 3 trial, week 12 ACR20 response was 70.5% with upadacitinib (95% CI 67.0–74.0), versus 36.4% with placebo (95% CI 32.7–40.1) and 63.0% with adalimumab (95% CI 57.8–68.2). The ChEMBL result lists phase 4 JAK1 inhibitor records but identifies them only by molecule IDs, so these results do not verify that upadacitinib acts through JAK1 or establish the JAK1–RA hypothesis.
  Source: https://clinicaltrials.gov/study/NCT02629159

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression
- Check STRING and Reactome for pathway and complex context

## Unresolved conflicts

- `find-0009` vs `find-0012` (qualifies): **Upadacitinib showed efficacy in a pivotal RA trial** ↔ **Serious safety warnings qualify the efficacy claim** — The FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This is a material safety limitation on the clinical case for JAK1 inhibition in rheumatoid arthritis, though it does not contradict the reported week 12 efficacy results.

## Open questions

- `q-0002` [seed] What rheumatoid arthritis trials of JAK1 inhibitors were terminated, failed to meet primary endpoints, or showed inadequate efficacy, and what were their outcomes?
- `q-0004` [seed] What evidence links JAK1 activity to rheumatoid arthritis biology, including its role in disease-relevant cytokine signaling and JAK1 expression in affected human tissues?
- `q-0005` [seed] What structural data, binding sites, and selective chemical matter support pharmacological inhibition of JAK1, and how selective are these compounds against other JAK family kinases?
- `q-0006` [seed] What material safety liabilities have been observed with JAK1 inhibitors in rheumatoid arthritis, including serious infections, cardiovascular events, malignancy, thrombosis, and effects attributable to inhibition of ot…
- `q-0008` [literature:job-0002] What are the effect direction and functional consequences of rs562854285, and does the locus colocalize with JAK1 expression or protein levels?
- `q-0013` [redteam:job-0003] What risks and event rates were observed with upadacitinib in the rheumatoid arthritis trial results, and how did they compare with adalimumab and placebo?
- `q-0015` [clinical:job-0004] Verify upadacitinib’s target mechanism, then assess whether that mechanism is supported by the RA trial outcomes.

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
