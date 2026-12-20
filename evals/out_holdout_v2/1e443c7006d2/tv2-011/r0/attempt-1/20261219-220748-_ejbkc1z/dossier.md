# Mycelia decision dossier

**Goal:** Is there clinical evidence that PLA2G2A is a valid drug target for acute coronary syndrome?

Generated 2026-12-20T04:10:28Z · audit `ad25a7848b2f6894` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 2 (effective stance — support 1, oppose 0, qualify 1, context 0; raw admitted: support 1, oppose 0, qualify 1)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 0 of 0 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |
| PLA2G2A — acute coronary syndrome | Insufficient | Qualified | 5/100 | 0 / 0 / 1 | Insufficient admitted evidence to form a view. |

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0015` **ChEMBL: drugs on PLA2G2A and approval for acute coronary syndrome** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL3474
  ChEMBL: 2 drugs with a recorded mechanism on Phospholipase A2, membrane associated (CHEMBL3474). None is recorded as approved for an indication matching 'acute coronary syndrome'. VARESPLADIB METHYL (CHEMBL2105659): Phospholipase A2 group IIA inhibitor; highest phase 3; for acute coronary syndrome: 3 VARESPLADIB (CHEMBL148674): Phospholipase A2 group IIA inhibitor; highest phase 2

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## PLA2G2A — acute coronary syndrome

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (5/100) · **Posture:** Qualified

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 5 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0009` **QUALIFIES** — **Varespladib methyl also inhibits other PLA2 targets**
  ChEMBL lists varespladib methyl as an inhibitor of PLA2 group IIA, group X, and group V, so its phase 3 development cannot be attributed to PLA2G2A alone. No clinical outcome evidence is provided here.
  Source: https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL2105659/

### Deferred evidence (excluded from score)

- `find-0006` **Clinical precedent without outcome evidence** — The excerpt supports clinical development phases, but provides no outcome evidence and does not support the FRANCIS-ACS details.  
  ChEMBL records varespladib methyl, a PLA2G2A inhibitor, at phase 3 for acute coronary syndrome and varespladib at phase 2. A completed phase 2 study (FRANCIS-ACS, NCT00743925) was also found, but the retrieved records do not provide its outcomes or confirm whether results were posted. This establishes clinical testing, not efficacy.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL3474
- `find-0008` **Varespladib methyl reached phase 3 for acute coronary syndrome** — The source supports phase 3 development, but that alone does not provide clinical efficacy evidence or establish PLA2G2A target validity.  
  ChEMBL records varespladib methyl, a PLA2 group IIA inhibitor, at phase 3 for acute coronary syndrome, but records no approved matching indication. This establishes clinical development, not efficacy or target validity.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL3474
- `find-0011` **VISTA-16 stopped for lack of efficacy** — The excerpt supports that VISTA-16 was terminated for lack of efficacy, but it does not establish that A-002 targeted PLA2G2A.  
  The phase 3 VISTA-16 trial of A-002 in acute coronary syndrome was terminated before completion for lack of efficacy. Results were not posted, so the record does not provide outcome details. This is negative clinical precedent for the PLA2G2A-directed programme.  
  Source: https://clinicaltrials.gov/study/NCT01130246
- `find-0013` **Varespladib phase 3 stopped for lack of efficacy** — The excerpt supports the phase 3 trial’s termination for lack of efficacy, but does not support the claim that varespladib also inhibits PLA2 group X and group V.  
  The phase 3 VISTA-16 trial of varespladib (A-002) in acute coronary syndrome was terminated for lack of efficacy. Because varespladib also inhibits PLA2 group X and group V, this weakens the broader PLA2 mechanism case but does not isolate PLA2G2A. No posted outcome or adverse-event results are available here, so this is not evidence of a safety signal.  
  Source: https://clinicaltrials.gov/search?cond=acute+coronary+syndrome&amp;intr=varespladib

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 4 deferred claim(s) (find-0006, find-0008, find-0011, find-0013) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability

## Open questions

- `q-0002` [seed] What phase 2 and phase 3 trials have tested drugs acting on PLA2G2A in acute coronary syndrome, and what were the results?
- `q-0003` [seed] Have any PLA2G2A-directed programmes in acute coronary syndrome failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links PLA2G2A to acute coronary syndrome?
- `q-0005` [seed] What safety problems have drugs acting on PLA2G2A shown?
- `q-0007` [clinical:job-0002] Retrieve posted results and published outcome conclusions for FRANCIS-ACS and any phase 3 varespladib trial in acute coronary syndrome.
- `q-0010` [chem:job-0001] What clinical outcomes were reported for varespladib methyl in acute coronary syndrome, and do they support PLA2G2A inhibition specifically?
- `q-0012` [clinical:job-0003] What outcomes and reasons for stopping were reported for the phase 2 FRANCIS-ACS trial?
- `q-0014` [redteam:job-0004] What did the published VISTA-16 report conclude about efficacy and safety, and can any effects be attributed specifically to PLA2G2A inhibition?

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
