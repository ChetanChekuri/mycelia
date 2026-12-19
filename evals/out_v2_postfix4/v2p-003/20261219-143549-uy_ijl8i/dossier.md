# Mycelia decision dossier

**Goal:** Is there clinical evidence that JAK1 is a valid drug target for rheumatoid arthritis?

Generated 2026-12-19T20:38:50Z · audit `bc196cf2afe4b560` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 6 (effective stance — support 2, oppose 0, qualify 4, context 0; raw admitted: support 2, oppose 0, qualify 4)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 4
- **Falsification questions closed:** 2 of 2 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 4

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| JAK1 — rheumatoid arthritis | Hypothesis | Qualified | 47/100 | 2 / 0 / 4 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |

## JAK1 — rheumatoid arthritis

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (47/100) · **Posture:** Qualified

Rubric: evidence breadth 12 · triangulation 15 · translational 5 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0009` **Upadacitinib is indicated for rheumatoid arthritis** (FDA label & warnings, critic 0.99) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
  The FDA label indicates upadacitinib for adults with moderately to severely active rheumatoid arthritis after inadequate response or intolerance to one or more TNF blockers. This supports clinical relevance, but the retrieved evidence does not include pivotal trial outcome results.
  Verified quote: “RINVOQ ® is indicated for the treatment of adults with moderately to severely active rheumatoid arthritis”
- `find-0010` **Upadacitinib acts on JAK1** (Mechanism & clinical phase, critic 0.91) — https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL3622821/
  ChEMBL lists upadacitinib as an inhibitor of JAK1. Together with its rheumatoid arthritis indication, this links clinical use to the target, though the label excerpt describes it more broadly as a JAK inhibitor.
  Verified quote: “INHIBITOR target CHEMBL2835 — Tyrosine-protein kinase JAK1 inhibitor”

### Counter-evidence and qualifications

- `find-0007` **QUALIFIES** — **RA genetic association maps to a shared locus**
  GWAS Catalog reports an RA association at rs562854285-A mapped to JAK1 and LINC01359 (p=2.00e-11). The result does not give an effect direction or establish JAK1 as the causal gene, so it qualifies the genetic case without resolving whether JAK1 supports RA susceptibility.
  Source: https://www.ebi.ac.uk/gwas/search?mapped_gene=JAK1&efo_trait=rheumatoid+arthritis
- `find-0014` **QUALIFIES** — **JAK1-linked signaling in RA synoviocytes**
  The abstract links reduced GRK2–JAK1 interaction to STAT3 activation and excessive proliferation in rheumatoid arthritis fibroblast-like synoviocytes, providing cell-mechanism evidence relevant to JAK1. The excerpt does not establish whether the cells were human-derived, so its relevance to human tissue remains uncertain.
  Source: https://europepmc.org/search?query=%22GRK2-JAK1+binding%22+rheumatoid+arthritis+fibroblast-like+synoviocytes
- `find-0017` **QUALIFIES** — **Boxed safety warning qualifies clinical use** → challenges `find-0009`
  The upadacitinib label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This materially qualifies its use in rheumatoid arthritis, but the excerpt does not establish that these risks are specific to JAK1 or contradict efficacy.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- `find-0019` **QUALIFIES** — **Boxed class safety warning** → challenges `find-0010`
  The FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This materially qualifies the clinical use case for JAK inhibition in rheumatoid arthritis, though it does not by itself refute that upadacitinib acts on JAK1.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Map terminated and active trials with ClinicalTrials.gov
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression
- Check STRING and Reactome for pathway and complex context

## Unresolved conflicts

- `find-0009` vs `find-0017` (qualifies): **Upadacitinib is indicated for rheumatoid arthritis** ↔ **Boxed safety warning qualifies clinical use** — The upadacitinib label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This materially qualifies its use in rheumatoid arthritis, but the excerpt does not establish that these risks are specific to JAK1 or contradict efficacy.
- `find-0010` vs `find-0019` (qualifies): **Upadacitinib acts on JAK1** ↔ **Boxed class safety warning** — The FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This materially qualifies the clinical use case for JAK inhibition in rheumatoid arthritis, though it does not by itself refute that upadacitinib acts on JAK1.

## Open questions

- `q-0002` [seed] What were the efficacy and safety outcomes of phase 2 or phase 3 rheumatoid arthritis trials of JAK1 inhibitors, including trials that were terminated or failed?
- `q-0005` [seed] What structural evidence and selective chemical matter support pharmacological inhibition of JAK1, and how do approved or clinical compounds compare in selectivity over JAK2, JAK3, and TYK2?
- `q-0006` [seed] What clinically observed safety liabilities of JAK1-inhibiting drugs in rheumatoid arthritis could limit target validity, including infection, malignancy, cardiovascular, or hematologic risks?
- `q-0008` [target:job-0002] What direction and causal gene does the study report for the rs562854285 association?
- `q-0011` [clinical:job-0001] Retrieve pivotal upadacitinib rheumatoid arthritis trial results and published conclusions, and check whether other JAK1 inhibitors are approved for rheumatoid arthritis.
- `q-0015` [literature:job-0004] Were the fibroblast-like synoviocytes in this study derived from human rheumatoid arthritis tissue, and did JAK1 inhibition alter disease-relevant outcomes?
- `q-0016` [clinical:job-0003] Verify whether LY3009104 in NCT01185353 is baricitinib, then retrieve the trial’s adverse-event results and any failed or terminated JAK1-inhibitor RA trials.
- `q-0018` [redteam:job-0005] Does the boxed warning identify risks attributable to selective JAK1 inhibition, and how do those risks compare with alternatives for rheumatoid arthritis?
- `q-0020` [redteam:job-0006] Do these boxed-warning risks materially limit upadacitinib dosing or use in rheumatoid arthritis compared with alternative treatments?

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
