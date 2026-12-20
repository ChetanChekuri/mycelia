# Mycelia decision dossier

**Goal:** Is there clinical evidence that CTLA4 is a valid drug target for melanoma?

Generated 2026-12-20T03:42:07Z · audit `81e8538608f8136f` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 7 (effective stance — support 5, oppose 0, qualify 1, context 1; raw admitted: support 5, oppose 0, qualify 1)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 5
- **Falsification questions closed:** 3 of 4 · **open questions:** 7
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| CTLA4 — melanoma | Hypothesis | Qualified | 52/100 | 4 / 0 / 1 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |

## CTLA4 — melanoma

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (52/100) · **Posture:** Qualified

Rubric: evidence breadth 12 · triangulation 15 · translational 10 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0006` **CTLA4 has an approved melanoma drug** (Other evidence, critic 0.95) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2364164
  ChEMBL lists ipilimumab as a CTLA4 inhibitor, with highest phase 4 and phase 4 approval for melanoma. This supports CTLA4 as a melanoma drug target.
  Verified quote: “IPILIMUMAB (CHEMBL1789844): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 4 (approved); for melanoma: 4 (approved)”
- `find-0007` **Phase 3 ipilimumab improved overall survival** (Posted trial results, critic 0.98) — https://clinicaltrials.gov/study/NCT00094653
  In the completed phase 3 NCT00094653 trial, results were posted. Ipilimumab plus gp100 improved overall survival versus gp100: 9.95 vs 6.44 months; the reported analysis was difference 0.68 (95% CI 0.55 to 0.85, p=0.0004). Ipilimumab monotherapy also improved overall survival versus gp100, with a reported difference of 0.66 (95% CI 0.51 to 0.87, p=0.0026). This clinical efficacy supports CTLA4 as a drug target in melanoma.
  Verified quote: “Ipilimumab Plus gp100 vs gp100: difference 0.68, 95% CI 0.55 to 0.85, p=0.0004”
- `find-0011` **CTLA4 has approved melanoma precedent** (Other evidence, critic 0.99) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2364164
  ChEMBL links ipilimumab to CTLA4 inhibition and records it as approved for melanoma, supporting CTLA4 as a clinically validated target in this disease.
  Verified quote: “IPILIMUMAB (CHEMBL1789844): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 4 (approved); for melanoma: 4 (approved)”
- `find-0018` **Ipilimumab-containing regimen showed a PFS signal** (Posted trial results, critic 0.87) — https://clinicaltrials.gov/study/NCT03033576
  NCT03033576 was a completed phase 2 trial with results posted. Ipilimumab alone had median PFS of 2.7 months and an objective response rate of 9%; nivolumab plus ipilimumab had median PFS of 3.1 months and an objective response rate of 28%. The PFS comparison favored the combination (reported difference 0.63, 90% CI 0.41 to 0.97, p=0.04). This supports clinical precedent for CTLA4-directed treatment in melanoma, though the combination comparison does not isolate ipilimumab's contribution. Grade…
  Verified quote: “difference 0.63, 90% CI 0.41 to 0.97, p=0.04”

### Counter-evidence and qualifications

- `find-0016` **QUALIFIES** — **Ipilimumab underperformed pembrolizumab in advanced melanoma** → challenges `find-0011`
  In a completed phase 3 trial, median PFS was 2.8 months with ipilimumab versus 5.5 months with pembrolizumab Q2W; 12-month OS was 58.2% versus 74.1%. This qualifies CTLA4’s relative clinical efficacy in advanced melanoma, though it does not negate the approved melanoma precedent.
  Source: https://clinicaltrials.gov/study/NCT01866319
- `find-0012` **CONTEXT** — **Botensilimab melanoma study stopped by sponsor decision**
  The phase 2 advanced melanoma study was terminated before completion, with the stated reason “Sponsor decision.” The record codes the stop as for a reason other than efficacy; it does not establish whether the decision was driven by safety or business factors, and this result does not independently verify botensilimab's CTLA4 mechanism.
  Source: https://clinicaltrials.gov/study/NCT05529316

### Deferred evidence (excluded from score)

- `find-0019` **Bevacizumab addition did not significantly improve ipilimumab outcomes** — The trial supports the neutral add-on comparison, but it does not establish whether ipilimumab or CTLA4 targeting is effective for melanoma.  
  NCT01950390 was a completed phase 2 trial with results posted. Overall survival was 20.4 months with ipilimumab and 20.1 months with ipilimumab plus bevacizumab (p=0.383); PFS and response-rate comparisons were also not statistically significant. This is a neutral comparison of an add-on to ipilimumab and does not establish failure of CTLA4 targeting. Adverse-event incidence was 39% with ipilimumab and 58% with the combination; this comparison concerns adding bevacizumab and does not establish …  
  Source: https://clinicaltrials.gov/study/NCT01950390

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 1 deferred claim(s) (find-0019) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0022` **ChEMBL: drugs on CTLA4 and approval for melanoma** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2364164
  ChEMBL: 6 drugs with a recorded mechanism on Cytotoxic T-lymphocyte protein 4 (CHEMBL2364164). Approved for an indication matching 'melanoma': IPILIMUMAB (melanoma). IPILIMUMAB (CHEMBL1789844): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 4 (approved); for melanoma: 4 (approved) TREMELIMUMAB (CHEMBL2108658): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 4 (approved); for melanoma: 3 CADONILIMAB (CHEMBL4594456): Cytotoxic T-lymphocyte protein 4 inhibitor; highest phase 3…

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Unresolved conflicts

- `find-0011` vs `find-0016` (qualifies): **CTLA4 has approved melanoma precedent** ↔ **Ipilimumab underperformed pembrolizumab in advanced melanoma** — In a completed phase 3 trial, median PFS was 2.8 months with ipilimumab versus 5.5 months with pembrolizumab Q2W; 12-month OS was 58.2% versus 74.1%. This qualifies CTLA4’s relative clinical efficacy in advanced melanoma, though it does not negate the approved melanoma precedent.

## Open questions

- `q-0004` [seed] What human genetic or biomarker evidence links CTLA4 to melanoma?
- `q-0005` [seed] What safety problems have drugs acting on CTLA4 shown?
- `q-0013` [clinical:job-0003] Was the botensilimab program's sponsor decision driven by safety, business priorities, or another factor?
- `q-0014` [clinical:job-0003] What published efficacy and safety outcomes are available for CTLA4-directed melanoma programs that stopped or failed?
- `q-0017` [redteam:job-0008] Check posted adverse events and FDA label warnings for ipilimumab to assess whether toxicity further limits CTLA4 targeting in melanoma.
- `q-0020` [clinical:job-0007] Review posted phase 2 results for the other CTLA4-directed melanoma trials in the search results, prioritizing ipilimumab monotherapy studies and trials with interpretable efficacy endpoints.
- `q-0021` [falsification] Try to refute admitted claim find-0018: "Ipilimumab-containing regimen showed a PFS signal". Claim: NCT03033576 was a completed phase 2 trial with results posted. Ipilimumab alone had median PFS of 2.7 months and an obj…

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
