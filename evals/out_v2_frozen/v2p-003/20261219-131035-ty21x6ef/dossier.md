# Mycelia decision dossier

**Goal:** Is there clinical evidence that JAK1 is a valid drug target for rheumatoid arthritis?

Generated 2026-12-19T19:13:30Z · audit `5ed2ce314db00f87` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 4 (effective stance — support 0, oppose 0, qualify 4, context 0; raw admitted: support 0, oppose 0, qualify 4)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 0 of 0 · **open questions:** 8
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

- `find-0007` **QUALIFIES** — **JAK1-mapped RA association has locus ambiguity**
  GWAS Catalog reports an association with rheumatoid arthritis at rs562854285-A (p=2.00e-11), mapped to both JAK1 and LINC01359. This supports a genetic signal at the locus, but the mapping to two genes leaves JAK1’s causal role unresolved.
  Source: https://www.ebi.ac.uk/gwas/search?mapped_gene=JAK1&efo_trait=rheumatoid+arthritis
- `find-0010` **QUALIFIES** — **Upadacitinib is approved for rheumatoid arthritis with boxed warnings**
  The current label indicates upadacitinib for adults with moderately to severely active rheumatoid arthritis after inadequate response or intolerance to one or more TNF blockers. It identifies the drug as a JAK inhibitor and carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. The excerpt does not specify JAK1 selectivity, so it does not independently establish JAK1-specific target validity.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- `find-0014` **QUALIFIES** — **Boxed warning qualifies safety margin**
  The upadacitinib label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This materially qualifies the safety case for JAK1 inhibition in rheumatoid arthritis, but the returned excerpt gives no hematologic risk details or comparisons by selectivity or dose.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- `find-0017` **QUALIFIES** — **Label safety warnings**
  The upadacitinib label has a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This safety burden qualifies the target’s clinical case and requires a differentiated safety strategy; the label excerpt does not establish that these risks are specific to JAK1.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095

### Deferred evidence (excluded from score)

- `find-0009` **Filgotinib showed clinical efficacy in rheumatoid arthritis** — The excerpt supports filgotinib’s ACR20 benefit, but it does not establish filgotinib as a selective JAK1 inhibitor or show the cited DAS28(CRP) result, so the JAK1 target link is under-supported.  
  In a completed phase 3 trial, filgotinib 200 mg achieved ACR20 at week 12 in 76.6% of participants versus 49.9% with placebo; DAS28(CRP) &lt;2.6 was achieved by 34.1% versus 9.3%. The matching trial listing describes filgotinib as a selective JAK1 inhibitor, supporting JAK1 as a rheumatoid arthritis target. These results do not establish comparative safety.  
  Source: https://clinicaltrials.gov/study/NCT02889796
- `find-0016` **Phase 3 efficacy in rheumatoid arthritis** — The excerpt supports the reported rheumatoid arthritis outcomes for upadacitinib, but does not establish that the drug acts on JAK1, so the link to JAK1 target validity is under-supported.  
  In NCT02629159, upadacitinib had a Week 12 ACR20 response of 70.5% (95% CI 67.0–74.0), versus 36.4% with placebo and 63.0% with adalimumab. Clinical remission was 28.7% with upadacitinib, versus 6.1% with placebo and 18.0% with adalimumab. These results support clinical efficacy of JAK inhibition in rheumatoid arthritis and are consistent with JAK1 as a target; the provided trial and label excerpts do not isolate JAK1’s contribution.  
  Source: https://clinicaltrials.gov/study/NCT02629159

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 2 deferred claim(s) (find-0009, find-0016) before promoting the group.
- Map terminated and active trials with ClinicalTrials.gov
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Open questions

- `q-0002` [seed] Have any clinical trials of JAK1 inhibitors in rheumatoid arthritis been terminated or failed to meet their primary endpoints, and what reasons or results were reported?
- `q-0004` [seed] How is JAK1 expressed in rheumatoid arthritis synovium and relevant immune-cell populations, and how does that compare with healthy tissue?
- `q-0005` [seed] What structural data and selective chemical matter support pharmacological inhibition of JAK1, and what potency and selectivity over JAK2, JAK3, or TYK2 have been measured?
- `q-0008` [target:job-0002] Is the rs562854285-A association fine-mapped to a causal variant or gene, and does independent human genetic evidence implicate JAK1 in rheumatoid arthritis?
- `q-0011` [clinical:job-0001] What are the detailed adverse-event rates and discontinuations in the filgotinib rheumatoid arthritis trial?
- `q-0013` [clinical:job-0001] What is filgotinib's approval status for rheumatoid arthritis in relevant jurisdictions?
- `q-0015` [redteam:job-0004] How do serious infection, malignancy, cardiovascular, thrombotic, and hematologic risks compare across JAK inhibitors and doses in rheumatoid arthritis trials?
- `q-0018` [clinical:job-0003] Does a JAK1-specific source establish upadacitinib’s selectivity and connect the observed rheumatoid arthritis outcomes to JAK1 inhibition?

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
