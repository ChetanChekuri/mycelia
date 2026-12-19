# Mycelia decision dossier

**Goal:** Is there clinical evidence that CFTR is a valid drug target for cystic fibrosis?

Generated 2026-12-19T19:10:34Z · audit `62ff3e2015102c65` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 2 (effective stance — support 1, oppose 1, qualify 0, context 0; raw admitted: support 1, oppose 1, qualify 0)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 0 of 1 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| CFTR — cystic fibrosis | Hypothesis | Contested | 26/100 | 1 / 1 / 0 | Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed. |

## CFTR — cystic fibrosis

**Decision:** Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed.

**Readiness:** Hypothesis (26/100) · **Posture:** Contested

Rubric: evidence breadth 6 · triangulation 5 · translational 5 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0013` **Pathogenic CFTR variants are linked to cystic fibrosis** (ClinVar variants, critic 0.90) — https://www.ncbi.nlm.nih.gov/clinvar/?term=CFTR%5Bgene%5D+AND+%28%22clinsig+pathogenic%22%5BProperties%5D+OR+%22clinsig+likely+pathogenic%22%5BProperties%5D%29
  ClinVar reports 1,728 pathogenic or likely pathogenic CFTR records. The displayed examples include frameshift and other variants classified as pathogenic and associated with cystic fibrosis. These are record counts, not patient counts.
  Verified quote: “1728 pathogenic or likely pathogenic record(s) for CFTR”

### Counter-evidence and qualifications

- `find-0011` **CONTRADICTS** — **Terminated QBW251 cystic fibrosis trial**
  The phase 1/2 QBW251 study in cystic fibrosis was terminated. Day 15 lung-clearance-index changes were mixed across cohorts: 0.27, -0.85, and -0.13 for QBW251 versus 0.28 for placebo. The posted excerpt gives no reason for termination, so this is counter-evidence from a terminated mechanism trial, not proof that CFTR is an invalid target.
  Source: https://clinicaltrials.gov/study/NCT02190604

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Unresolved conflicts

- `find-0013` vs `find-0011` (opposes): **Pathogenic CFTR variants are linked to cystic fibrosis** ↔ **Terminated QBW251 cystic fibrosis trial** — The phase 1/2 QBW251 study in cystic fibrosis was terminated. Day 15 lung-clearance-index changes were mixed across cohorts: 0.27, -0.85, and -0.13 for QBW251 versus 0.28 for placebo. The posted excerpt gives no reason for termination, so this is counter-evidence from a terminated mechanism trial, not proof that CFTR is an invalid target.

## Open questions

- `q-0001` [seed] Which FDA- or EMA-approved drugs directly modulate CFTR for cystic fibrosis, and what clinical evidence supported their approval?
- `q-0004` [seed] What evidence connects CFTR expression and dysfunction in relevant human tissues to cystic fibrosis disease severity or phenotype?
- `q-0005` [seed] What structural, functional, or chemical evidence supports direct pharmacological modulation of CFTR, including the mechanisms and variant coverage of approved CFTR modulators?
- `q-0006` [seed] What material safety or selectivity liabilities have been reported for CFTR modulators used to treat cystic fibrosis?
- `q-0010` [clinical:job-0001] What were the phase 3 trial’s measured outcomes and effect sizes?
- `q-0012` [redteam:job-0003] What reason did the sponsor give for terminating NCT02190604, and do the full posted results show a clear pharmacodynamic or safety failure?
- `q-0015` [literature:job-0004] What clinical trial outcomes show that CFTR modulators improve cystic fibrosis outcomes?
- `q-0016` [falsification] Try to refute admitted claim find-0013: "Pathogenic CFTR variants are linked to cystic fibrosis". Claim: ClinVar reports 1,728 pathogenic or likely pathogenic CFTR records. The displayed examples include frameshift and …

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
