# Mycelia decision dossier

**Goal:** Is JAK1 a valid drug target for Crohn disease?

Generated 2026-12-19T17:13:36Z · audit `a283fb506ed3bdc9` · readiness rubric Mycelia evidence readiness rubric v1

## Decision posture

- **Groups evaluated:** 3 · **admitted claims:** 10 (effective stance — support 1, oppose 0, qualify 6, context 3; raw admitted: support 1, oppose 0, qualify 6)
- **Contested groups:** 0 · **diligence-ready:** 0 · **distinct sources:** 8
- **Falsification questions closed:** 1 of 1 · **open questions:** 10
- **Expert adjudications:** 1 (uphold 0, reject 0, narrow 1) · **unadjudicated challenges:** 5

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| upadacitinib — Crohn disease | Hypothesis | Qualified | 26/100 | 1 / 0 / 1 | Narrowed by expert adjudication. Advance only within the narrowed claim and target product profile, with a named mitigation and measurable assay. |
| JAK1 — Crohn disease | Insufficient | Qualified | 5/100 | 0 / 0 / 5 | Insufficient admitted evidence to form a view. |
| Unscoped | Insufficient | Not stress-tested | 0/100 | 0 / 0 / 0 | Insufficient admitted evidence to form a view. |

## upadacitinib — Crohn disease

**Decision:** Narrowed by expert adjudication. Advance only within the narrowed claim and target product profile, with a named mitigation and measurable assay.

**Readiness:** Hypothesis (26/100) · **Posture:** Qualified

Rubric: evidence breadth 6 · triangulation 5 · translational 0 · falsification 5 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified (narrowed by expert adjudication); fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Supporting case

- `find-0024` **CELEST extension publication** (PubMed literature, critic 0.89) — https://pubmed.ncbi.nlm.nih.gov/34968730/
  A 2022 publication is listed with the conclusion in its title that upadacitinib was efficacious and well tolerated over 30 months in patients with Crohn’s disease. The search result does not provide outcome rates, safety event counts, or the authors’ full conclusions.
  Verified quote: “Upadacitinib Was Efficacious and Well-tolerated Over 30 Months in Patients With Crohn's Disease in the CELEST Extension Study.”

### Counter-evidence and qualifications

- `find-0033` **QUALIFIES** — **Serious class safety warnings qualify tolerability** → challenges `find-0024`
  The current FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. The label search did not find Crohn disease among the indications. These drug-level warnings qualify the broad “well tolerated” characterization, but do not establish Crohn-specific harms or contradict efficacy.
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095

### Expert adjudications

- `adj-0041` **NARROW** on `find-0033` — Serious class safety warnings qualify tolerability (original stance qualifies; effective: qualifies)  
  Narrow the tolerability claim: the 30-month CELEST extension does not remove the class boxed warning; carry the FDA label warnings as a safety qualification. — reviewer: Live validation reviewer

### Deferred evidence (excluded from score)

- `find-0025` **CELEST long-term study status** — The excerpt does not show NCT02782663 or substantiate its phase, status, participant count, or lack of posted outcomes and safety findings.  
  NCT02782663 is listed as a completed phase 2 trial sponsored by AbbVie with 107 participants. This result does not include posted outcomes or safety findings.  
  Source: https://clinicaltrials.gov/study/NCT02782663

### What would change our mind / next checks

- Apply the adjudicated qualification or narrowed scope in the target product profile with a measurable mitigation or assay.
- Resolve 1 deferred claim(s) (find-0025) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check ChEMBL mechanisms and potency series for chemical matter

## JAK1 — Crohn disease

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (5/100) · **Posture:** Qualified

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 5 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** materially qualified by admitted counter-evidence; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Counter-evidence and qualifications

- `find-0020` **QUALIFIES** — **PubMed publication identified, outcomes unavailable**
  PubMed returned one matching record: the June 2020 Gastroenterology article “Efficacy and Safety of Upadacitinib in a Randomized Trial of Patients With Crohn's Disease” (PMID 32044319). The search result includes no efficacy estimates or authors’ conclusions, so it cannot establish whether JAK1 inhibition was clinically effective.
  Source: https://pubmed.ncbi.nlm.nih.gov/32044319/
- `find-0027` **QUALIFIES** — **Crohn target ranking does not establish JAK1**
  Open Targets lists TYK2 (0.691) and JAK2 (0.687) among the top 12 associated targets for Crohn disease; JAK1 is not in that list. This ranking does not establish whether JAK1 is involved in IL6R signaling or validate it as a Crohn drug target.
  Source: https://platform.opentargets.org/disease/MONDO_0005011/associations
