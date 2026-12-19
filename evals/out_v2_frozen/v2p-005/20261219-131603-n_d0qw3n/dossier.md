# Mycelia decision dossier

**Goal:** Is there clinical evidence that BACE1 is a valid drug target for Alzheimer disease?

Generated 2026-12-19T19:18:25Z · audit `9e24b5e4842c24ba` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 1 (effective stance — support 0, oppose 1, qualify 0, context 0; raw admitted: support 0, oppose 1, qualify 0)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 0 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| BACE1 — Alzheimer disease | Insufficient | Contested | 0/100 | 0 / 1 / 0 | Insufficient admitted evidence to form a view. |

## BACE1 — Alzheimer disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Contested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0012` **CONTRADICTS** — **Lanabecestat program stopped for futility**
  The large lanabecestat early Alzheimer disease study was terminated after an independent assessment judged it unlikely to meet its primary endpoint, weighing against the BACE1–Alzheimer disease hypothesis.
  Source: https://clinicaltrials.gov/search?cond=Alzheimer+disease&intr=lanabecestat

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Open questions

- `q-0001` [seed] Have any BACE1-targeting drugs been approved for Alzheimer disease, and what do regulatory decisions say about their efficacy and safety?
- `q-0002` [seed] What were the efficacy, cognitive outcomes, and reasons for termination or discontinuation in major Alzheimer disease trials of BACE1 inhibitors such as verubecestat, lanabecestat, and atabecestat?
- `q-0003` [seed] Do human genetic variants that alter BACE1 expression or activity support or contradict a causal role for BACE1 in Alzheimer disease risk or progression?
- `q-0004` [seed] What evidence links BACE1 to Alzheimer disease pathology, and where and when is BACE1 expressed in the human brain and relevant disease cell types?
- `q-0005` [seed] What structural data, binding sites, and selective chemical matter support pharmacological inhibition of BACE1, and how well do inhibitors distinguish BACE1 from related proteases such as BACE2?
- `q-0006` [seed] What on-target safety liabilities have been observed with BACE1 inhibition, including effects on cognition, synaptic function, myelination, or other physiological substrates?
- `q-0010` [clinical:job-0001] Check regulatory decisions for other BACE1 inhibitors and Alzheimer disease trial outcomes.
- `q-0013` [clinical:job-0003] Retrieve posted results for atabecestat Alzheimer disease trials, including cognitive outcomes and discontinuation reasons.
- `q-0014` [literature:job-0004] Do rare human BACE1 loss-of-function or activity-altering variants affect Alzheimer disease risk or progression?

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
