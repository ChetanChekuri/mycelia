# Mycelia decision dossier

**Goal:** Is there clinical evidence that KEAP1 is a valid drug target for diabetic kidney disease?

Generated 2026-12-20T04:17:38Z · audit `0e1b81d7c3b1c44d` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 3 (effective stance — support 1, oppose 0, qualify 2, context 0; raw admitted: support 1, oppose 0, qualify 2)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 0 of 0 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |
| KEAP1 — diabetic kidney disease | Insufficient | Qualified | 5/100 | 0 / 0 / 2 | Insufficient admitted evidence to form a view. |

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0014` **ChEMBL: drugs on KEAP1 and approval for diabetic kidney disease** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2069156
  ChEMBL: 3 drugs with a recorded mechanism on Kelch-like ECH-associated protein 1 (CHEMBL2069156). None is recorded as approved for an indication matching 'diabetic kidney disease'. DIMETHYL FUMARATE (CHEMBL2107333): Kelch-like ECH-associated protein 1 inhibitor; highest phase 4 (approved) DIROXIMEL FUMARATE (CHEMBL3989944): Kelch-like ECH-associated protein 1 inhibitor; highest phase 4 (approved) MONOMETHYL FUMARATE (CHEMBL589586): Kelch-like ECH-associated protein 1 inhibitor; highest phase 4 …

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## KEAP1 — diabetic kidney disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (5/100) · **Posture:** Qualified

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 5 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0007` **QUALIFIES** — **No recorded diabetic kidney disease indication**
  ChEMBL lists dimethyl fumarate, diroximel fumarate, and monomethyl fumarate as KEAP1 inhibitors with phase 4 status, but records no approved indication matching diabetic kidney disease. This does not establish clinical evidence for KEAP1 in that disease.
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2069156
- `find-0008` **QUALIFIES** — **Dimethyl fumarate label does not support a DKD indication**
  The dimethyl fumarate label lists relapsing forms of multiple sclerosis and does not list diabetic kidney disease. It says the mechanism of therapeutic effect is unknown, so the label does not establish clinical validation of KEAP1 for diabetic kidney disease.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=074d2820-6cb4-437a-8f6f-a21cb0a8ee02

### Deferred evidence (excluded from score)

- `find-0010` **Bardoxolone phase 3 stopped over safety concerns** — The excerpt confirms the phase 3 trial stopped over safety concerns, but it does not support the claim’s inference about KEAP1 modulation.  
  A phase 3 bardoxolone methyl study in patients with type 2 diabetes and chronic kidney disease was terminated following an independent data monitoring committee recommendation for safety concerns. This materially weakens the case for viable KEAP1 modulation in diabetic kidney disease, but the search result does not identify the specific safety issue or establish an efficacy outcome.  
  Source: https://clinicaltrials.gov/search?cond=diabetic+nephropathy&amp;intr=bardoxolone+methyl
- `find-0012` **No recorded diabetic kidney disease approval** — The excerpt supports that ChEMBL records no diabetic kidney disease approval, but this is an absence in the database and does not establish clinical evidence about KEAP1 target validity.  
  ChEMBL lists three KEAP1-acting fumarates, but none is recorded as approved for diabetic kidney disease. This does not establish whether any phase 2 or 3 trial of these drugs was conducted or what its outcomes were; the trial searches only checked dimethyl fumarate in phase 2 and returned no matches.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2069156

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 2 deferred claim(s) (find-0010, find-0012) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check ChEMBL mechanisms and potency series for chemical matter

## Open questions

- `q-0002` [seed] What phase 2 and phase 3 trials have tested drugs acting on KEAP1 in diabetic kidney disease, and what were the results?
- `q-0003` [seed] Have any KEAP1-directed programmes in diabetic kidney disease failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links KEAP1 to diabetic kidney disease?
- `q-0005` [seed] What safety problems have drugs acting on KEAP1 shown?
- `q-0006` [clinical:job-0002] Search phase 2 and phase 3 diabetic kidney disease trials for KEAP1-modulating fumarates under broader condition terms.
- `q-0009` [chem:job-0001] Are there clinical trial results for KEAP1-modulating drugs in diabetic kidney disease?
- `q-0011` [redteam:job-0004] What safety findings led to termination of the bardoxolone phase 3 study, and what efficacy results were reported?
- `q-0013` [clinical:job-0003] Search phase 2 and phase 3 trials for each KEAP1-acting fumarate using diabetic kidney disease and related condition terms, then retrieve posted outcomes for matching studies.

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
