# Mycelia decision dossier

**Goal:** Is there clinical evidence that FFAR1 is a valid drug target for type 2 diabetes mellitus?

Generated 2026-12-20T04:27:12Z · audit `7de1a110be5749ef` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 2 · **admitted claims:** 10 (effective stance — support 5, oppose 3, qualify 2, context 0; raw admitted: support 5, oppose 3, qualify 2)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 6
- **Falsification questions closed:** 2 of 4 · **open questions:** 9
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 5

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| FFAR1 — type 2 diabetes mellitus | Corroborated | Contested | 58/100 | 4 / 3 / 2 | Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed. |
| Unscoped | Insufficient | Not stress-tested | 21/100 | 1 / 0 / 0 | Insufficient admitted evidence to form a view. |

## FFAR1 — type 2 diabetes mellitus

**Decision:** Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed.

**Readiness:** Corroborated (58/100) · **Posture:** Contested

Rubric: evidence breadth 18 · triangulation 20 · translational 10 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; materially qualified by admitted counter-evidence

### Supporting case

- `find-0006` **FFAR1 has reached late-stage clinical development** (Other evidence, critic 0.83) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL4422
  ChEMBL records fasiglifam as an FFAR1 positive allosteric modulator with highest phase 3 for type 2 diabetes mellitus, supporting clinical interest in the target. ChEMBL records no drug as approved for an indication matching type 2 diabetes mellitus, so this does not establish an approved treatment or clinical efficacy.
  Verified quote: “FASIGLIFAM (CHEMBL1829174): Free fatty acid receptor 1 positive allosteric modulator; highest phase 3; for type 2 diabetes mellitus: 3”
- `find-0014` **Fasiglifam is an FFAR1 agonist** (Europe PMC abstracts, critic 0.96) — https://europepmc.org/search?query=TITLE_ABS%3Afasiglifam+AND+TITLE_ABS%3Atype+2+diabetes
  The retrieved abstract describes fasiglifam as a selective FFAR1/GPR40 agonist, linking the drug with the target used in the phase 3 outcome evidence.
  Verified quote: “Selective free fatty acid receptor 1 (FFAR1)/GPR40 agonist fasiglifam”
- `find-0023` **Fasiglifam reduced HbA1c versus placebo in a Phase 3 trial** (Posted trial results, critic 0.95) — https://clinicaltrials.gov/study/NCT01456195
  The completed Phase 3 NCT01456195 trial had posted results. Compared with placebo, fasiglifam 25 mg reduced HbA1c by 0.48 percentage points (95% CI -0.72 to -0.24, p&lt;0.001), and 50 mg reduced it by 0.76 points (95% CI -1.00 to -0.52, p&lt;0.001). This supports clinically meaningful glycemic efficacy, though the result does not establish long-term benefit or safety.
  Verified quote: “Placebo vs Fasiglifam 25 mg: difference -0.48, 95% CI -0.72 to -0.24, p=&lt;0.001”
- `find-0024` **Fasiglifam acts as an FFAR1 agonist** (Europe PMC abstracts, critic 0.91) — https://europepmc.org/search?query=TITLE_ABS%3Afasiglifam+AND+TITLE_ABS%3Adiabetes
  The cited abstract identifies fasiglifam as a selective FFAR1/GPR40 agonist, linking its Phase 3 glycemic results to the target. This is pharmacologic evidence for FFAR1 tractability, not by itself proof that all effects are target-mediated.
  Verified quote: “Selective free fatty acid receptor 1 (FFAR1)/GPR40 agonist fasiglifam (TAK-875)”

### Counter-evidence and qualifications

- `find-0008` **CONTRADICTS** — **Fasiglifam phase 3 program stopped over liver safety**
  Multiple phase 3 TAK-875 (fasiglifam) trials in type 2 diabetes were terminated over potential liver safety concerns. One large terminated trial had posted results, but its reported primary MACE values were NA, so this record does not establish an efficacy outcome. The safety-related termination opposes FFAR1 target validity in this indication, while leaving efficacy unresolved.
  Source: https://clinicaltrials.gov/search?cond=type+2+diabetes+mellitus&intr=TAK-875
- `find-0018` **CONTRADICTS** — **Fasiglifam development ended over liver safety** → challenges `find-0006`
  Fasiglifam reached phase 3 in type 2 diabetes, but its clinical development was terminated after liver safety concerns arose. This materially weakens the case for FFAR1 as a viable clinical target, though it does not by itself disprove efficacy or target biology.
  Source: https://europepmc.org/search?query=TITLE_ABS%3Afasiglifam+AND+TITLE_ABS%3Adiabetes
- `find-0025` **CONTRADICTS** — **Liver safety concerns stopped fasiglifam development**
  The Phase 3 search lists multiple fasiglifam trials as terminated with results posted because of potential liver safety concerns. The abstract also reports that global clinical development was terminated after a completed trial. This is a material safety limitation on the target's clinical case, despite the positive HbA1c result.
  Source: https://europepmc.org/search?query=TITLE_ABS%3Afasiglifam+AND+TITLE_ABS%3Adiabetes
