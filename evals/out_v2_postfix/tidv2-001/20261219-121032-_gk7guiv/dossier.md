# Mycelia decision dossier

**Goal:** Is there clinical evidence that IL12B is a valid drug target for Crohn disease?

Generated 2026-12-19T18:12:55Z · audit `750af8771d2e0096` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 2 (effective stance — support 2, oppose 0, qualify 0, context 0; raw admitted: support 2, oppose 0, qualify 0)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 1 of 2 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 0

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| IL12B — Crohn disease | Hypothesis | Falsification running | 52/100 | 2 / 0 / 0 | Early hypothesis. Gather independent evidence and run a falsification pass. |

## IL12B — Crohn disease

**Decision:** Early hypothesis. Gather independent evidence and run a falsification pass.

**Readiness:** Hypothesis (52/100) · **Posture:** Falsification running

Rubric: evidence breadth 12 · triangulation 15 · translational 15 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** falsification checks are still open; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0009` **Approved p40 inhibitor for Crohn disease** (FDA label & warnings, critic 0.96) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=052a3fb2-21c3-4c4e-a01e-afdd1accd1cd
  The ustekinumab-aekn label indicates treatment of adults with moderately to severely active Crohn disease and says the antibody binds the p40 subunit shared by IL-12 and IL-23. This supports IL12B as a clinically actionable target; the label excerpt does not provide efficacy or safety outcome data.
  Verified quote: “bind with specificity to the p40 protein subunit used by both the IL-12 and IL-23 cytokines”
- `find-0013` **Phase 2 ustekinumab response in Crohn disease** (Posted trial results, critic 0.90) — https://clinicaltrials.gov/study/NCT00771667
  The completed phase 2 study NCT00771667 reported clinical response at week 6 in 48 of 131 participants receiving ustekinumab 1 mg/kg versus 31 of 132 receiving placebo. This supports clinical efficacy of the IL12B/p40 inhibitor in Crohn disease; the supplied results excerpt does not include confidence intervals.
  Verified quote: “Placebo (IP) n=132: 31 vs Ustekinumab 1 mg/kg (IP) n=131: 48”

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Open questions

- `q-0003` [seed] What human genetic variants in or near IL12B are associated with Crohn disease risk or protection, and what do their effect sizes and directions imply about the target?
- `q-0004` [seed] What evidence links IL12B expression or p40 pathway activity to Crohn disease in affected human intestinal tissue, and how does it compare with healthy tissue?
- `q-0005` [seed] What structural data and selective chemical or biologic agents are available for IL12B or p40, and what do they show about target tractability and mechanism?
- `q-0006` [seed] What safety liabilities have been observed with IL12B or p40 inhibition, including serious infections, malignancy, or effects attributable to blocking IL-12 versus IL-23?
- `q-0007` [seed] How does IL12B inhibition affect IL-12 and IL-23 signaling relative to selective inhibition of IL12A, IL23A, or their receptors, and what evidence indicates clinically relevant selectivity or pathway risks?
- `q-0008` [clinical:job-0002] Can the ClinicalTrials.gov search and results tools be made available to identify and assess phase 2 or 3 IL12B inhibition trials in Crohn disease?
- `q-0011` [clinical:job-0001] What were the comparative adverse-event rates and specific serious events in the ustekinumab Crohn disease trials?
- `q-0014` [clinical:job-0003] Review posted results for the completed phase 2 ustekinumab studies NCT00265122 and NCT02877134, and establish whether the terminated combination study NCT04978493 posted outcomes.
- `q-0015` [falsification] Try to refute admitted claim find-0013: "Phase 2 ustekinumab response in Crohn disease". Claim: The completed phase 2 study NCT00771667 reported clinical response at week 6 in 48 of 131 participants receiving ustekinuma…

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
