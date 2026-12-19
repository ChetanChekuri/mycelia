# Mycelia decision dossier

**Goal:** Is there clinical evidence that VEGFA is a valid drug target for glioblastoma?

Generated 2026-12-19T19:24:55Z · audit `724ec7b4d1d29109` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 2 (effective stance — support 2, oppose 0, qualify 0, context 0; raw admitted: support 2, oppose 0, qualify 0)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 2 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 0

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| VEGFA — glioblastoma | Hypothesis | Falsification running | 31/100 | 2 / 0 / 0 | Early hypothesis. Gather independent evidence and run a falsification pass. |

## VEGFA — glioblastoma

**Decision:** Early hypothesis. Gather independent evidence and run a falsification pass.

**Readiness:** Hypothesis (31/100) · **Posture:** Falsification running

Rubric: evidence breadth 6 · triangulation 5 · translational 10 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** falsification checks are still open; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0008` **Bevacizumab improved progression-free survival, not overall survival** (Posted trial results, critic 0.99) — https://clinicaltrials.gov/study/NCT00884741
  In a completed phase 3 trial in newly diagnosed glioblastoma, median PFS was 10.7 months with bevacizumab plus temozolomide and radiation versus 7.3 months with placebo plus temozolomide and radiation. Median OS was 15.7 versus 16.1 months. This supports clinical activity on PFS, while the reported OS values do not show an improvement; the result alone does not establish the drug’s target mechanism.
  Verified quote: “Randomized Arm 1: TMZ+RT + Placebo n=309: 7.3 (95% CI 5.6–7.9) vs Randomized Arm 2: TMZ+RT + Bevacizumab n=312: 10.7 (95% CI 10.0–12.2)”
- `find-0010` **Bevacizumab improved progression-free survival in newly diagnosed glioblastoma** (Posted trial results, critic 0.97) — https://clinicaltrials.gov/study/NCT00884741
  In a phase 3 trial, adding bevacizumab to temozolomide and radiotherapy was associated with longer median PFS than placebo (10.7 vs 7.3 months), while median OS was similar (15.7 vs 16.1 months). This is a positive clinical signal consistent with VEGFA targeting, but the returned trial record does not state bevacizumab’s mechanism, so it does not by itself establish target-specific causal attribution.
  Verified quote: “Randomized Arm 1: TMZ+RT + Placebo n=309: 7.3 (95% CI 5.6–7.9) vs Randomized Arm 2: TMZ+RT + Bevacizumab n=312: 10.7 (95% CI 10.0–12.2)”

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Open questions

- `q-0001` [seed] What approved drugs directly inhibit VEGFA or its receptors, and has any been approved specifically for glioblastoma?
- `q-0003` [seed] What human genetic evidence links VEGFA or VEGFA-pathway genes to glioblastoma risk, progression, or treatment response, and what evidence contradicts that link?
- `q-0004` [seed] How do VEGFA expression levels in glioblastoma tumors compare with normal brain tissue, and how are those levels associated with tumor features or patient outcomes?
- `q-0006` [seed] What structural, biochemical, or chemical evidence establishes VEGFA as tractable, and what VEGFA-directed compounds or biologics have demonstrated target engagement?
- `q-0007` [seed] What clinically material safety liabilities or selectivity concerns have been observed with VEGFA inhibition, particularly in patients with glioblastoma?
- `q-0009` [clinical:job-0003] Do posted phase 3 results from other bevacizumab trials in glioblastoma show a consistent PFS benefit or an OS benefit?
- `q-0011` [literature:job-0004] Does a source that explicitly identifies bevacizumab as a VEGFA inhibitor report outcomes from this or another glioblastoma trial?
- `q-0012` [falsification] Try to refute admitted claim find-0008: "Bevacizumab improved progression-free survival, not overall survival". Claim: In a completed phase 3 trial in newly diagnosed glioblastoma, median PFS was 10.7 months with bevaci…
- `q-0013` [falsification] Try to refute admitted claim find-0010: "Bevacizumab improved progression-free survival in newly diagnosed glioblastoma". Claim: In a phase 3 trial, adding bevacizumab to temozolomide and radiotherapy was associated wit…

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
