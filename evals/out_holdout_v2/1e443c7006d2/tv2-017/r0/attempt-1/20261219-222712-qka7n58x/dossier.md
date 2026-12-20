# Mycelia decision dossier

**Goal:** Is there clinical evidence that NR1H4 is a valid drug target for non-alcoholic steatohepatitis?

Generated 2026-12-20T04:31:28Z · audit `aea3322931ddca1c` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 4 (effective stance — support 2, oppose 0, qualify 2, context 0; raw admitted: support 2, oppose 0, qualify 2)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 3
- **Falsification questions closed:** 1 of 1 · **open questions:** 11
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| NR1H4 — non-alcoholic steatohepatitis | Hypothesis | Qualified | 36/100 | 1 / 0 / 2 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |

## NR1H4 — non-alcoholic steatohepatitis

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (36/100) · **Posture:** Qualified

Rubric: evidence breadth 6 · triangulation 5 · translational 10 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0009` **NCT02548351 phase 3 posted outcomes** (Posted trial results, critic 0.84) — https://clinicaltrials.gov/study/NCT02548351
  The terminated phase 3 trial posted results. On the primary clinical outcome composite, OCA 10 mg versus placebo had a difference of 0.814 (95% CI 0.635–1.043; p=0.1028), while OCA 25 mg had a difference of 0.772 (95% CI 0.600–0.994; p=0.0444). Secondary fibrosis improvement was 17.1% and 19.5% for OCA 10 mg and 25 mg versus 10.0% for placebo (both p&lt;0.0001). These results support NR1H4 as a target, with the primary endpoint signal limited to the 25 mg comparison and the trial record reporting …
  Verified quote: “OCA 25 mg vs Placebo: difference 0.772, 95% CI 0.600 to 0.994, p=0.0444”

### Counter-evidence and qualifications

- `find-0012` **QUALIFIES** — **Obeticholic acid faced an FDA regulatory setback**
  The phase 3 obeticholic acid NASH trial was terminated after the FDA issued a complete response letter to Intercept’s NDA. The result does not give the reason for the CRL, so it is a drug-specific regulatory concern and does not establish a target-related problem.
  Source: https://clinicaltrials.gov/search?cond=non-alcoholic+steatohepatitis&intr=obeticholic+acid
- `find-0016` **QUALIFIES** — **Primary clinical outcome was not significant at the lower dose** → challenges `find-0009`
  In the terminated phase 3 trial, OCA 10 mg did not significantly improve the primary clinical outcome composite versus placebo (difference 0.814, 95% CI 0.635–1.043; p=0.1028). OCA 25 mg had a borderline significant result (difference 0.772, 95% CI 0.600–0.994; p=0.0444), while secondary fibrosis outcomes favored both doses. This qualifies the clinical efficacy claim because the primary outcome was not significant at one dose and the result at the other was modest.
  Source: https://clinicaltrials.gov/study/NCT02548351

### Deferred evidence (excluded from score)

- `find-0007` **NR1H4 has clinical development evidence in NASH** — The excerpt supports FXR agonists entering clinical development for NASH, but this is development-status evidence and does not establish efficacy or otherwise materially validate the target.  
  ChEMBL identifies obeticholic acid as an FXR agonist at phase 4 and cilofexor as an FXR agonist at phase 3, with both associated with non-alcoholic steatohepatitis. This supports clinical pursuit of NR1H4, but does not establish efficacy; ChEMBL records no drug as approved for this indication.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2047
- `find-0013` **Posted trial data do not establish a safety signal** — The excerpt supports that the event-term counts do not establish a safety conclusion, but this absence of a conclusion does not materially bear on target validity.  
  The posted results list adverse-event terms but provide no event details in this summary, and identify the counts as event-term counts rather than incidence. They do not support a target-related safety conclusion.  
  Source: https://clinicaltrials.gov/study/NCT03439254

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 2 deferred claim(s) (find-0007, find-0013) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0019` **ChEMBL: drugs on NR1H4 and approval for non-alcoholic steatohepatitis** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2047
  ChEMBL: 9 drugs with a recorded mechanism on Bile acid receptor (CHEMBL2047). None is recorded as approved for an indication matching 'non-alcoholic steatohepatitis'. OBETICHOLIC ACID (CHEMBL566315): Bile acid receptor FXR agonist; highest phase 4 (approved); for non-alcoholic steatohepatitis: 3 CILOFEXOR (CHEMBL4297613): Bile acid receptor FXR agonist; highest phase 3; for non-alcoholic steatohepatitis: 2 TERN-101 (CHEMBL3746388): Bile acid receptor FXR agonist; highest phase 2; for non-alcoho…

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Unresolved conflicts

- `find-0009` vs `find-0016` (qualifies): **NCT02548351 phase 3 posted outcomes** ↔ **Primary clinical outcome was not significant at the lower dose** — In the terminated phase 3 trial, OCA 10 mg did not significantly improve the primary clinical outcome composite versus placebo (difference 0.814, 95% CI 0.635–1.043; p=0.1028). OCA 25 mg had a borderline significant result (difference 0.772, 95% CI 0.600–0.994; p=0.0444), while secondary fibrosis outcomes favored both doses. This qualifies the clinical efficacy claim because the primary outcome w…

## Open questions

- `q-0001` [seed] Which drugs act directly on NR1H4, and is any approved for non-alcoholic steatohepatitis?
- `q-0002` [seed] What phase 2 and phase 3 trials have tested drugs acting on NR1H4 in non-alcoholic steatohepatitis, and what were the results?
- `q-0003` [seed] Have any NR1H4-directed programmes in non-alcoholic steatohepatitis failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links NR1H4 to non-alcoholic steatohepatitis?
- `q-0008` [chem:job-0001] Do clinical trial results show efficacy or safety limitations for obeticholic acid or cilofexor in NASH?
- `q-0010` [clinical:job-0003] Retrieve posted phase 2 obeticholic acid trial outcomes, including endpoint results and posting status.
- `q-0011` [clinical:job-0003] Retrieve NCT03439254 posted outcomes and assess its primary endpoint and results.
- `q-0014` [literature:job-0004] What reason did the FDA give for the obeticholic acid complete response letter, and were safety concerns implicated?
- `q-0017` [redteam:job-0006] What reason did the sponsor give for terminating NCT02548351, and did regulators identify concerns about clinical benefit or safety?
- `q-0018` [clinical:job-0005] What reason did FDA give in its complete response letter for obeticholic acid in NASH, and did it cite safety concerns?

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
