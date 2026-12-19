# Mycelia decision dossier

**Goal:** Is there clinical evidence that EZH2 is a valid drug target for follicular lymphoma?

Generated 2026-12-19T22:40:33Z · audit `39c51c92ebfb7a20` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 1 (effective stance — support 1, oppose 0, qualify 0, context 0; raw admitted: support 1, oppose 0, qualify 0)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 1
- **Falsification questions closed:** 1 of 1 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 0

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| EZH2 — follicular lymphoma | Hypothesis | Falsification passed | 46/100 | 1 / 0 / 0 | Early hypothesis. Gather independent evidence and run a falsification pass. |

## EZH2 — follicular lymphoma

**Decision:** Early hypothesis. Gather independent evidence and run a falsification pass.

**Readiness:** Hypothesis (46/100) · **Posture:** Falsification passed

Rubric: evidence breadth 6 · triangulation 5 · translational 5 · falsification 20 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0008` **Tazemetostat supports EZH2 as a target in follicular lymphoma** (FDA label & warnings, critic 0.98) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=7db07b5f-4e22-467c-9c0a-f830b08dbb1d
  The FDA label identifies tazemetostat as an EZH2 inhibitor and indicates TAZVERIK for adults with relapsed or refractory follicular lymphoma who either have an EZH2 mutation and received at least two prior systemic therapies, or have no satisfactory alternative treatment options. The label says these indications were approved under accelerated approval based on overall response rate.
  Verified quote: “These indications are approved under accelerated approval based on overall response”

### What would change our mind / next checks

- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Open questions

- `q-0001` [seed] What clinical trial evidence exists for tazemetostat, an EZH2 inhibitor, in patients with follicular lymphoma, including response rates, duration of response, and outcomes by EZH2 mutation status?
- `q-0003` [seed] What follicular lymphoma patient outcomes have been reported from terminated, withdrawn, or unsuccessful clinical trials of EZH2 inhibitors, and why were those trials stopped or considered unsuccessful?
- `q-0004` [seed] What human genetic evidence links EZH2 alterations, including activating mutations, to follicular lymphoma risk, development, or treatment response, and is there evidence that challenges EZH2 dependence?
- `q-0005` [seed] How does EZH2 expression or activity in follicular lymphoma compare with normal germinal-center B cells and other lymphoma subtypes, and what evidence links it to disease biology?
- `q-0006` [seed] What structural, biochemical, or medicinal chemistry evidence supports selective inhibition of EZH2, and what relevant inhibitors or chemical matter have been tested in follicular lymphoma?
- `q-0007` [seed] What clinically observed safety liabilities or selectivity concerns have been reported for EZH2 inhibitors that could limit their use in follicular lymphoma?
- `q-0010` [clinical:job-0001] How do response rates and duration differ between EZH2-mutated and EZH2-wild-type follicular lymphoma in the larger tazemetostat phase 2 trial?
- `q-0014` [literature:job-0004] Do published tazemetostat trials in follicular lymphoma report clinical benefit, and does response differ by EZH2 mutation status?
- `q-0015` [literature:job-0004] What human genetic evidence connects EZH2 alterations to follicular lymphoma development or treatment response?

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
