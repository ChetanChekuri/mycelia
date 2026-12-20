# Mycelia decision dossier

**Goal:** Is there clinical evidence that SLC6A9 is a valid drug target for schizophrenia?

Generated 2026-12-20T04:05:11Z · audit `41f1cb52b87cac5b` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 3 (effective stance — support 1, oppose 1, qualify 0, context 1; raw admitted: support 1, oppose 1, qualify 0)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 3
- **Falsification questions closed:** 0 of 0 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |
| SLC6A9 — schizophrenia | Insufficient | Contested | 0/100 | 0 / 1 / 0 | Insufficient admitted evidence to form a view. |

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0014` **ChEMBL: drugs on SLC6A9 and approval for schizophrenia** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2337
  ChEMBL: 3 drugs with a recorded mechanism on Sodium- and chloride-dependent glycine transporter 1 (CHEMBL2337). None is recorded as approved for an indication matching 'schizophrenia'. BITOPERTIN (CHEMBL1171829): Glycine transporter 1 inhibitor; highest phase 3; for schizophrenia: 3 ORG-25935 (CHEMBL4228124): Glycine transporter 1 inhibitor; highest phase 2; for schizophrenia: 2 PF-03463275 (CHEMBL563251): Glycine transporter 1 inhibitor; highest phase 2; for schizophrenia: 2

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## SLC6A9 — schizophrenia

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Contested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0015` **CONTRADICTS** — **Bitopertin Phase III efficacy**
  The published Phase III report found no superior efficacy over placebo at any tested dose in patients with persistent predominant negative symptoms of schizophrenia. The retrieved abstract summary does not identify NCT01235559 by number, so attribution to that specific trial is limited.
  Source: https://europepmc.org/search?query=TITLE_ABS%3Abitopertin+AND+TITLE_ABS%3Aschizophrenia
- `find-0011` **CONTEXT** — **PF-03463275 phase 2 outcomes are inconclusive**
  NCT01911676 was completed and had posted results. Its primary MCCB outcome lists dose-group scores, but the record provides no effect estimate or published efficacy conclusion, so these results do not establish whether SLC6A9 is a valid schizophrenia target.
  Source: https://clinicaltrials.gov/study/NCT01911676

### Deferred evidence (excluded from score)

- `find-0006` **Clinical development without recorded approval** — The excerpt supports the development phases and lack of recorded approval, but this mainly documents clinical investigation and does not provide efficacy evidence bearing on target validity.  
  ChEMBL records three direct glycine transporter 1 inhibitors for schizophrenia: bitopertin reached phase 3, while ORG-25935 and PF-03463275 reached phase 2. None is recorded as approved for schizophrenia; these records show clinical investigation but do not establish efficacy.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2337
- `find-0009` **Clinical development without approval** — The excerpt supports the development phases and lack of approval, but this is evidence of clinical investigation rather than evidence bearing on target validity or efficacy.  
  ChEMBL records three glycine transporter 1 inhibitors acting on SLC6A9 with schizophrenia development phases: bitopertin reached phase 3, while ORG-25935 and PF-03463275 reached phase 2. This supports clinical investigation of SLC6A9 for schizophrenia, but the result does not establish clinical efficacy, and none is recorded as approved for schizophrenia.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2337

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Resolve 2 deferred claim(s) (find-0006, find-0009) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Open questions

- `q-0001` [seed] Which drugs act directly on SLC6A9, and is any approved for schizophrenia?
- `q-0002` [seed] What phase 2 and phase 3 trials have tested drugs acting on SLC6A9 in schizophrenia, and what were the results?
- `q-0003` [seed] Have any SLC6A9-directed programmes in schizophrenia failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links SLC6A9 to schizophrenia?
- `q-0005` [seed] What safety problems have drugs acting on SLC6A9 shown?
- `q-0007` [chem:job-0001] What efficacy outcomes were reported for bitopertin in schizophrenia trials?
- `q-0010` [chem:job-0003] Did phase 3 trials of bitopertin show efficacy for schizophrenia?
- `q-0012` [clinical:job-0004] Retrieve the published PF-03463275 trial abstract and evaluate the phase 2 outcomes.
- `q-0013` [clinical:job-0004] Check phase 2 trials of bitopertin and ORG-25935 for posted results and outcomes.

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
