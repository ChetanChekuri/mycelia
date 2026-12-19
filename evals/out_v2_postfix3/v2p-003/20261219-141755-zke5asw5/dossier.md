# Mycelia decision dossier

**Goal:** Is there clinical evidence that JAK1 is a valid drug target for rheumatoid arthritis?

Generated 2026-12-19T20:20:31Z · audit `bc2303ae27d2810b` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 1 (effective stance — support 0, oppose 0, qualify 1, context 0; raw admitted: support 0, oppose 0, qualify 1)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 0 of 0 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 1

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| JAK1 — rheumatoid arthritis | Insufficient | Qualified | 5/100 | 0 / 0 / 1 | Insufficient admitted evidence to form a view. |

## JAK1 — rheumatoid arthritis

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (5/100) · **Posture:** Qualified

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 5 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0010` **QUALIFIES** — **Serious safety warnings qualify the target case**
  The upadacitinib label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This qualifies the safety case for JAK1-targeting treatment; the available label excerpt does not provide comparative event rates or establish which risks are specific to JAK1 inhibition.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095

### Deferred evidence (excluded from score)

- `find-0007` **JAK1-mapped RA risk association** — The association is well sourced but maps to both JAK1 and LINC01359 and provides no effect direction or evidence that JAK1 is causal, so it does not yet materially establish JAK1 target validity.  
  GWAS Catalog reports rs562854285-A associated with rheumatoid arthritis at p=2.00e-11 and maps the locus to both JAK1 and LINC01359. The result does not provide an effect estimate or indicate whether the allele increases or decreases JAK1 activity, so it does not establish the direction of effect or show that JAK1 itself is causal.  
  Source: https://www.ebi.ac.uk/gwas/search?mapped_gene=JAK1&amp;efo_trait=rheumatoid+arthritis
- `find-0009` **Upadacitinib approval supports JAK1 in rheumatoid arthritis** — The label supports upadacitinib’s rheumatoid arthritis indication, but the excerpt identifies it only as a JAK inhibitor and does not establish that it acts on JAK1.  
  The FDA label identifies upadacitinib as a treatment for adults with moderately to severely active rheumatoid arthritis after inadequate response or intolerance to TNF blockers. ChEMBL result 2 identifies upadacitinib as a JAK1 inhibitor. Together, these support JAK1 as a drug target in this indication; the available results do not provide clinical trial efficacy measurements.  
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- `find-0012` **Upadacitinib improved rheumatoid arthritis response in a phase 3 trial** — The excerpt supports upadacitinib’s phase 3 rheumatoid arthritis efficacy, but does not establish that it acts on JAK1, which is necessary to connect the outcome to target validity.  
  In a completed phase 3 trial, week 12 ACR20 response was 63.8% with upadacitinib 15 mg versus 35.7% with placebo. This supports clinical efficacy of a drug annotated as inhibiting JAK1, though ChEMBL also lists JAK2, JAK3, and TYK2, so the trial does not isolate JAK1’s contribution. The posted adverse-event summary gives event-term counts, not incidence or arm-specific outcomes, so it does not establish a safety margin.  
  Source: https://clinicaltrials.gov/study/NCT02675426

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 3 deferred claim(s) (find-0007, find-0009, find-0012) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check ChEMBL mechanisms and potency series for chemical matter

## Open questions

- `q-0002` [seed] What completed or terminated rheumatoid arthritis trials of JAK1-selective or JAK1-inhibiting drugs reported their primary outcomes, and what were the reasons for termination where applicable?
- `q-0003` [seed] What human genetic variants in or near JAK1 are associated with rheumatoid arthritis risk or disease severity, and what direction of effect do they imply for JAK1 activity?
- `q-0004` [seed] What evidence links JAK1 signaling to rheumatoid arthritis biology, including expression or activation in relevant human joint and immune cell types?
- `q-0005` [seed] What structural evidence, binding sites, and selective chemical matter support pharmacological inhibition of JAK1, and how do these compounds demonstrate target engagement?
- `q-0006` [seed] What safety liabilities have been observed with JAK1 inhibitors in rheumatoid arthritis, including serious adverse events and risks linked to inhibition of other JAK family members?
- `q-0008` [literature:job-0002] What are the effect allele, effect estimate, and functional consequences of rs562854285, and does the locus colocalize with a JAK1 expression or protein QTL in relevant immune cells?
- `q-0011` [clinical:job-0001] What efficacy and adverse-event outcomes were reported in completed phase 3 upadacitinib rheumatoid arthritis trials?
- `q-0013` [clinical:job-0003] What were the arm-specific serious adverse events and longer-term safety outcomes in completed phase 3 upadacitinib rheumatoid arthritis trials?
- `q-0014` [literature:job-0004] Retrieve full abstracts or primary studies testing JAK1 signaling in human rheumatoid synovium or immune cell types.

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