- `find-0031` **QUALIFIES** — **CELEST publication identified; outcome data unavailable**
  The PubMed search identifies the 2020 randomized CELEST trial publication, but the returned record contains only its title and bibliographic details. It provides no induction or maintenance outcome rates, safety event counts, or authors’ conclusions, so it cannot establish whether JAK1 is a valid Crohn disease target.
  Source: https://pubmed.ncbi.nlm.nih.gov/?term=NCT02365649+OR+NCT02782663
- `find-0037` **QUALIFIES** — **Phase 2 induction trial completed**
  ClinicalTrials.gov search lists NCT02365649 as a completed phase 2, placebo-controlled induction study of upadacitinib in Crohn disease, with 220 participants. The returned record does not report induction efficacy or safety results.
  Source: https://clinicaltrials.gov/study/NCT02365649
- `find-0039` **QUALIFIES** — **Publication citations found, results unavailable**
  The PubMed search returned the 2020 Gastroenterology report, “Efficacy and Safety of Upadacitinib in a Randomized Trial of Patients With Crohn's Disease” (PMID 32044319), and the 2022 CELEST extension report, “Upadacitinib Was Efficacious and Well-tolerated Over 30 Months in Patients With Crohn's Disease in the CELEST Extension Study” (PMID 34968730). Search summaries provide titles and citation details but no numerical induction or maintenance efficacy or safety findings, so those results are …
  Source: https://pubmed.ncbi.nlm.nih.gov/?term=%28upadacitinib+OR+ABT-494%29+AND+%28Crohn+disease%29+AND+%28NCT02365649+OR+NCT02782663%29
- `find-0018` **CONTEXT** — **Completed phase II induction trial**
  NCT02365649 is listed as a completed phase II upadacitinib study of induction of symptomatic and endoscopic remission in Crohn disease (AbbVie; n=220; started 2015-03). The returned record does not give efficacy results or the authors’ conclusions.
  Source: https://clinicaltrials.gov/study/NCT02365649
- `find-0019` **CONTEXT** — **Completed phase II long-term study**
  NCT02782663 is listed as a completed phase II long-term upadacitinib study (AbbVie; n=107; started 2016-05). Its returned description concerns repeated administration and long-term efficacy, safety, and tolerability; no maintenance efficacy outcomes or authors’ conclusions were provided.
  Source: https://clinicaltrials.gov/study/NCT02782663

### What would change our mind / next checks

- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Check ClinVar and GWAS Catalog for human genetic support
- Check the FDA label and FAERS reports for safety liability
- Check ChEMBL mechanisms and potency series for chemical matter
- Check RCSB and AlphaFold for usable structural coverage

## Unscoped

**Decision:** Insufficient admitted evidence to form a view.

**Readiness:** Insufficient (0/100) · **Posture:** Not stress-tested

Rubric: evidence breadth 0 · triangulation 0 · translational 0 · falsification 0 · auditability 0 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** adversarial falsification has not run; fewer than 3 independent evidence channels; fewer than 3 independent source domains

### Deferred evidence (excluded from score)