- `find-0016` **QUALIFIES** — **Liver safety concerns ended fasiglifam development**
  A retrieved 2015 abstract reports that fasiglifam development was terminated after phase III because of liver safety concerns. This qualifies the target’s clinical case by indicating a safety limitation for this drug; the excerpt does not establish that the liability is caused by FFAR1 activation itself.
  Source: https://europepmc.org/search?query=TITLE_ABS%3Afasiglifam+AND+TITLE_ABS%3Atype+2+diabetes
- `find-0020` **QUALIFIES** — **Fasiglifam development stopped over liver safety** → challenges `find-0014`
  Multiple fasiglifam trials in type 2 diabetes were terminated over potential liver-safety concerns, including a phase 3 study. This qualifies the clinical viability of the FFAR1 approach; it does not refute fasiglifam’s agonist mechanism.
  Source: https://clinicaltrials.gov/search?cond=type+2+diabetes+mellitus&intr=fasiglifam

### Deferred evidence (excluded from score)

- `find-0013` **Fasiglifam improved HbA1c in a phase 3 trial** — The excerpt supports fasiglifam’s HbA1c benefit, but does not establish that fasiglifam acts on FFAR1 as the claim asserts.  
  In NCT01456195, fasiglifam lowered HbA1c versus placebo: the between-group differences were −0.48 percentage points with 25 mg and −0.76 with 50 mg; both comparisons had p&lt;0.001. This supports clinical efficacy for the FFAR1 agonist, though this outcome record does not itself identify the drug’s target.  
  Source: https://clinicaltrials.gov/study/NCT01456195
- `find-0030` **No other recorded FFAR1 drug reached late phase** — The phase records support the claim, but it is a bookkeeping summary of drug development stages and does not materially establish FFAR1’s validity for type 2 diabetes.  
  ChEMBL lists fasiglifam at phase 3, while the other recorded FFAR1 drugs, LY2881835 and setogepram, reached only phases 1 and 2. The records therefore show no other late-phase FFAR1 drug for type 2 diabetes.  
  Source: https://www.ebi.ac.uk/chembl/explore/target/CHEMBL4422

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 2 deferred claim(s) (find-0013, find-0030) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (21/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0029` **ChEMBL: drugs on FFAR1 and approval for type 2 diabetes mellitus** (Other evidence, critic 1.00) — https://www.ebi.ac.uk/chembl/explore/target/CHEMBL4422
  ChEMBL: 3 drugs with a recorded mechanism on Free fatty acid receptor 1 (CHEMBL4422). None is recorded as approved for an indication matching 'type 2 diabetes mellitus'. FASIGLIFAM (CHEMBL1829174): Free fatty acid receptor 1 positive allosteric modulator; highest phase 3; for type 2 diabetes mellitus: 3 LY2881835 (CHEMBL3915620): Free fatty acid receptor 1 agonist; highest phase 1; for type 2 diabetes mellitus: 1 SETOGEPRAM (CHEMBL4297635): Free fatty acid receptor 1 agonist; highest phase 2

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter

## Unresolved conflicts

- `find-0006` vs `find-0018` (opposes): **FFAR1 has reached late-stage clinical development** ↔ **Fasiglifam development ended over liver safety** — Fasiglifam reached phase 3 in type 2 diabetes, but its clinical development was terminated after liver safety concerns arose. This materially weakens the case for FFAR1 as a viable clinical target, though it does not by itself disprove efficacy or target biology.
- `find-0014` vs `find-0020` (qualifies): **Fasiglifam is an FFAR1 agonist** ↔ **Fasiglifam development stopped over liver safety** — Multiple fasiglifam trials in type 2 diabetes were terminated over potential liver-safety concerns, including a phase 3 study. This qualifies the clinical viability of the FFAR1 approach; it does not refute fasiglifam’s agonist mechanism.

## Open questions

- `q-0003` [seed] Have any FFAR1-directed programmes in type 2 diabetes mellitus failed or stopped, and why?
- `q-0004` [seed] What human genetic or biomarker evidence links FFAR1 to type 2 diabetes mellitus?
- `q-0005` [seed] What safety problems have drugs acting on FFAR1 shown?
- `q-0012` [literature:job-0004] Do FFAR1 methylation or expression findings replicate in independent human T2D cohorts, and do they predict disease risk or treatment response?
- `q-0017` [clinical:job-0003] Retrieve the posted outcome and adverse-event details for phase 2 trial NCT01982253 to characterize its efficacy and safety results.
- `q-0022` [redteam:job-0006] Can other FFAR1 agonists avoid fasiglifam’s liver safety liability while retaining glycemic efficacy?
- `q-0026` [clinical:job-0007] Retrieve reported Phase 2 fasiglifam outcomes and assess whether its glycemic benefit and liver safety profile were consistent with Phase 3.
- `q-0027` [falsification] Try to refute admitted claim find-0023: "Fasiglifam reduced HbA1c versus placebo in a Phase 3 trial". Claim: The completed Phase 3 NCT01456195 trial had posted results. Compared with placebo, fasiglifam 25 mg reduced Hb…
- `q-0028` [falsification] Try to refute admitted claim find-0024: "Fasiglifam acts as an FFAR1 agonist". Claim: The cited abstract identifies fasiglifam as a selective FFAR1/GPR40 agonist, linking its Phase 3 glycemic results to the target. This…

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
