# Mycelia decision dossier

**Goal:** Is there clinical evidence that TSLP is a valid drug target for severe asthma?

Generated 2026-12-19T22:38:08Z · audit `a2da6aafef23d266` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 3 (effective stance — support 3, oppose 0, qualify 0, context 0; raw admitted: support 3, oppose 0, qualify 0)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 2
- **Falsification questions closed:** 3 of 3 · **open questions:** 10
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 0

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| TSLP — severe asthma | Hypothesis | Falsification passed | 72/100 | 3 / 0 / 0 | Early hypothesis. Gather independent evidence and run a falsification pass. |

## TSLP — severe asthma

**Decision:** Early hypothesis. Gather independent evidence and run a falsification pass.

**Readiness:** Hypothesis (72/100) · **Posture:** Falsification passed

Rubric: evidence breadth 12 · triangulation 15 · translational 15 · falsification 20 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0008` **Phase 3 efficacy** (Posted trial results, critic 0.99) — https://clinicaltrials.gov/study/NCT03347279
  In NCT03347279, tezepelumab reduced the annual asthma exacerbation rate versus placebo: 0.93 versus 2.10 events per year, with a reported difference of 0.44 (95% CI 0.37 to 0.53; p&lt;0.001). This supports TSLP as a drug target in severe asthma.
  Verified quote: “difference 0.44, 95% CI 0.37 to 0.53, p=&lt;0.001”
- `find-0009` **FDA indication** (FDA label & warnings, critic 0.99) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=60f0aa03-ad25-4d48-80ce-7fcfa76f325f
  The label states TEZSPIRE is indicated as add-on maintenance treatment for adults and pediatric patients aged 12 years and older with severe asthma, supporting the TSLP–severe asthma hypothesis.
  Verified quote: “indicated for the add-on maintenance treatment of adult and pediatric patients aged 12 years and older with severe asthma”
- `find-0010` **Tezepelumab targets TSLP** (FDA label & warnings, critic 0.99) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=60f0aa03-ad25-4d48-80ce-7fcfa76f325f
  The label identifies tezepelumab as a TSLP blocker, providing the target link between the approved drug and the severe asthma indication.
  Verified quote: “Tezepelumab-ekko is a thymic stromal lymphopoietin (TSLP) blocker”

### Deferred evidence (excluded from score)

- `find-0016` **Tezepelumab reduced oral corticosteroid use** — The excerpt supports the favorable primary outcome and termination status, but does not give slow recruitment as the reason for termination or establish that termination did not reflect a missed endpoint.  
  In the terminated phase 3 trial NCT05398263, tezepelumab showed a favorable primary outcome versus placebo for categorized reduction in daily maintenance oral corticosteroid dose while maintaining asthma control: difference 2.93 (95% CI 1.43 to 6.03; p=0.003). The record lists slow recruitment amid evolving clinical practice as the reason for discontinuation, so termination does not indicate a missed endpoint. This supports clinical evidence for the TSLP–severe asthma hypothesis, while the supp…  
  Source: https://clinicaltrials.gov/study/NCT05398263

### What would change our mind / next checks

- Resolve 1 deferred claim(s) (find-0016) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Open questions

- `q-0002` [seed] Have any clinical trials of TSLP-targeting drugs for severe asthma been terminated or failed to meet primary endpoints, and what reasons or results were reported?
- `q-0003` [seed] What human genetic variants in TSLP or its receptor complex, including IL7R and CRLF2, are associated with severe asthma risk or protection?
- `q-0004` [seed] How strongly is TSLP associated with severe asthma in human airway or blood samples, and which airway or immune cell types express TSLP during disease exacerbations?
- `q-0005` [seed] What structural, biochemical, or clinical evidence supports tractable inhibition of TSLP, and what TSLP-targeting antibodies or other chemical matter have demonstrated target engagement?
- `q-0006` [seed] What material safety or selectivity liabilities have been observed with TSLP blockade, including effects on host defense, immune function, or other TSLP-dependent processes?
- `q-0007` [literature:job-0002] Search human genetic studies of asthma severity using broader phenotype terms and variants near TSLP, IL7R, and CRLF2.
- `q-0012` [clinical:job-0001] What do the full posted adverse-event results show for tezepelumab versus placebo in NCT03347279?
- `q-0015` [redteam:job-0004] Retrieve the adverse-event term counts by treatment arm for NCT03347279 and compare tezepelumab with placebo.
- `q-0017` [redteam:job-0003] Check posted outcomes and termination reasons for other TSLP-targeting trials in severe asthma.
- `q-0021` [literature:job-0007] What human airway and blood studies identify TSLP-expressing cell types during severe asthma exacerbations?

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