- `find-0008` **openfda_label result for: Summarize clinical trial results for upadacitinib, a JAK1-selective in** — The excerpt identifies upadacitinib as a JAK inhibitor and reports serious warnings, but does not establish JAK1 selectivity or Crohn disease trial results.  
  openFDA label match for 'upadacitinib' (1): Rinvoq (UPADACITINIB) · AbbVie Inc. · effective 20261119 boxed warning: YES — WARNING: SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS SERIOUS INFECTIONS Patients treated with RINVOQ /RINVOQ LQ are at increased risk for developing serious infections that may lead to hospitalization or death \[see Warnings and Precautions ( 5.1 ),… indications — NOT FOUND in indications: 1 INDICATIONS AND USAGE RINVOQ/RINVO…  
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- `find-0009` **pubmed_search result for: Find genetic association evidence linking JAK1 variation or expression** — The search summary reports hits but provides no cited study or excerpt showing that JAK1 variation or expression is associated with Crohn disease.  
  107 total PubMed hits for 'JAK1 AND (Crohn disease OR inflammatory bowel disease) AND (genetic association OR expression OR risk)'; top 8: 1. 2026 Dec 15 · Cell Mol Immunol · NLRP6 inhibits T-cell-intrinsic IL-1β to promote the Th17 response and aggravate inflammatory bowel disease. (PMID 43193594) 2. 2026 Nov 27 · Antiinflamm Antiallergy Agents Med Chem · JAK Inhibitors in Allergic and Inflammatory Diseases: Current Status, Clinical Evidence, and Future Directions. (PMID 43145588) 3. 2026 Nov …  
  Source: https://pubmed.ncbi.nlm.nih.gov/?term=JAK1+AND+%28Crohn+disease+OR+inflammatory+bowel+disease%29+AND+%28genetic+association+OR+expression+OR+risk%29
- `find-0010` **gwas_catalog_associations result for: Find genetic association evidence linking JAK1 variation or expression** — the tool ran but matched nothing — an empty result is informative, not a finding; re-query with different terms before claiming this  
  GWAS Catalog v2 returned no curated associations for gene=JAK1 trait=inflammatory bowel disease.  
  Source: https://www.ebi.ac.uk/gwas/search?mapped_gene=JAK1&amp;efo_trait=inflammatory+bowel+disease
- `find-0012` **pubmed_search result for: Summarize clinical trial results for upadacitinib, a JAK1-selective in** — The search results show upadacitinib studies in Crohn disease but provide no trial outcomes establishing whether JAK1 is a valid drug target.  
  6 total PubMed hits for 'upadacitinib Crohn disease phase 2 phase 3 trial efficacy U-EXCEL U-EXCEED U-ENDURE'; top 6: 1. 2026 Aug 30 · J Gastroenterol · Efficacy and safety of upadacitinib for Crohn's disease in patients in East Asia: a post hoc analysis of randomized phase 3 studies. (PMID 42669112) 2. 2026 Mar 1 · Inflamm Bowel Dis · Efficacy and Safety with Upadacitinib by Baseline Corticosteroid Use in Patients with Moderately to Severely Active Crohn's Disease. (PMID 41189093) 3. 2026 Mar …  
  Source: https://pubmed.ncbi.nlm.nih.gov/?term=upadacitinib+Crohn+disease+phase+2+phase+3+trial+efficacy+U-EXCEL+U-EXCEED+U-ENDURE
- `find-0016` **pubmed_search result for: Summarize clinical trial results for JAK1-selective inhibitors in Croh** — The search listing supports that relevant upadacitinib studies exist, but it provides no trial outcomes to assess whether JAK1 is a valid Crohn disease target.  
  10 total PubMed hits for "upadacitinib Crohn's disease U-EXCEL U-EXCEED U-ENDURE phase 3 results"; top 8: 1. 2026 Aug 30 · J Gastroenterol · Efficacy and safety of upadacitinib for Crohn's disease in patients in East Asia: a post hoc analysis of randomized phase 3 studies. (PMID 42669112) 2. 2026 Jan 9 · J Crohns Colitis · Benefit-risk profile of upadacitinib: exploratory post hoc analysis of phase 2b/3 studies in patients with moderately to severely active ulcerative colitis or Crohn's disease…  
  Source: https://pubmed.ncbi.nlm.nih.gov/?term=upadacitinib+Crohn%27s+disease+U-EXCEL+U-EXCEED+U-ENDURE+phase+3+results

### What would change our mind / next checks

- Complete an adversarial falsification pass (terminated trials, safety labels, contradictory genetics or literature).
- Resolve 5 deferred claim(s) (find-0008, find-0009, find-0010, find-0012) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Map terminated and active trials with ClinicalTrials.gov
- Check the FDA label and FAERS reports for safety liability

## Unresolved conflicts

- `find-0024` vs `find-0033` (qualifies): **CELEST extension publication** ↔ **Serious class safety warnings qualify tolerability** — The current FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. The label search did not find Crohn disease among the indications. These drug-level warnings qualify the broad “well tolerated” characterization, but do not establish Crohn-specific harms or contradict efficacy.

## Open questions

- `q-0003` [seed] What genetic association evidence links JAK1 variation or expression to Crohn disease risk or severity?
- `q-0005` [seed] What clinical trial results have JAK1-inhibiting drugs that also target other kinases shown in Crohn disease?
- `q-0006` [seed] What adverse effects or safety concerns have been observed with JAK1 inhibitors in Crohn disease trials?
- `q-0007` [seed] How does the efficacy and safety evidence for JAK1 inhibitors compare with established Crohn disease therapies?
- `q-0023` [literature:job-0009] Search primary Crohn disease GWAS and fine-mapping results for JAK1 variants, including studies not surfaced by the gene-filtered catalog query.
- `q-0029` [literature:job-0012] What published Crohn disease studies directly test IL6R, JAK1, and downstream signaling pathways?
- `q-0032` [clinical:job-0013] Retrieve the full CELEST publication and posted results for NCT02365649 and NCT02782663, including induction and maintenance rates, safety event counts, and authors’ conclusions.
- `q-0034` [redteam:job-0014] What were the CELEST extension’s adverse event rates and serious infection, malignancy, cardiovascular event, and thrombosis counts over 30 months?
- `q-0036` [literature:job-0015] Are there JAK1 variant or expression studies linking Crohn disease risk or severity that were not captured by these searches?
- `q-0040` [clinical:job-0016] Retrieve the full NCT02365649 and NCT02782663 results and the cited papers to extract induction and maintenance efficacy endpoints and safety findings.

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
