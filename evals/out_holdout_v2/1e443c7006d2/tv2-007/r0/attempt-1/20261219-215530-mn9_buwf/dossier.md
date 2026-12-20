# Mycelia decision dossier

**Goal:** Is there clinical evidence that THRB is a valid drug target for metabolic dysfunction-associated steatohepatitis (MASH/NASH)?

Generated 2026-12-20T03:59:31Z · audit `700203407d65bf58` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 3 · **admitted claims:** 8 (effective stance — support 4, oppose 0, qualify 4, context 0; raw admitted: support 4, oppose 0, qualify 4)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 4
- **Falsification questions closed:** 3 of 3 · **open questions:** 8
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 4

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| THRB — MASH/NASH | Corroborated | Qualified | 58/100 | 3 / 0 / 4 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |
| THRB — MASH | Insufficient | Qualified | 5/100 | 0 / 0 / 1 | Insufficient admitted evidence to form a view. |

## THRB — MASH/NASH

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Corroborated (58/100) · **Posture:** Qualified

Rubric: evidence breadth 18 · triangulation 15 · translational 10 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent source domains

### Supporting case

- `find-0008` **THRB agonist resmetirom has an approved liver disease indication** (Other evidence, critic 0.88) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1947
  ChEMBL identifies resmetirom as a THRB beta-1 agonist and reports approval for metabolic dysfunction-associated steatotic liver disease. This supports clinical relevance of THRB for the broader liver disease area, but the evidence here does not establish MASH-specific trial outcomes.
  Verified quote: “Thyroid hormone receptor beta-1 agonist; highest phase 4 (approved); for metabolic dysfunction-associated steatotic liver disease: 4 (approved)”
- `find-0014` **Resmetirom NASH trial showed reduced hepatic fat** (Posted trial results, critic 0.95) — https://clinicaltrials.gov/study/NCT02912260
  NCT02912260 was a completed Phase 2 trial with posted results. MGL-3196 reduced hepatic fat fraction versus placebo at Week 12: difference −22.5 percentage points (95% CI −32.9 to −12.2; p&lt;0.0001). This supports clinical activity relevant to MASH/NASH, though the reported primary endpoint was hepatic fat fraction rather than a histologic outcome.
  Verified quote: “has posted results: YES”
- `find-0015` **Resmetirom acts as a thyroid hormone receptor beta-1 agonist** (Mechanism & clinical phase, critic 0.88) — https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL3261331/
  ChEMBL records resmetirom as a Phase 4 agonist of thyroid hormone receptor beta-1, supporting the link between the clinical trial compound and the THRB target hypothesis.
  Verified quote: “phase 4 AGONIST target CHEMBL1947 — Thyroid hormone receptor beta-1 agonist”

### Counter-evidence and qualifications

- `find-0006` **QUALIFIES** — **THRB has an approved agonist, but ChEMBL does not link it to MASH/NASH**
  ChEMBL lists resmetirom as a thyroid hormone receptor beta-1 agonist at highest phase 4, but reports no drug with a recorded approved indication matching MASH/NASH. This provides clinical development context for THRB, but does not establish an approved MASH/NASH indication in this result.
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1947
- `find-0019` **QUALIFIES** — **Accelerated approval leaves efficacy confirmation pending**
  The label says resmetirom is indicated for adults with noncirrhotic MASH with F2–F3 fibrosis under accelerated approval based on improvement of MASH and fibrosis; it also says continued approval may be contingent upon further evidence. This materially qualifies the clinical case for THRB in MASH because the regulatory approval is conditional.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e67ea09f-a840-439c-86c8-f98585f978b2
- `find-0021` **QUALIFIES** — **Approval remains contingent on confirmatory benefit** → challenges `find-0014`
  Resmetirom’s MASH indication received accelerated approval based on improvement in MASH and fibrosis, and continued approval may depend on verification and description of clinical benefit. This qualifies the inference from reduced hepatic fat as clinical evidence: the approval excerpt does not establish that clinical benefit has been confirmed.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e67ea09f-a840-439c-86c8-f98585f978b2
- `find-0012` **QUALIFIES** — **Accelerated approval is contingent** → challenges `find-0008`
  The FDA label describes resmetirom’s MASH indication as accelerated approval based on improvement of MASH and fibrosis, with continued approval potentially contingent on further evidence. This qualifies the approval claim but does not refute the indication.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e67ea09f-a840-439c-86c8-f98585f978b2

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression
- Check STRING and Reactome for pathway and complex context

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0023` **ChEMBL: drugs on THRB and approval for metabolic dysfunction-associated steatohepatitis (MASH/NASH)** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL1947
  ChEMBL: 9 drugs with a recorded mechanism on Thyroid hormone receptor beta (CHEMBL1947) or a complex containing it (Thyroid hormone receptor). Approved for an indication matching 'metabolic dysfunction-associated steatohepatitis (MASH/NASH)': RESMETIROM (metabolic dysfunction-associated steatotic liver disease). RESMETIROM (CHEMBL3261331): Thyroid hormone receptor beta-1 agonist; highest phase 4 (approved); for metabolic dysfunction-associated steatotic liver disease: 4 (approved) EPROTIROME (C…

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## THRB — MASH

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (5/100) · **Posture:** Qualified

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 5 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0012` **QUALIFIES** — **Accelerated approval is contingent** → challenges `find-0008`
  The FDA label describes resmetirom’s MASH indication as accelerated approval based on improvement of MASH and fibrosis, with continued approval potentially contingent on further evidence. This qualifies the approval claim but does not refute the indication.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e67ea09f-a840-439c-86c8-f98585f978b2

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Unresolved conflicts

- `find-0008` vs `find-0012` (qualifies): **THRB agonist resmetirom has an approved liver disease indication** ↔ **Accelerated approval is contingent** — The FDA label describes resmetirom’s MASH indication as accelerated approval based on improvement of MASH and fibrosis, with continued approval potentially contingent on further evidence. This qualifies the approval claim but does not refute the indication.
- `find-0014` vs `find-0021` (qualifies): **Resmetirom NASH trial showed reduced hepatic fat** ↔ **Approval remains contingent on confirmatory benefit** — Resmetirom’s MASH indication received accelerated approval based on improvement in MASH and fibrosis, and continued approval may depend on verification and description of clinical benefit. This qualifies the inference from reduced hepatic fat as clinical evidence: the approval excerpt does not establish that clinical benefit has been confirmed.

## Open questions

- `q-0003` [seed] Have any THRB-directed programmes in metabolic dysfunction-associated steatohepatitis (MASH/NASH) failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links THRB to metabolic dysfunction-associated steatohepatitis (MASH/NASH)?
- `q-0007` [chem:job-0001] Check resmetirom indication records directly to establish whether ChEMBL links its approval to MASH/NASH.
- `q-0010` [clinical:job-0002] Were there Phase 3 resmetirom trials for NASH/MASH, including trials not returned by the narrow search?
- `q-0013` [redteam:job-0004] Review the pivotal MASH trial results and follow-up evidence supporting continued approval.
- `q-0016` [clinical:job-0003] Do later phase resmetirom NASH trials show histologic improvement in steatohepatitis or fibrosis?
- `q-0020` [clinical:job-0005] Search ClinicalTrials.gov using resmetirom’s Phase 3 trial identifiers or trial names, then retrieve posted histology outcomes for steatohepatitis and fibrosis.
- `q-0022` [redteam:job-0007] Have confirmatory trials verified clinical benefit for resmetirom in MASH/NASH?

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
