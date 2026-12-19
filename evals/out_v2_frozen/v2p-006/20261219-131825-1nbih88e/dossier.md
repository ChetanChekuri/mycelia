# Mycelia decision dossier

**Goal:** Is there clinical evidence that PLA2G7 is a valid drug target for stable coronary heart disease?

Generated 2026-12-19T19:20:19Z · audit `06c035fbf9617f6a` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 3 (effective stance — support 1, oppose 0, qualify 2, context 0; raw admitted: support 1, oppose 0, qualify 2)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 1 of 1 · **open questions:** 6
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| PLA2G7 — stable coronary heart disease | Hypothesis | Qualified | 36/100 | 1 / 0 / 2 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |

## PLA2G7 — stable coronary heart disease

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (36/100) · **Posture:** Qualified

Rubric: evidence breadth 6 · triangulation 5 · translational 10 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0009` **Darapladib showed numerically fewer coronary events** (Posted trial results, critic 0.96) — https://clinicaltrials.gov/study/NCT00799903
  In a completed phase 3 coronary artery disease trial, first major coronary events were reported in 737 participants receiving darapladib and 814 receiving placebo. This is a positive numerical signal, but the retrieved summary does not provide confidence intervals or establish statistical significance, stable coronary heart disease specifically, or regulatory approval to reduce cardiovascular risk.
  Verified quote: “Placebo n=7904: 814 vs Darapladib n=7924: 737”

### Counter-evidence and qualifications

- `find-0007` **QUALIFIES** — **Darapladib in stable coronary heart disease**
  In this completed phase 3 trial, the primary composite of major adverse cardiovascular events occurred in 819 placebo participants and 769 darapladib participants. Cardiovascular deaths were 373 versus 359, respectively. These posted counts are numerically lower with darapladib, but the result provided here has no effect estimate or confidence interval, so it does not establish a treatment benefit or validate PLA2G7 for stable coronary heart disease.
  Source: https://clinicaltrials.gov/study/NCT00799903
- `find-0012` **QUALIFIES** — **STABILITY outcomes are descriptive only**
  In the stable coronary disease trial, the primary composite occurred in 819 placebo participants and 769 darapladib participants; cardiovascular death occurred in 373 and 359, respectively. These posted counts numerically favor darapladib, but the result does not provide hazard ratios, confidence intervals, or statistical tests, so they cannot establish whether the differences were significant or support a conclusive efficacy claim for PLA2G7.
  Source: https://clinicaltrials.gov/study/NCT00799903

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Unresolved conflicts

- `find-0009` vs `find-0007` (qualifies): **Darapladib showed numerically fewer coronary events** ↔ **Darapladib in stable coronary heart disease** — In this completed phase 3 trial, the primary composite of major adverse cardiovascular events occurred in 819 placebo participants and 769 darapladib participants. Cardiovascular deaths were 373 versus 359, respectively. These posted counts are numerically lower with darapladib, but the result provided here has no effect estimate or confidence interval, so it does not establish a treatment benefi…
- `find-0009` vs `find-0012` (qualifies): **Darapladib showed numerically fewer coronary events** ↔ **STABILITY outcomes are descriptive only** — In the stable coronary disease trial, the primary composite occurred in 819 placebo participants and 769 darapladib participants; cardiovascular death occurred in 373 and 359, respectively. These posted counts numerically favor darapladib, but the result does not provide hazard ratios, confidence intervals, or statistical tests, so they cannot establish whether the differences were significant or…

## Open questions

- `q-0003` [seed] Do human genetic variants that reduce PLA2G7 activity or expression associate with coronary artery disease risk or outcomes, and do those associations support or contradict inhibiting PLA2G7?
- `q-0004` [seed] What evidence links PLA2G7 activity or lipoprotein-associated phospholipase A2 levels to stable coronary heart disease, and where is PLA2G7 expressed in relevant human tissues or lesions?
- `q-0005` [seed] What structural data, validated assays, and selective chemical inhibitors are available for PLA2G7, and what do they show about its pharmacological tractability?
- `q-0006` [seed] What safety findings or on-target liabilities have emerged from human PLA2G7 inhibition, including effects on infection, inflammation, liver function, or other lipid pathways?
- `q-0010` [clinical:job-0001] Was darapladib approved to reduce cardiovascular risk, and what were the full trial estimates and statistical results?
- `q-0013` [clinical:job-0004] Retrieve the STABILITY publication or full outcome statistics for hazard ratios, confidence intervals, and p-values for the primary endpoint and cardiovascular mortality.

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
