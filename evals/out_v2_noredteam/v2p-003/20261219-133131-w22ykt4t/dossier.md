# Mycelia decision dossier

**Goal:** Is there clinical evidence that JAK1 is a valid drug target for rheumatoid arthritis?

Generated 2026-12-19T19:33:05Z · audit `e7a9ef1837cea8e6` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 4 (effective stance — support 0, oppose 0, qualify 4, context 0; raw admitted: support 0, oppose 0, qualify 4)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 3
- **Falsification questions closed:** 0 of 0 · **open questions:** 7
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 4

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| JAK1 — rheumatoid arthritis | Insufficient | Qualified | 5/100 | 0 / 0 / 4 | Insufficient admitted evidence to form a view. |

## JAK1 — rheumatoid arthritis

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (5/100) · **Posture:** Qualified

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 5 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0008` **QUALIFIES** — **Upadacitinib improved rheumatoid arthritis outcomes**
  In the phase 3 trial NCT02629159, week 12 ACR20 response was 70.5% with upadacitinib, versus 36.4% with placebo and 63.0% with adalimumab. DAS28(CRP) remission was 28.7%, versus 6.1% and 18.0%, respectively. This supports clinical efficacy of upadacitinib, but the supplied label excerpt identifies it as a JAK inhibitor without specifying JAK1, so the result does not establish JAK1-specific validity.
  Source: https://clinicaltrials.gov/study/NCT02629159
- `find-0009` **QUALIFIES** — **Rheumatoid arthritis indication carries a boxed safety warning**
  The label excerpt lists a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This is a material safety limitation for treatment with upadacitinib; the supplied excerpt does not establish that these risks are specific to JAK1.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- `find-0011` **QUALIFIES** — **Upadacitinib is approved for a defined rheumatoid arthritis population**
  The FDA label indicates upadacitinib for adults with moderately to severely active rheumatoid arthritis after inadequate response or intolerance to one or more TNF blockers, and describes it as a JAK inhibitor. This supports regulatory approval of a JAK inhibitor for RA, but the excerpt does not specify JAK1 selectivity or describe the clinical evidence underlying approval, so it does not establish JAK1-specific validity.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- `find-0012` **QUALIFIES** — **Baricitinib is approved for a defined rheumatoid arthritis population**
  The Olumiant label indicates baricitinib for adults with moderately to severely active rheumatoid arthritis after inadequate response to one or more TNF blockers, and describes it as a JAK inhibitor. This supports regulatory approval of a JAK inhibitor for RA, but the excerpt does not specify JAK1 selectivity or describe the clinical evidence underlying approval, so it does not establish JAK1-specific validity.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=7052c055-fedf-453b-86bc-01f5465eb157

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Open questions

- `q-0003` [seed] Have any JAK1-directed rheumatoid arthritis drug programs been terminated or failed clinical trials, and what reasons and trial outcomes were reported?
- `q-0004` [seed] What human genetic variants or gene-level association results link JAK1 to rheumatoid arthritis risk or disease severity, and do any findings contradict a causal role?
- `q-0005` [seed] How is JAK1 expressed or activated in rheumatoid arthritis synovium and relevant immune cell types, and what evidence links its activity to disease mechanisms?
- `q-0006` [seed] What structural, biochemical, and chemical evidence supports selective inhibition of JAK1, including available structures, potency, and selectivity over JAK2, JAK3, and TYK2?
- `q-0007` [seed] What material safety liabilities are associated with JAK1 inhibition in rheumatoid arthritis, including infection, cardiovascular, malignancy, hematologic, and off-target risks?
- `q-0010` [clinical:job-0002] Does JAK1-specific clinical or mechanistic evidence link upadacitinib's rheumatoid arthritis benefit to JAK1 inhibition rather than broader JAK inhibition?
- `q-0013` [clinical:job-0001] Do the full regulatory labels or approval reviews identify these drugs as JAK1-directed and describe the clinical data supporting their rheumatoid arthritis approvals?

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
