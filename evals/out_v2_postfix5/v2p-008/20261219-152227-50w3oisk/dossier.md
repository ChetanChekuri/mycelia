# Mycelia decision dossier

**Goal:** Is there clinical evidence that VEGFA is a valid drug target for glioblastoma?

Generated 2026-12-19T21:24:53Z · audit `423f17e0a72a8086` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 3 (effective stance — support 1, oppose 0, qualify 2, context 0; raw admitted: support 1, oppose 0, qualify 2)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 1 of 1 · **open questions:** 7
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 2

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| VEGFA — glioblastoma | Hypothesis | Qualified | 31/100 | 1 / 0 / 2 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |

## VEGFA — glioblastoma

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (31/100) · **Posture:** Qualified

Rubric: evidence breadth 6 · triangulation 5 · translational 5 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0010` **Bevacizumab is indicated for recurrent glioblastoma** (FDA label & warnings, critic 0.90) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=0a562b4e-67ce-4bab-852c-d9ee71e55fb8
  The MVASI label lists recurrent glioblastoma in adults as an indication and says bevacizumab products bind VEGF. This supports VEGFA as a drug target in recurrent glioblastoma; the label excerpt does not establish benefit in newly diagnosed disease.
  Verified quote: “MVASI is indicated for the treatment of recurrent glioblastoma (GBM) in adults.”

### Counter-evidence and qualifications

- `find-0011` **QUALIFIES** — **Newly diagnosed trial showed longer PFS but similar OS**
  In a phase 3 trial of newly diagnosed glioblastoma, median PFS was 10.7 months with bevacizumab versus 7.3 months with placebo, while median OS was 15.7 versus 16.1 months. The returned results do not provide a statistical test for these comparisons, so the PFS difference alone does not establish a survival benefit.
  Source: https://clinicaltrials.gov/study/NCT00884741
- `find-0014` **QUALIFIES** — **More grade 3+ treatment-related toxicity**
  In a phase 3 trial in newly diagnosed glioblastoma, grade 3 or higher treatment-related toxicity affected 97 participants receiving bevacizumab versus 87 receiving placebo. This is a broad safety signal; the supplied results do not identify specific brain-vascular, wound-healing, bleeding, or thrombosis events or establish statistical significance.
  Source: https://clinicaltrials.gov/study/NCT00884741

### Deferred evidence (excluded from score)

- `find-0007` **Bevacizumab improved reported PFS, but not OS** — The trial reports longer median PFS but similar median OS, and the claim itself says the results do not establish statistical significance.  
  In completed phase 3 trial NCT00943826, median investigator-assessed PFS was 10.6 months with bevacizumab plus RT and temozolomide versus 6.2 months with placebo plus RT and temozolomide; median OS was similar at 16.8 versus 16.7 months. This supports an endpoint-specific efficacy signal, but the returned results do not establish statistical significance. No failure or termination reason was reported; the study was completed.  
  Source: https://clinicaltrials.gov/study/NCT00943826
- `find-0008` **Second phase 3 trial also showed a PFS signal without an OS gain** — The trial results support the reported PFS and OS values, but the claim says they do not establish statistical significance, so the PFS difference is insufficient as supporting evidence.  
  In completed phase 3 trial NCT00884741, reported PFS was 10.7 months with bevacizumab versus 7.3 months with placebo, while OS was 15.7 versus 16.1 months. This is an endpoint-specific efficacy signal, but the returned results do not establish statistical significance. No failure or termination reason was reported; the study was completed.  
  Source: https://clinicaltrials.gov/study/NCT00884741

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 2 deferred claim(s) (find-0007, find-0008) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Unresolved conflicts

- `find-0010` vs `find-0011` (qualifies): **Bevacizumab is indicated for recurrent glioblastoma** ↔ **Newly diagnosed trial showed longer PFS but similar OS** — In a phase 3 trial of newly diagnosed glioblastoma, median PFS was 10.7 months with bevacizumab versus 7.3 months with placebo, while median OS was 15.7 versus 16.1 months. The returned results do not provide a statistical test for these comparisons, so the PFS difference alone does not establish a survival benefit.
- `find-0010` vs `find-0014` (qualifies): **Bevacizumab is indicated for recurrent glioblastoma** ↔ **More grade 3+ treatment-related toxicity** — In a phase 3 trial in newly diagnosed glioblastoma, grade 3 or higher treatment-related toxicity affected 97 participants receiving bevacizumab versus 87 receiving placebo. This is a broad safety signal; the supplied results do not identify specific brain-vascular, wound-healing, bleeding, or thrombosis events or establish statistical significance.

## Open questions

- `q-0002` [seed] Which completed, failed, or terminated clinical trials tested VEGFA or VEGF-A inhibition in glioblastoma, and what were their primary outcomes and reasons for failure or termination?
- `q-0003` [seed] What human genetic evidence links VEGFA variation or expression to glioblastoma risk, progression, or treatment response, and what findings contradict that link?
- `q-0004` [seed] How is VEGFA expressed in glioblastoma tumors and their microenvironment compared with normal brain, and how does its expression associate with patient outcomes?
- `q-0005` [seed] What structural, pharmacologic, or chemical evidence supports selectively inhibiting VEGFA, and which VEGFA-targeting agents have demonstrated target engagement in glioblastoma patients?
- `q-0009` [clinical:job-0002] What do the published trial conclusions report about statistical significance and clinical benefit for PFS and OS?
- `q-0012` [clinical:job-0001] What do the published results conclude about the significance of the PFS difference and other clinical outcomes in NCT00884741?
- `q-0015` [clinical:job-0004] What specific bleeding, thrombotic, wound-healing, and brain-vasculature adverse events were reported in the phase 3 bevacizumab trials in glioblastoma?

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
