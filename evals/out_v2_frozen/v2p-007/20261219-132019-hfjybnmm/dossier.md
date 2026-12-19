# Mycelia decision dossier

**Goal:** Is there clinical evidence that CETP is a valid drug target for atherosclerotic cardiovascular disease?

Generated 2026-12-19T19:22:37Z · audit `a7c933a034a3b733` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 3 (effective stance — support 1, oppose 2, qualify 0, context 0; raw admitted: support 1, oppose 2, qualify 0)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 3
- **Falsification questions closed:** 1 of 1 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| CETP — atherosclerotic cardiovascular disease | Hypothesis | Contested | 31/100 | 1 / 2 / 0 | Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed. |

## CETP — atherosclerotic cardiovascular disease

**Decision:** Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed.

**Readiness:** Hypothesis (31/100) · **Posture:** Contested

Rubric: evidence breadth 6 · triangulation 5 · translational 10 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0010` **REVEAL showed fewer major coronary events with anacetrapib** (Posted trial results, critic 0.95) — https://clinicaltrials.gov/study/NCT01252953
  In REVEAL, major coronary events occurred in 1,640 of 15,225 participants receiving anacetrapib and 1,803 of 15,224 receiving placebo; major atherosclerotic events were 1,383 vs 1,483, and major vascular events were 2,068 vs 2,214. The record lists 25 serious and 16 other adverse event terms over a median 4.1-year follow-up, but these are event-term counts, not incidence, and the supplied results do not give individual safety-term counts. This is clinical evidence supporting CETP as a target in…
  Verified quote: “Anacetrapib n=15225: 1640 vs Placebo Anacetrapib n=15224: 1803”

### Counter-evidence and qualifications

- `find-0008` **CONTRADICTS** — **Dalcetrapib development terminated**
  A phase 3 dalcetrapib study in coronary artery disease was terminated; the listing gives the sponsor’s reason as termination of the clinical development program. It reports no primary cardiovascular outcome values, so this supports an opposing signal from the development failure but does not establish the outcome-trial effect.
  Source: https://clinicaltrials.gov/search?cond=atherosclerotic+cardiovascular+disease&intr=dalcetrapib
- `find-0013` **CONTRADICTS** — **A large CETP inhibitor outcomes trial was terminated** → challenges `find-0010`
  The phase 3 torcetrapib/atorvastatin cardiovascular events study in patients with heart disease was terminated; it enrolled 15,067 participants. The listing does not state why it was terminated or provide outcomes, so this is counterevidence to the CETP inhibitor class but does not establish that the mechanism or anacetrapib failed.
  Source: https://clinicaltrials.gov/search?cond=coronary+heart+disease&intr=torcetrapib+OR+dalcetrapib+OR+evacetrapib

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Unresolved conflicts

- `find-0010` vs `find-0013` (opposes): **REVEAL showed fewer major coronary events with anacetrapib** ↔ **A large CETP inhibitor outcomes trial was terminated** — The phase 3 torcetrapib/atorvastatin cardiovascular events study in patients with heart disease was terminated; it enrolled 15,067 participants. The listing does not state why it was terminated or provide outcomes, so this is counterevidence to the CETP inhibitor class but does not establish that the mechanism or anacetrapib failed.

## Open questions

- `q-0001` [seed] Which CETP inhibitors have been approved or tested in clinical trials for atherosclerotic cardiovascular disease, and what cardiovascular outcomes did those trials report?
- `q-0004` [seed] What human genetic evidence links CETP variants or CETP activity to atherosclerotic cardiovascular disease risk, and how does it compare with the effects of CETP inhibitors?
- `q-0005` [seed] How strongly is CETP associated with atherosclerotic cardiovascular disease in human target-disease datasets, and where is CETP expressed in relevant tissues?
- `q-0006` [seed] What structural, biochemical, and medicinal-chemistry evidence supports selective pharmacological inhibition of CETP, and what potency and selectivity have clinical CETP inhibitors achieved?
- `q-0007` [seed] What material safety liabilities have been observed with CETP inhibitors, including torcetrapib-related blood-pressure and aldosterone effects and any adverse lipid or noncardiovascular outcomes?
- `q-0009` [clinical:job-0001] Retrieve posted primary cardiovascular outcome results and reported failure reasons for the torcetrapib, dalcetrapib, and evacetrapib outcome trials.
- `q-0011` [clinical:job-0002] What were the detailed serious adverse-event terms and rates in REVEAL, and how did they compare between groups?
- `q-0014` [redteam:job-0003] What were the reason for termination and clinical outcomes in the torcetrapib cardiovascular events trial?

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
