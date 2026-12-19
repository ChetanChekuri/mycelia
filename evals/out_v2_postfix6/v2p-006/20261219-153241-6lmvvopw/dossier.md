# Mycelia decision dossier

**Goal:** Is there clinical evidence that PLA2G7 is a valid drug target for stable coronary heart disease?

Generated 2026-12-19T21:34:43Z · audit `9c5a1386170e91ed` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 1 (effective stance — support 0, oppose 0, qualify 0, context 1; raw admitted: support 0, oppose 0, qualify 0)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 0 · **open questions:** 10
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 0

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| PLA2G7 — stable coronary heart disease | Insufficient | Not stress-tested | 0/100 | 0 / 0 / 0 | Insufficient admitted evidence to form a view. |

## PLA2G7 — stable coronary heart disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Open questions

- `q-0001` [seed] Have any PLA2G7 inhibitors, including darapladib, been approved for stable coronary heart disease, and what clinical outcomes supported or prevented approval?
- `q-0003` [seed] Do human genetic variants that alter PLA2G7 activity or lipoprotein-associated phospholipase A2 levels associate with coronary artery disease or stable coronary heart disease risk, and in which direction?
- `q-0004` [seed] How strongly is PLA2G7 associated with stable coronary heart disease in human genetic and clinical biomarker data, and where is PLA2G7 expressed in relevant human tissues and atherosclerotic plaques?
- `q-0005` [seed] What structural evidence, assay data, and selective chemical matter support inhibition of PLA2G7, including darapladib’s potency and selectivity?
- `q-0006` [seed] What material safety liabilities or off-target effects have been observed with PLA2G7 inhibition, including in the darapladib trials?
- `q-0008` [literature:job-0002] Do larger genetic studies link PLA2G7 loss-of-function variants to coronary disease risk, and in what direction?
- `q-0012` [clinical:job-0001] Check the full STABILITY and SOLID-TIMI 52 outcome tables and adverse-event results to assess effect estimates and safety in more detail.
- `q-0013` [target:job-0004] Retrieve the abstract or full results for the 2017 large-scale study of five functional Lp-PLA2-lowering alleles to establish the direction of PLA2G7 loss-of-function effects on coronary disease risk.
- `q-0015` [clinical:job-0003] Retrieve the published STABILITY trial abstract for its efficacy conclusion and safety findings.
- `q-0016` [clinical:job-0003] Retrieve posted SOLID-TIMI 52 outcomes and the published abstract conclusion for acute coronary syndrome.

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
