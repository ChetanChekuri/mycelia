# Mycelia decision dossier

**Goal:** Is there clinical evidence that JAK2 is a valid drug target for myelofibrosis?

Generated 2026-12-20T03:46:04Z · audit `a29d2d0de0b8dd5b` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 8 (effective stance — support 5, oppose 0, qualify 3, context 0; raw admitted: support 5, oppose 0, qualify 3)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 6
- **Falsification questions closed:** 3 of 4 · **open questions:** 6
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 3

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| JAK2 — myelofibrosis | Hypothesis | Qualified | 52/100 | 4 / 0 / 3 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |

## JAK2 — myelofibrosis

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (52/100) · **Posture:** Qualified

Rubric: evidence breadth 12 · triangulation 15 · translational 10 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0006` **Approved JAK2 inhibitors for primary myelofibrosis** (Other evidence, critic 0.96) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2971
  ChEMBL records fedratinib, pacritinib, and ruxolitinib as JAK2 inhibitors approved for primary myelofibrosis, supporting JAK2 as a drug target for the disease.
  Verified quote: “Approved for an indication matching 'myelofibrosis': FEDRATINIB HYDROCHLORIDE (primary myelofibrosis), PACRITINIB CITRATE (primary myelofibrosis), RUXOLITINIB PHOSPHATE (primary myelofibrosis).”
- `find-0007` **JAK2 inhibitors have approved myelofibrosis indications** (Other evidence, critic 0.99) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2971
  ChEMBL lists fedratinib, pacritinib, and ruxolitinib as JAK2 inhibitors approved for primary myelofibrosis, supporting clinical tractability of JAK2 in this disease.
  Verified quote: “Approved for an indication matching 'myelofibrosis': FEDRATINIB HYDROCHLORIDE (primary myelofibrosis), PACRITINIB CITRATE (primary myelofibrosis), RUXOLITINIB PHOSPHATE (primary myelofibrosis).”
- `find-0008` **COMFORT-II phase 3 posted positive results** (Posted trial results, critic 0.92) — https://clinicaltrials.gov/study/NCT00934544
  The completed phase 3 COMFORT-II trial of ruxolitinib versus best available therapy posted results. At week 48, the primary endpoint difference in participants with at least 35% spleen-volume reduction was 28.1 percentage points (95% CI 21.3 to 36.6; p&lt;0.0001; 28.5% vs 0%). This supports JAK2 target validity; the reported endpoint is spleen-volume reduction.
  Verified quote: “difference 28.1, 95% CI 21.3 to 36.6, p=&lt;0.0001”
- `find-0017` **Pacritinib showed a symptom benefit in one dosing arm** (Posted trial results, critic 0.91) — https://clinicaltrials.gov/study/NCT02055781
  In the posted phase 3 results, twice-daily pacritinib had more participants with Total Symptom Score reduction than best available therapy (24/74 vs 10/72; p=0.0106). The once-daily comparison was not significant, and the pooled comparison was also not significant (p=0.0791). This is clinical evidence beyond spleen-volume reduction, with the benefit limited to the twice-daily comparison.
  Verified quote: “Pacritinib, Twice Daily vs Best Available Therapy: p=0.0106”

### Counter-evidence and qualifications

- `find-0012` **QUALIFIES** — **BMS-911543 stopped with no responses in reported Phase I cohorts**
  The JAK2-inhibitor study was terminated for portfolio/business reasons, so the stop itself does not establish clinical failure. However, its posted results report zero participants with best overall response in each of the displayed Phase I dose groups. These small early-phase cohorts qualify the clinical case; the returned results do not establish an efficacy conclusion for the full study.
  Source: https://clinicaltrials.gov/study/NCT01236352
- `find-0014` **QUALIFIES** — **Pacritinib approval is contingent on confirmatory benefit** → challenges `find-0007`
  The label describes pacritinib’s myelofibrosis indication as accelerated approval based on spleen volume reduction, with continued approval potentially contingent on verification and description of clinical benefit. This qualifies the clinical support for JAK2 in myelofibrosis.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4b5ab444-0e1a-4984-99db-76ad11a298ee
- `find-0018` **QUALIFIES** — **Pacritinib provides clinical evidence relevant to JAK2, with target attribution limited**
  The abstract reports significant, sustained spleen-volume and symptom reduction with pacritinib, and identifies it as an inhibitor of both JAK2 and FLT3. The clinical activity supports JAK2 as a plausible myelofibrosis target, but this multi-target drug does not establish that JAK2 inhibition alone caused the benefit.
  Source: https://europepmc.org/search?query=TITLE_ABS%3Apacritinib+AND+TITLE_ABS%3Amyelofibrosis

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0021` **ChEMBL: drugs on JAK2 and approval for myelofibrosis** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL2971
  ChEMBL: 23 drugs with a recorded mechanism on Tyrosine-protein kinase JAK2 (CHEMBL2971). Approved for an indication matching 'myelofibrosis': FEDRATINIB HYDROCHLORIDE (primary myelofibrosis), PACRITINIB CITRATE (primary myelofibrosis), RUXOLITINIB PHOSPHATE (primary myelofibrosis). FEDRATINIB HYDROCHLORIDE (CHEMBL4297216): Tyrosine-protein kinase JAK2 inhibitor; highest phase 4 (approved); for primary myelofibrosis: 4 (approved) PACRITINIB CITRATE (CHEMBL5095049): Tyrosine-protein kinase JAK2 i…

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Unresolved conflicts

- `find-0007` vs `find-0014` (qualifies): **JAK2 inhibitors have approved myelofibrosis indications** ↔ **Pacritinib approval is contingent on confirmatory benefit** — The label describes pacritinib’s myelofibrosis indication as accelerated approval based on spleen volume reduction, with continued approval potentially contingent on verification and description of clinical benefit. This qualifies the clinical support for JAK2 in myelofibrosis.

## Open questions

- `q-0004` [seed] What human genetic or biomarker evidence links JAK2 to myelofibrosis?
- `q-0005` [seed] What safety problems have drugs acting on JAK2 shown?
- `q-0009` [clinical:job-0002] Retrieve phase 2 JAK2 inhibitor trial records and posted outcomes to characterize their results and whether any were stopped.
- `q-0013` [redteam:job-0003] Review the full posted NCT01236352 results and published BMS-911543 study report for outcomes beyond the displayed Phase I dose groups.
- `q-0019` [clinical:job-0007] Does a selective JAK2 inhibitor show symptom benefit in a confirmatory myelofibrosis trial?
- `q-0020` [falsification] Try to refute admitted claim find-0017: "Pacritinib showed a symptom benefit in one dosing arm". Claim: In the posted phase 3 results, twice-daily pacritinib had more participants with Total Symptom Score reduction than…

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
