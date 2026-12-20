# Mycelia decision dossier

**Goal:** Is there clinical evidence that IL13 is a valid drug target for asthma?

Generated 2026-12-20T04:41:02Z · audit `58a65b6bea3181fc` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 5 (effective stance — support 1, oppose 4, qualify 0, context 0; raw admitted: support 1, oppose 4, qualify 0)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 4
- **Falsification questions closed:** 0 of 0 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 4

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |
| IL13 — asthma | Insufficient | Contested | 0/100 | 0 / 4 / 0 | Insufficient admitted evidence to form a view. |

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0015` **ChEMBL: drugs on IL13 and approval for asthma** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL3580486
  ChEMBL: 7 drugs with a recorded mechanism on Interleukin-13 (CHEMBL3580486). None is recorded as approved for an indication matching 'asthma'. LEBRIKIZUMAB (CHEMBL1743035): Interleukin-13 inhibitor; highest phase 4 (approved); for asthma: 3 TRALOKINUMAB (CHEMBL1743081): Interleukin-13 inhibitor; highest phase 4 (approved); for asthma: 3 ANRUKINZUMAB (CHEMBL1742985): Interleukin-13 inhibitor; highest phase 2; for asthma: 2 QAX-576 (CHEMBL2109465): Interleukin-13 inhibitor; highest phase 2; for a…

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## IL13 — asthma

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Contested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0006` **CONTRADICTS** — **Lebrikizumab asthma development was discontinued in a phase 2 trial**
  A phase 2 lebrikizumab trial in severe, oral corticosteroid dependent asthma was terminated after the sponsor decided to discontinue asthma development; results were posted. The listing does not give the trial’s outcome values or establish that lack of efficacy caused the decision, so this is a negative development signal rather than a demonstrated efficacy failure.
  Source: https://clinicaltrials.gov/search?cond=asthma&intr=lebrikizumab
- `find-0007` **CONTRADICTS** — **Lebrikizumab asthma development was discontinued in a phase 3 trial**
  A phase 3 trial in adolescents with uncontrolled asthma was terminated after the sponsor decided to discontinue lebrikizumab development for asthma; results were posted. The listing does not report outcome values or say the termination was due to lack of efficacy, so it is a negative development signal, not proof of an efficacy failure.
  Source: https://clinicaltrials.gov/search?cond=asthma&intr=lebrikizumab
- `find-0013` **CONTRADICTS** — **Lebrikizumab asthma development was discontinued**
  The phase 3 adolescent asthma trial NCT01875003 was terminated, with results posted. The record says the sponsor discontinued lebrikizumab development for asthma; the supplied result does not include efficacy outcomes, so this does not establish that the trial failed on efficacy.
  Source: https://clinicaltrials.gov/study/NCT01875003
- `find-0016` **CONTRADICTS** — **Inconsistent phase 3 efficacy**
  In the replicate LAVOLTA phase 3 trials, lebrikizumab did not consistently reduce asthma exacerbations in biomarker-high patients, despite evidence that it blocked IL-13. This supports an efficacy-based reason to discontinue development; the retrieved excerpt does not report the safety results or state the sponsor’s discontinuation rationale.
  Source: https://europepmc.org/search?query=TITLE_ABS%3Alebrikizumab+AND+TITLE_ABS%3Aasthma

### Deferred evidence (excluded from score)

- `find-0009` **IL13 has clinical development in asthma, but no recorded asthma approval** — The excerpt supports asthma development phases and no recorded asthma approval, but the claim mainly reports development status and does not provide clinical outcomes bearing on IL13 target validity.  
  ChEMBL lists IL13 inhibitors lebrikizumab and tralokinumab at phase 4 and cendakimab at phase 3; asthma is recorded for these drugs at phases 3, 3, and 1, respectively. However, ChEMBL reports no approval matching asthma, so these records show clinical development rather than establishing efficacy or approval for asthma.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL3580486
- `find-0011` **IL13 has clinical development in asthma, without a recorded asthma approval** — The excerpt supports asthma clinical development and no recorded asthma approval, but trial records alone do not establish clinical efficacy or target validity.  
  ChEMBL identifies lebrikizumab and tralokinumab as IL13 inhibitors with phase 4 annotations and asthma phase 3 records, but reports no approved indication matching asthma. This supports clinical investigation of IL13 in asthma, while the available evidence does not establish an asthma approval or clinical efficacy.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL3580486

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Resolve 2 deferred claim(s) (find-0009, find-0011) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Open questions

- `q-0001` [seed] Which drugs act directly on IL13, and is any approved for asthma?
- `q-0003` [seed] Have any IL13-directed programmes in asthma failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links IL13 to asthma?
- `q-0005` [seed] What safety problems have drugs acting on IL13 shown?
- `q-0008` [clinical:job-0002] What outcome measures and results were posted for the completed and terminated lebrikizumab phase 2 and phase 3 asthma trials?
- `q-0012` [chem:job-0003] Did published asthma trial results for IL13 inhibitors show clinical benefit?
- `q-0014` [clinical:job-0004] What efficacy outcomes were reported in the posted phase 3 lebrikizumab asthma trial results?
- `q-0017` [clinical:job-0005] What safety findings did the sponsor cite when discontinuing lebrikizumab asthma development?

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
