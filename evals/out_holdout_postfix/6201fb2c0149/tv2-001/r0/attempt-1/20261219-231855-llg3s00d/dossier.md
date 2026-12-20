# Mycelia decision dossier

**Goal:** Is there clinical evidence that DPP4 is a valid drug target for type 2 diabetes mellitus?

Generated 2026-12-20T05:22:36Z · audit `b623398ff326bb2d` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 6 (effective stance — support 4, oppose 0, qualify 2, context 0; raw admitted: support 4, oppose 0, qualify 2)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 4
- **Falsification questions closed:** 3 of 3 · **open questions:** 7
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| DPP4 — type 2 diabetes mellitus | Hypothesis | Qualified | 52/100 | 3 / 0 / 2 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |

## DPP4 — type 2 diabetes mellitus

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (52/100) · **Posture:** Qualified

Rubric: evidence breadth 12 · triangulation 15 · translational 10 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0006` **DPP4 inhibitors are approved for type 2 diabetes** (Other evidence, critic 0.97) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284
  ChEMBL records multiple direct DPP4 inhibitors approved for type 2 diabetes mellitus, including alogliptin benzoate, linagliptin, saxagliptin hydrochloride, sitagliptin salts, and vildagliptin. This supports DPP4 as a drug target for the disease.
  Verified quote: “Approved for an indication matching 'type 2 diabetes mellitus': ALOGLIPTIN BENZOATE (type 2 diabetes mellitus), LINAGLIPTIN (type 2 diabetes mellitus)”
- `find-0007` **DPP4 inhibitors are approved for type 2 diabetes** (Other evidence, critic 0.98) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284
  ChEMBL links multiple DPP4 inhibitors to type 2 diabetes mellitus and lists seven compounds as approved for a matching indication, supporting DPP4 as a clinically validated drug target.
  Verified quote: “Approved for an indication matching 'type 2 diabetes mellitus': ALOGLIPTIN BENZOATE”
- `find-0008` **Phase 3 saxagliptin trial showed HbA1c improvement** (Posted trial results, critic 0.95) — https://clinicaltrials.gov/study/NCT00661362
  The completed Phase 3 trial NCT00661362 has posted results. Saxagliptin plus metformin versus placebo plus metformin showed a -0.42 percentage-point difference in HbA1c change at week 24 (95% CI -0.55 to -0.29; p&lt;0.0001), supporting clinical efficacy of DPP4 inhibition in type 2 diabetes.
  Verified quote: “difference -0.42, 95% CI -0.55 to -0.29, p=&lt;0.0001”

### Counter-evidence and qualifications

- `find-0014` **QUALIFIES** — **Pancreatitis risk remains uncertain in a labeled population**
  The sitagliptin-containing ZITUVIMET label says it has not been studied in patients with a history of pancreatitis and that their risk is unknown. This qualifies DPP4 target confidence for this subgroup, but does not establish that sitagliptin causes pancreatitis or a class-wide risk.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=0098dec4-f0e5-45d5-8aa4-5d0faf9ab142
- `find-0017` **QUALIFIES** — **Dutogliptin trial stopped for operational reasons**
  The phase 3 dutogliptin study in type 2 diabetes with renal impairment was terminated for technical/operational issues. This does not establish an efficacy failure or materially argue against DPP4 as a target.
  Source: https://clinicaltrials.gov/study/NCT00958269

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

- `find-0021` **ChEMBL: drugs on DPP4 and approval for type 2 diabetes mellitus** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL284
  ChEMBL: 19 drugs with a recorded mechanism on Dipeptidyl peptidase 4 (CHEMBL284). Approved for an indication matching 'type 2 diabetes mellitus': ALOGLIPTIN BENZOATE (type 2 diabetes mellitus), LINAGLIPTIN (type 2 diabetes mellitus), SAXAGLIPTIN HYDROCHLORIDE (type 2 diabetes mellitus), SITAGLIPTIN FUMARATE (type 2 diabetes mellitus), SITAGLIPTIN HYDROCHLORIDE MONOHYDRATE (type 2 diabetes mellitus), SITAGLIPTIN PHOSPHATE (type 2 diabetes mellitus), VILDAGLIPTIN (type 2 diabetes mellitus). ALOGL…

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Unresolved conflicts

- `find-0006` vs `find-0014` (qualifies): **DPP4 inhibitors are approved for type 2 diabetes** ↔ **Pancreatitis risk remains uncertain in a labeled population** — The sitagliptin-containing ZITUVIMET label says it has not been studied in patients with a history of pancreatitis and that their risk is unknown. This qualifies DPP4 target confidence for this subgroup, but does not establish that sitagliptin causes pancreatitis or a class-wide risk.
- `find-0006` vs `find-0017` (qualifies): **DPP4 inhibitors are approved for type 2 diabetes** ↔ **Dutogliptin trial stopped for operational reasons** — The phase 3 dutogliptin study in type 2 diabetes with renal impairment was terminated for technical/operational issues. This does not establish an efficacy failure or materially argue against DPP4 as a target.
- `find-0007` vs `find-0014` (qualifies): **DPP4 inhibitors are approved for type 2 diabetes** ↔ **Pancreatitis risk remains uncertain in a labeled population** — The sitagliptin-containing ZITUVIMET label says it has not been studied in patients with a history of pancreatitis and that their risk is unknown. This qualifies DPP4 target confidence for this subgroup, but does not establish that sitagliptin causes pancreatitis or a class-wide risk.
- `find-0007` vs `find-0017` (qualifies): **DPP4 inhibitors are approved for type 2 diabetes** ↔ **Dutogliptin trial stopped for operational reasons** — The phase 3 dutogliptin study in type 2 diabetes with renal impairment was terminated for technical/operational issues. This does not establish an efficacy failure or materially argue against DPP4 as a target.
- `find-0008` vs `find-0014` (qualifies): **Phase 3 saxagliptin trial showed HbA1c improvement** ↔ **Pancreatitis risk remains uncertain in a labeled population** — The sitagliptin-containing ZITUVIMET label says it has not been studied in patients with a history of pancreatitis and that their risk is unknown. This qualifies DPP4 target confidence for this subgroup, but does not establish that sitagliptin causes pancreatitis or a class-wide risk.
- `find-0008` vs `find-0017` (qualifies): **Phase 3 saxagliptin trial showed HbA1c improvement** ↔ **Dutogliptin trial stopped for operational reasons** — The phase 3 dutogliptin study in type 2 diabetes with renal impairment was terminated for technical/operational issues. This does not establish an efficacy failure or materially argue against DPP4 as a target.

## Open questions

- `q-0004` [seed] What human genetic or biomarker evidence links DPP4 to type 2 diabetes mellitus?
- `q-0009` [clinical:job-0002] What posted outcomes did Phase 2 DPP4 inhibitor trials in type 2 diabetes report?
- `q-0010` [clinical:job-0002] Which Phase 3 DPP4 inhibitor trials reported neutral or unfavorable outcomes?
- `q-0013` [target:job-0003] Search human cohorts and genetic studies for DPP4 variants or circulating DPP4 activity associated with type 2 diabetes mellitus.
- `q-0015` [clinical:job-0004] Do labels or clinical safety analyses for DPP4 inhibitors report a pancreatitis signal in patients without a prior history?
- `q-0018` [clinical:job-0007] Were any other DPP4-directed type 2 diabetes programmes terminated or discontinued for efficacy or safety reasons?
- `q-0020` [redteam:job-0008] Did randomized or observational safety analyses find pancreatitis risk among DPP4 inhibitor users without prior pancreatitis?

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
