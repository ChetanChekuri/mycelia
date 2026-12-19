# Mycelia decision dossier

**Goal:** Is there clinical evidence that PLA2G7 is a valid drug target for stable coronary heart disease?

Generated 2026-12-19T21:44:35Z · audit `bd76ab11305638a9` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 1 (effective stance — support 0, oppose 1, qualify 0, context 0; raw admitted: support 0, oppose 1, qualify 0)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 0 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| PLA2G7 — stable coronary heart disease | Insufficient | Contested | 0/100 | 0 / 1 / 0 | Insufficient admitted evidence to form a view. |

## PLA2G7 — stable coronary heart disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Contested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0007` **CONTRADICTS** — **PLA2G7 variants did not associate with coronary risk**
  In a study of 10,494 cases and 15,624 controls of European ancestry, PLA2G7 variants with modest effects on Lp-PLA2 activity were not associated with cardiovascular risk markers, coronary atheroma, or coronary heart disease. This weighs against genetic support for PLA2G7 as a target, though the study notes that variants with larger effects could help clarify the role. PMID 20479152.
  Source: https://europepmc.org/article/MED/20479152

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Open questions

- `q-0001` [seed] Have any PLA2G7 inhibitors been approved to prevent cardiovascular events in patients with stable coronary heart disease, and what were the approval indications?
- `q-0002` [seed] What were the outcomes and reasons for completion, termination, or failure of clinical trials testing PLA2G7 inhibition in stable coronary heart disease, including trials of darapladib?
- `q-0004` [seed] What evidence links PLA2G7 activity or circulating lipoprotein-associated phospholipase A2 levels to disease progression or cardiovascular events in stable coronary heart disease, and where is PLA2G7 expressed in releva…
- `q-0005` [seed] What structural data, biochemical assays, and selective chemical inhibitors are available for PLA2G7, and do they support target engagement and tractable drug development?
- `q-0006` [seed] What safety liabilities have been observed with PLA2G7 inhibition, and what selectivity concerns arise from its roles in lipid metabolism or similarity to other phospholipases?
- `q-0008` [literature:job-0002] Do PLA2G7 variants with larger effects on enzyme activity associate with coronary events?
- `q-0009` [literature:job-0002] What do randomized trials of specific Lp-PLA2 inhibitors show in stable coronary heart disease?
- `q-0010` [clinical:job-0003] Retrieve the published STABILITY trial abstract to establish whether darapladib’s outcome differences were statistically significant in stable coronary heart disease.
- `q-0012` [literature:job-0004] Do PLA2G7 variants with larger effects on enzyme activity associate with coronary events in stable coronary heart disease?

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
