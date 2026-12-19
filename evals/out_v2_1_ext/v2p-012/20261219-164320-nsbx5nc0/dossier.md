# Mycelia decision dossier

**Goal:** Is there clinical evidence that IDH1 is a valid drug target for acute myeloid leukemia?

Generated 2026-12-19T22:48:29Z · audit `945b548f97975504` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 7 (effective stance — support 4, oppose 0, qualify 3, context 0; raw admitted: support 4, oppose 0, qualify 3)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 3
- **Falsification questions closed:** 4 of 4 · **open questions:** 10
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 3

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| IDH1 — acute myeloid leukemia | Hypothesis | Qualified | 57/100 | 4 / 0 / 3 | Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test. |

## IDH1 — acute myeloid leukemia

**Decision:** Qualified. Advance only if the admitted qualification is acceptable within the target product profile, with a named mitigation and test.

**Readiness:** Hypothesis (57/100) · **Posture:** Qualified

Rubric: evidence breadth 12 · triangulation 15 · translational 15 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0008` **Ivosidenib is indicated for IDH1-mutated AML** (FDA label & warnings, critic 0.99) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=65d254c0-67ad-42c4-b972-ad463b755b2d
  The FDA label identifies ivosidenib as an inhibitor of mutant IDH1 and indicates it for adults with relapsed or refractory AML carrying a susceptible IDH1 mutation detected by an FDA-approved test. This supports IDH1 as a drug target in that population and setting.
  Verified quote: “TIBSOVO is indicated for the treatment of adult patients with relapsed or refractory acute myeloid leukemia (AML) with a susceptible isocitrate dehydrogenase-1 (IDH1) mutation as detected by an FDA-approved test”
- `find-0009` **Olutasidenib is indicated for IDH1-mutated AML** (FDA label & warnings, critic 0.99) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4a0c7c8b-b95f-455d-9600-b7351e4397fe
  The FDA label describes olutasidenib as an inhibitor of mutated IDH1 and indicates it for adults with relapsed or refractory AML carrying a susceptible IDH1 mutation detected by an FDA-approved test. This also supports IDH1 as a drug target in that population and setting.
  Verified quote: “REZLIDHIA is an isocitrate dehydrogenase-1 (IDH1) inhibitor indicated for the treatment of adult patients with relapsed or refractory acute myeloid leukemia (AML) with a susceptible IDH1 mutation as detected by an FDA-approved test.”
- `find-0011` **Ivosidenib plus azacitidine improved event-free survival** (Posted trial results, critic 0.98) — https://clinicaltrials.gov/study/NCT03173248
  In the phase 3 trial in previously untreated IDH1-mutated AML, the posted primary EFS result reported a difference of 0.33 (95% CI 0.16 to 0.69; p=0.0011) for ivosidenib plus azacitidine versus placebo plus azacitidine. The result excerpt does not provide numeric response-rate, duration-of-response, or overall-survival outcomes.
  Verified quote: “difference 0.33, 95% CI 0.16 to 0.69, p=0.0011”
- `find-0018` **AGILE event-free survival** (Posted trial results, critic 0.97) — https://clinicaltrials.gov/study/NCT03173248
  In the phase 3 AGILE study, ivosidenib plus azacitidine was reported with an event-free survival difference of 0.33 (95% CI 0.16 to 0.69; p=0.0011) versus placebo plus azacitidine. This supports IDH1 as a drug target in AML. The returned results did not include numerical response rate, duration of response, or overall survival values.
  Verified quote: “difference 0.33, 95% CI 0.16 to 0.69, p=0.0011”

### Counter-evidence and qualifications

- `find-0020` **QUALIFIES** — **Boxed warning for potentially fatal differentiation syndrome** → challenges `find-0009`
  The FDA label carries a boxed warning that differentiation syndrome can be fatal during olutasidenib treatment. This qualifies the safety case for IDH1 inhibition in AML; it does not contradict the indicated use.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4a0c7c8b-b95f-455d-9600-b7351e4397fe
- `find-0022` **QUALIFIES** — **Fatal differentiation syndrome warning** → challenges `find-0008`
  The FDA label carries a boxed warning that differentiation syndrome in AML and MDS can be fatal. This materially qualifies the safety case for ivosidenib, though it does not by itself refute IDH1 as a target.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=65d254c0-67ad-42c4-b972-ad463b755b2d
- `find-0026` **QUALIFIES** — **Fatal differentiation syndrome warning** → challenges `find-0011`
  The FDA label carries a boxed warning that differentiation syndrome in AML can be fatal, a material safety limitation for ivosidenib use in AML even though it does not refute the reported EFS result.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=65d254c0-67ad-42c4-b972-ad463b755b2d

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage
- Check Human Protein Atlas for expression breadth and safety-by-expression

## Unresolved conflicts

- `find-0008` vs `find-0022` (qualifies): **Ivosidenib is indicated for IDH1-mutated AML** ↔ **Fatal differentiation syndrome warning** — The FDA label carries a boxed warning that differentiation syndrome in AML and MDS can be fatal. This materially qualifies the safety case for ivosidenib, though it does not by itself refute IDH1 as a target.
- `find-0009` vs `find-0020` (qualifies): **Olutasidenib is indicated for IDH1-mutated AML** ↔ **Boxed warning for potentially fatal differentiation syndrome** — The FDA label carries a boxed warning that differentiation syndrome can be fatal during olutasidenib treatment. This qualifies the safety case for IDH1 inhibition in AML; it does not contradict the indicated use.
- `find-0011` vs `find-0026` (qualifies): **Ivosidenib plus azacitidine improved event-free survival** ↔ **Fatal differentiation syndrome warning** — The FDA label carries a boxed warning that differentiation syndrome in AML can be fatal, a material safety limitation for ivosidenib use in AML even though it does not refute the reported EFS result.

## Open questions

- `q-0003` [seed] What clinical trials of IDH1 inhibitors in acute myeloid leukemia were terminated or failed to meet their primary endpoints, and what reasons or outcomes were reported?
- `q-0004` [seed] What human genetic evidence links IDH1 mutations or other IDH1 variation to acute myeloid leukemia development, treatment response, or disease progression, and what evidence contradicts that link?
- `q-0005` [seed] How are IDH1 mutations and IDH1 expression associated with acute myeloid leukemia subtypes, disease biology, and patient outcomes compared with IDH1-wild-type disease?
- `q-0006` [seed] What structural and biochemical features of mutant IDH1 enable selective inhibition, and what clinical chemical matter or target-engagement evidence supports IDH1 tractability in acute myeloid leukemia?
- `q-0007` [seed] What material safety liabilities and selectivity concerns have been reported for IDH1 inhibitors in acute myeloid leukemia, including differentiation syndrome, QT prolongation, and effects on normal hematopoiesis?
- `q-0010` [clinical:job-0001] What clinical trial outcomes support each drug’s FDA-labeled indication, and how do efficacy and safety compare across treatment settings?
- `q-0021` [redteam:job-0006] What are the incidence and severity of differentiation syndrome in olutasidenib-treated patients?
- `q-0023` [redteam:job-0005] What do the posted phase 3 results for NCT03173248 show for efficacy and serious adverse events?
- `q-0027` [redteam:job-0008] What is the incidence and severity of differentiation syndrome with ivosidenib plus azacitidine in the phase 3 AML trial?
- `q-0029` [literature:job-0007] Do IDH1-specific AML genetic studies link mutation status to disease development, progression, or treatment response independently of IDH2?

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
