# Mycelia decision dossier

**Goal:** Is there clinical evidence that CETP is a valid drug target for atherosclerotic cardiovascular disease?

Generated 2026-12-19T19:35:22Z · audit `ad66396a93cd1594` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 1 (effective stance — support 0, oppose 1, qualify 0, context 0; raw admitted: support 0, oppose 1, qualify 0)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 0 · **open questions:** 7
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| CETP — atherosclerotic cardiovascular disease | Insufficient | Contested | 0/100 | 0 / 1 / 0 | Insufficient admitted evidence to form a view. |

## CETP — atherosclerotic cardiovascular disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Contested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0008` **CONTRADICTS** — **Dalcetrapib development was terminated**
  A phase III study of dalcetrapib in patients with coronary artery disease was terminated because the sponsor ended the clinical development program. This is negative development evidence for CETP in atherosclerotic disease, but the available results do not report its cardiovascular outcome effects or establish the reasons for the other named trials’ outcomes.
  Source: https://clinicaltrials.gov/search?cond=atherosclerotic+cardiovascular+disease&intr=torcetrapib+OR+dalcetrapib+OR+evacetrapib+OR+anacetrapib

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Open questions

- `q-0001` [seed] Have any CETP inhibitors been approved to prevent or treat atherosclerotic cardiovascular disease, and what regulatory decisions support that status?
- `q-0003` [seed] Do human genetic variants that reduce CETP activity or concentration associate with lower atherosclerotic cardiovascular disease risk or fewer cardiovascular events, and are there findings that contradict this relations…
- `q-0004` [seed] What evidence links CETP activity or expression to atherosclerotic cardiovascular disease in humans, and in which tissues or cell types is CETP expressed?
- `q-0005` [seed] What structural evidence, binding sites, and characterized chemical matter show that CETP can be selectively inhibited, and what pharmacological properties distinguish the clinical inhibitors?
- `q-0006` [seed] What material safety or selectivity liabilities were observed with CETP inhibitors, including torcetrapib-associated blood pressure and aldosterone effects and any drug-specific adverse outcomes?
- `q-0007` [target:job-0002] Retrieve the abstracts or full results for the CETP genetic studies identified in PubMed and assess whether CETP-lowering variants associate with cardiovascular outcomes, including contradictory results.
- `q-0009` [clinical:job-0001] What were the primary cardiovascular outcome results and stopping reasons in ILLUMINATE, dal-OUTCOMES, ACCELERATE, and REVEAL?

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
