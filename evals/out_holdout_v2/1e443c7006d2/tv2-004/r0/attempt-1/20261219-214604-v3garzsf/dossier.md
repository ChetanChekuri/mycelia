# Mycelia decision dossier

**Goal:** Is there clinical evidence that CD38 is a valid drug target for multiple myeloma?

Generated 2026-12-20T03:48:25Z · audit `026b8d30ad387580` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 4 (effective stance — support 3, oppose 0, qualify 1, context 0; raw admitted: support 3, oppose 0, qualify 1)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 3
- **Falsification questions closed:** 2 of 2 · **open questions:** 6
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| CD38 — multiple myeloma | Hypothesis | Qualified | 52/100 | 2 / 0 / 1 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |

## CD38 — multiple myeloma

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (52/100) · **Posture:** Qualified

Rubric: evidence breadth 12 · triangulation 15 · translational 10 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0006` **CD38 drugs approved for multiple myeloma** (Other evidence, critic 0.99) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL4660
  ChEMBL reports daratumumab and isatuximab as CD38 inhibitors, each at highest phase 4 and approved for multiple myeloma. This supports CD38 as a clinically validated drug target for the disease.
  Verified quote: “DARATUMUMAB (CHEMBL1743007): Lymphocyte differentiation antigen CD38 inhibitor; highest phase 4 (approved); for multiple myeloma: 4 (approved)”
- `find-0007` **Phase 3 daratumumab combination improved progression-free survival** (Posted trial results, critic 0.95) — https://clinicaltrials.gov/study/NCT02252172
  In the completed phase 3 NCT02252172 trial (enrollment 737), daratumumab plus lenalidomide and dexamethasone was favored over lenalidomide and dexamethasone for the primary PFS analysis: difference 0.56 (95% CI 0.43–0.73), p&lt;0.0001. Results were posted. This supports CD38 as a drug target in multiple myeloma; the evidence is for daratumumab in combination therapy.
  Verified quote: “has posted results: YES interventions: Daratumumab IV, Lenalidomide, Dexamethasone, Daratumumab SC published conclusion: if values below are raw counts/event terms without an effect estimate, call europepmc_abstracts with TITLE_ABS:&lt;drug&gt; AND TITLE_ABS:&lt;disease&gt; (use the drug name in interventions/title, not the gene …”

### Counter-evidence and qualifications

- `find-0013` **QUALIFIES** — **Daratumumab combination safety signals** → challenges `find-0006`
  Published multiple myeloma trial abstracts report infusion-related reactions and higher rates of thrombocytopenia and neutropenia with daratumumab combinations. This qualifies the target’s clinical case by indicating safety liabilities; it does not by itself negate efficacy or target validity.
  Source: https://europepmc.org/search?query=TITLE_ABS%3Adaratumumab+AND+TITLE_ABS%3A%22multiple+myeloma%22

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0015` **ChEMBL: drugs on CD38 and approval for multiple myeloma** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL4660
  ChEMBL: 5 drugs with a recorded mechanism on ADP-ribosyl cyclase/cyclic ADP-ribose hydrolase 1 (CHEMBL4660). Approved for an indication matching 'multiple myeloma': DARATUMUMAB (multiple myeloma), ISATUXIMAB (multiple myeloma). DARATUMUMAB (CHEMBL1743007): Lymphocyte differentiation antigen CD38 inhibitor; highest phase 4 (approved); for multiple myeloma: 4 (approved) ISATUXIMAB (CHEMBL3545131): Lymphocyte differentiation antigen CD38 inhibitor; highest phase 4 (approved); for multiple myeloma:…

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Unresolved conflicts

- `find-0006` vs `find-0013` (qualifies): **CD38 drugs approved for multiple myeloma** ↔ **Daratumumab combination safety signals** — Published multiple myeloma trial abstracts report infusion-related reactions and higher rates of thrombocytopenia and neutropenia with daratumumab combinations. This qualifies the target’s clinical case by indicating safety liabilities; it does not by itself negate efficacy or target validity.

## Open questions

- `q-0003` [seed] Have any CD38-directed programmes in multiple myeloma failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links CD38 to multiple myeloma?
- `q-0005` [seed] What safety problems have drugs acting on CD38 shown?
- `q-0008` [clinical:job-0002] Retrieve posted outcomes for phase 2 daratumumab trials in multiple myeloma to assess their results alongside the phase 3 evidence.
- `q-0012` [clinical:job-0003] Are there CD38-directed multiple myeloma programmes that stopped for lack of efficacy or safety concerns?
- `q-0014` [redteam:job-0005] Do current FDA labels for daratumumab or isatuximab identify boxed warnings or other safety limitations relevant to treatment in multiple myeloma?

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
