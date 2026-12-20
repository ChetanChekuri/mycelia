# Mycelia decision dossier

**Goal:** Is there clinical evidence that LPA is a valid drug target for atherosclerotic cardiovascular disease?

Generated 2026-12-20T04:35:27Z · audit `900b39b18d01ac67` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 3 (effective stance — support 1, oppose 1, qualify 1, context 0; raw admitted: support 1, oppose 1, qualify 1)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 5
- **Falsification questions closed:** 1 of 1 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| LPA — atherosclerotic cardiovascular disease | Hypothesis | Contested | 31/100 | 1 / 1 / 1 | Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed. |

## LPA — atherosclerotic cardiovascular disease

**Decision:** Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed.

**Readiness:** Hypothesis (31/100) · **Posture:** Contested

Rubric: evidence breadth 6 · triangulation 5 · translational 10 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0010` **Olpasiran lowers Lp(a) in Phase 2** (Posted trial results, critic 0.91) — https://clinicaltrials.gov/study/NCT04270760
  NCT04270760 had posted Phase 2 results. Olpasiran reduced Lp(a) versus placebo at Week 36, with reported differences from -70.51 to -101.13 percentage points across dose groups (all p&lt;0.001). This supports LPA target engagement, but the reported endpoint is a biomarker; these results do not establish fewer cardiovascular events.
  Verified quote: “difference -101.13, 95% CI -105.79 to -96.47, p=&lt;0.001”

### Counter-evidence and qualifications

- `find-0015` **CONTRADICTS** — **Lp(a)HORIZON cardiovascular outcome**
  The reported conclusion says pelacarsen lowered lipoprotein(a) by 78% but did not further reduce cardiovascular events in patients with atherosclerotic cardiovascular disease.
  Source: https://europepmc.org/search?query=TITLE_ABS%3A%22Lp%28a%29HORIZON%22+AND+TITLE_ABS%3Apelacarsen
- `find-0008` **QUALIFIES** — **Pelacarsen follow-on studies terminated after HORIZON**
  ClinicalTrials.gov lists the phase 3 pelacarsen study combining TQJ230 with background inclisiran (NCT06813911) and a pelacarsen rollover extension (NCT06875973) as terminated by the sponsor following the outcome of Lp(a)HORIZON (NCT04023552). This qualifies the target hypothesis through programme attrition, but the provided results do not give the HORIZON outcome or establish why the sponsor stopped these studies.
  Source: https://clinicaltrials.gov/search?cond=atherosclerotic+cardiovascular+disease&intr=pelacarsen+OR+AKCEA-APO%28a%29-LRx

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Unresolved conflicts

- `find-0010` vs `find-0008` (qualifies): **Olpasiran lowers Lp(a) in Phase 2** ↔ **Pelacarsen follow-on studies terminated after HORIZON** — ClinicalTrials.gov lists the phase 3 pelacarsen study combining TQJ230 with background inclisiran (NCT06813911) and a pelacarsen rollover extension (NCT06875973) as terminated by the sponsor following the outcome of Lp(a)HORIZON (NCT04023552). This qualifies the target hypothesis through programme attrition, but the provided results do not give the HORIZON outcome or establish why the sponsor sto…
- `find-0010` vs `find-0015` (opposes): **Olpasiran lowers Lp(a) in Phase 2** ↔ **Lp(a)HORIZON cardiovascular outcome** — The reported conclusion says pelacarsen lowered lipoprotein(a) by 78% but did not further reduce cardiovascular events in patients with atherosclerotic cardiovascular disease.

## Open questions

- `q-0001` [seed] Which drugs act directly on LPA, and is any approved for atherosclerotic cardiovascular disease?
- `q-0002` [seed] What phase 2 and phase 3 trials have tested drugs acting on LPA in atherosclerotic cardiovascular disease, and what were the results?
- `q-0004` [seed] What human genetic or biomarker evidence links LPA to atherosclerotic cardiovascular disease?
- `q-0005` [seed] What safety problems have drugs acting on LPA shown?
- `q-0006` [chem:job-0002] Can a follow-up identify ChEMBL mechanisms and disease indications for drugs that lower circulating lipoprotein(a), acting on the LPA gene product or its production pathway?
- `q-0009` [redteam:job-0004] What were the published Lp(a)HORIZON outcomes, and did they explain the sponsor's termination of the pelacarsen follow-on studies?
- `q-0011` [clinical:job-0003] Retrieve posted Phase 2 outcomes for LY3473329 and SLN360, then search Phase 3 trials for all three drugs.
- `q-0013` [clinical:job-0006] Retrieve the published Lp(a)HORIZON outcomes and the stated reasons for termination of pelacarsen follow-on studies.
- `q-0014` [chem:job-0005] Check pelacarsen’s clinical trial results and FDA label to establish its atherosclerotic cardiovascular disease indication and approval status.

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
