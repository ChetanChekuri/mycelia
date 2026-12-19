# Mycelia decision dossier

**Goal:** Is there clinical evidence that FGFR2 is a valid drug target for cholangiocarcinoma?

Generated 2026-12-19T22:43:20Z · audit `4880f4d412af8d99` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 2 (effective stance — support 2, oppose 0, qualify 0, context 0; raw admitted: support 2, oppose 0, qualify 0)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 2 of 2 · **open questions:** 10
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 0

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| FGFR2 — cholangiocarcinoma | Hypothesis | Falsification passed | 72/100 | 2 / 0 / 0 | Early hypothesis. Gather independent evidence and run a falsification pass. |

## FGFR2 — cholangiocarcinoma

**Decision:** Early hypothesis. Gather independent evidence and run a falsification pass.

**Readiness:** Hypothesis (72/100) · **Posture:** Falsification passed

Rubric: evidence breadth 12 · triangulation 15 · translational 15 · falsification 20 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0007` **Pemigatinib supports FGFR2 in biomarker-defined cholangiocarcinoma** (FDA label & warnings, critic 0.99) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9e1f2222-1d89-4e63-989c-ccebe2ab1eb4
  The label indicates pemigatinib for adults with previously treated, unresectable locally advanced or metastatic cholangiocarcinoma whose tumors have an FGFR2 fusion or other rearrangement detected by an FDA-approved test. It is an accelerated approval. The label also says pemigatinib targets FGFR1, 2 and 3 with IC50 values below 2 nM.
  Verified quote: “with a fibroblast growth factor receptor 2 (FGFR2) fusion or other rearrangement as detected by an FDA-approved test”
- `find-0009` **Pemigatinib showed clinical benefit** (Posted trial results, critic 0.84) — https://clinicaltrials.gov/study/NCT03656536
  In the phase 3 trial, pemigatinib improved median PFS versus gemcitabine/cisplatin (8.34 vs 6.80 months; difference 0.58, 95% CI 0.39 to 0.87, p=0.0078) and ORR (47.0% vs 15.5%; p&lt;0.0001). This supports clinical activity in cholangiocarcinoma; the posted result excerpt does not specify the alteration eligibility criteria.
  Verified quote: “difference 0.58, 95% CI 0.39 to 0.87, p=0.0078”

### Deferred evidence (excluded from score)

- `find-0011` **Phase 3 termination was not reported as an efficacy failure** — The excerpt supports that the study stopped for lack of enrollment after a change in standard of care, but it does not show the posted outcomes needed to support the claim that they demonstrated benefit.  
  The phase 3 pemigatinib study was terminated because of lack of enrollment following a change in standard of care. The posted outcomes show benefit, so this termination reason does not establish lack of efficacy.  
  Source: https://clinicaltrials.gov/search?cond=cholangiocarcinoma&amp;intr=FGFR2+inhibitor

### What would change our mind / next checks

- Resolve 1 deferred claim(s) (find-0011) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Open questions

- `q-0003` [seed] What human genetic evidence links FGFR2 alterations, especially gene fusions, to cholangiocarcinoma incidence, progression, or treatment response?
- `q-0004` [seed] How strongly is FGFR2 associated with cholangiocarcinoma, and in which tumor subtypes or patient groups is FGFR2 expressed or activated?
- `q-0005` [seed] What structural evidence and drug-like chemical matter support selective inhibition of FGFR2, including its fusion forms, in cholangiocarcinoma?
- `q-0006` [seed] What clinically observed safety liabilities or off-target effects of FGFR2 inhibitors could limit their use in cholangiocarcinoma?
- `q-0008` [clinical:job-0001] What clinical outcome and safety results support pemigatinib’s accelerated approval in FGFR2-rearranged cholangiocarcinoma?
- `q-0012` [clinical:job-0002] What are the full response and safety outcomes from the phase 2 study in patients with FGFR2 fusions or rearrangements?
- `q-0013` [clinical:job-0002] What clinical evidence is available for other FGFR2-directed therapies in alteration-selected cholangiocarcinoma?
- `q-0017` [literature:job-0004] What response and survival outcomes were reported for patients with FGFR2 fusions or rearrangements?
- `q-0018` [literature:job-0004] Is there human genetic evidence that FGFR2 fusions affect cholangiocarcinoma incidence or progression?
- `q-0021` [clinical:job-0003] Retrieve the complete FIGHT-202 adverse-event results and assess dose-limiting toxicities and discontinuations.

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
