# Mycelia decision dossier

**Goal:** Is there clinical evidence that VEGFA is a valid drug target for glioblastoma?

Generated 2026-12-19T20:41:14Z · audit `88d1ade2628afe0f` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 2 (effective stance — support 2, oppose 0, qualify 0, context 0; raw admitted: support 2, oppose 0, qualify 0)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 2 of 2 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 0

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| VEGFA — glioblastoma | Hypothesis | Falsification passed | 62/100 | 2 / 0 / 0 | Early hypothesis. Gather independent evidence and run a falsification pass. |

## VEGFA — glioblastoma

**Decision:** Early hypothesis. Gather independent evidence and run a falsification pass.

**Readiness:** Hypothesis (62/100) · **Posture:** Falsification passed

Rubric: evidence breadth 12 · triangulation 15 · translational 5 · falsification 20 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0009` **Bevacizumab label covers recurrent glioblastoma** (FDA label & warnings, critic 0.98) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=0a562b4e-67ce-4bab-852c-d9ee71e55fb8
  The MVASI label indicates bevacizumab-aawB for recurrent glioblastoma in adults. This supports clinical and regulatory precedent for VEGF pathway targeting in that specific setting; the indication is limited to recurrent disease.
  Verified quote: “MVASI is indicated for the treatment of recurrent glioblastoma (GBM) in adults.”
- `find-0010` **Bevacizumab targets VEGF-A** (Mechanism & clinical phase, critic 0.88) — https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL1201583/
  ChEMBL records bevacizumab as an inhibitor of vascular endothelial growth factor A. Together with the label indication, this links VEGFA targeting to recurrent glioblastoma; ChEMBL’s mechanism annotation alone does not establish efficacy or the indication.
  Verified quote: “INHIBITOR target CHEMBL1783 — Vascular endothelial growth factor A inhibitor”

### Deferred evidence (excluded from score)

- `find-0014` **Early termination does not establish VEGFA failure** — The excerpt supports early termination due to a sponsor corporate change, but it does not show the posted outcomes or establish whether the combination isolates VEGFA.  
  The search returned a terminated Phase 1/2 study of E7050 plus E7080 in recurrent glioblastoma; the stated reason was a sponsor corporate change, and the posted outcomes shown are dose-limiting toxicity and recommended-dose measures, not an efficacy endpoint. This combination study does not isolate VEGFA, so it provides limited evidence about VEGFA as a target.  
  Source: https://clinicaltrials.gov/search?cond=glioblastoma&amp;intr=bevacizumab

### What would change our mind / next checks

- Resolve 1 deferred claim(s) (find-0014) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Open questions

- `q-0002` [seed] What clinical outcomes did randomized trials of bevacizumab, an anti-VEGF-A drug, report in newly diagnosed and recurrent glioblastoma, including overall survival and progression-free survival?
- `q-0003` [seed] Which VEGFA-targeting glioblastoma trials were terminated or failed to meet their primary endpoints, and what reasons or outcomes were reported?
- `q-0004` [seed] What human genetic evidence links VEGFA variation or tumor alterations to glioblastoma risk, prognosis, or treatment response, and is there evidence that contradicts the target hypothesis?
- `q-0005` [seed] How is VEGFA expression or pathway activity associated with glioblastoma tissue, disease progression, or clinical outcomes compared with normal brain tissue?
- `q-0006` [seed] What structural and chemical evidence supports selective pharmacological targeting of VEGF-A, and which VEGF-A-targeting agents have demonstrated target engagement in humans?
- `q-0007` [seed] What material safety liabilities or selectivity concerns have been reported for VEGF-A inhibition in glioblastoma patients, including effects on bleeding, wound healing, vascular function, or normal brain?
- `q-0008` [clinical:job-0002] Can a Mycelia run with ClinicalTrials.gov or Europe PMC access retrieve randomized bevacizumab trial outcomes for newly diagnosed and recurrent glioblastoma?
- `q-0011` [clinical:job-0001] What clinical outcomes and limitations were reported for bevacizumab in recurrent glioblastoma?
- `q-0015` [clinical:job-0003] Retrieve outcome results and published primary-endpoint conclusions for completed Phase 3 bevacizumab trials in glioblastoma, then verify the drug-to-VEGFA link.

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
