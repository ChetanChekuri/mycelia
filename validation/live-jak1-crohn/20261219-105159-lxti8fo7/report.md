# Mycelia run report

**Goal:** Is JAK1 a valid drug target for Crohn disease?

Cycles: 8 · artifacts: 23 · skills induced: 0 · elapsed: 606.4s · resumed 4x

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 93 · **Stop reason** expert adjudication adj-0041: narrow on find-0033

**Jobs** 16 completed · 0 failed · 0 cancelled · 10 open questions

**Distinct results supporting admitted or deferred claims** 12 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Publication citations found, results unavailable  `find-0039`

The PubMed search returned the 2020 Gastroenterology report, “Efficacy and Safety of Upadacitinib in a Randomized Trial of Patients With Crohn's Disease” (PMID 32044319), and the 2022 CELEST extension report, “Upadacitinib Was Efficacious and Well-tolerated Over 30 Months in Patients With Crohn's Disease in the CELEST Extension Study” (PMID 34968730). Search summaries provide titles and citation details but no numerical induction or maintenance efficacy or safety findings, so those results are unavailable here.

- score: 0.99
- review: The excerpt lists both cited publications and provides only titles and citation details, supporting the claim that their numerical efficacy and safety findings are unavailable here.
- tool: `pubmed_search`
- source: https://pubmed.ncbi.nlm.nih.gov/?term=%28upadacitinib+OR+ABT-494%29+AND+%28Crohn+disease%29+AND+%28NCT02365649+OR+NCT02782663%29
- records: https://pubmed.ncbi.nlm.nih.gov/34968730/, https://pubmed.ncbi.nlm.nih.gov/32044319/
- quote (verified against tool result): "Upadacitinib Was Efficacious and Well-tolerated Over 30 Months in Patients With Crohn's Disease in the CELEST Extension Study."

### Serious class safety warnings qualify tolerability  `find-0033`

The current FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. The label search did not find Crohn disease among the indications. These drug-level warnings qualify the broad “well tolerated” characterization, but do not establish Crohn-specific harms or contradict efficacy.

- score: 0.97
- review: The label excerpt supports the listed boxed warnings and the absence of Crohn disease in the indication search, while the claim appropriately limits what those drug-level warnings establish.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "boxed warning: YES — WARNING: SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS"

### PubMed publication identified, outcomes unavailable  `find-0020`

PubMed returned one matching record: the June 2020 Gastroenterology article “Efficacy and Safety of Upadacitinib in a Randomized Trial of Patients With Crohn's Disease” (PMID 32044319). The search result includes no efficacy estimates or authors’ conclusions, so it cannot establish whether JAK1 inhibition was clinically effective.

- score: 0.96
- review: The PubMed excerpt identifies the cited Crohn disease trial but provides no efficacy estimates or conclusions, supporting this useful qualification.
- tool: `pubmed_search`
- source: https://pubmed.ncbi.nlm.nih.gov/32044319/
- quote (verified against tool result): "Efficacy and Safety of Upadacitinib in a Randomized Trial of Patients With Crohn's Disease"

### Completed phase II induction trial  `find-0018`

NCT02365649 is listed as a completed phase II upadacitinib study of induction of symptomatic and endoscopic remission in Crohn disease (AbbVie; n=220; started 2015-03). The returned record does not give efficacy results or the authors’ conclusions.

- score: 0.95
- review: The cited trial record supports that NCT02365649 was a completed phase II upadacitinib induction study in Crohn disease, though it provides no efficacy results.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/study/NCT02365649
- quote (verified against tool result): "A Multicenter, Randomized, Double-Blind, Placebo-Controlled Study of ABT-494 for the Induction of Symptomatic and Endoscopic Remission"

### Crohn target ranking does not establish JAK1  `find-0027`

Open Targets lists TYK2 (0.691) and JAK2 (0.687) among the top 12 associated targets for Crohn disease; JAK1 is not in that list. This ranking does not establish whether JAK1 is involved in IL6R signaling or validate it as a Crohn drug target.

- score: 0.95
- review: The excerpt supports that TYK2 and JAK2 rank in the top 12 while JAK1 does not, and appropriately limits what that ranking can establish about JAK1 signaling or target validity.
- tool: `opentargets_disease_targets`
- source: https://platform.opentargets.org/disease/MONDO_0005011/associations
- quote (verified against tool result): "Top 12 by aggregate evidence score:"

### CELEST publication identified; outcome data unavailable  `find-0031`

The PubMed search identifies the 2020 randomized CELEST trial publication, but the returned record contains only its title and bibliographic details. It provides no induction or maintenance outcome rates, safety event counts, or authors’ conclusions, so it cannot establish whether JAK1 is a valid Crohn disease target.

- score: 0.95
- review: The search excerpt identifies the 2020 CELEST trial publication but provides no outcome or safety data, supporting the claim that this excerpt cannot establish target validity.
- tool: `pubmed_search`
- source: https://pubmed.ncbi.nlm.nih.gov/?term=NCT02365649+OR+NCT02782663
- quote (verified against tool result): "Efficacy and Safety of Upadacitinib in a Randomized Trial of Patients With Crohn's Disease."

### opentargets_disease_targets result for: Summarize published evidence that JAK1 signaling contributes to intest  `find-0011`

Crohn disease (MONDO_0005011) has 6355 associated targets. Top 25 by aggregate evidence score:
   1. NOD2         0.773  nucleotide binding oligomerization domain containing 2
   2. IL12B        0.744  interleukin 12B
   3. ITGA4        0.724  integrin subunit alpha 4
   4. TYK2         0.691  tyrosine kinase 2
   5. JAK2         0.687  Janus kinase 2
   6. IL10         0.642  interleukin 10
   7. TNF          0.624  tumor necrosis factor
   8. IL23A        0.611  interleukin 23 subunit alpha
   9. NR3C1        0.610  nuclear receptor subfamily 3 group C member 1
  10. ITGB7        0.599  integrin subunit beta 7
  11. IL12A        0.599  interleukin 12A
  12. IL23R        0.583  interleukin 23 receptor
  13. PPAT         0.577  phosphoribosyl pyrophosphate amidotransferase
  14. JAK1         0.564  Janus kinase 1
  15. TNFSF15      0.561  TNF superfamily member 15
  16. ITGB1        0.560  integrin subunit beta 1
  17. JAK3         0.559  Janus kinase 3
  18. GPR35        0.543  G protein-coupled receptor 35
  19. PTPN22       0.530  protein tyrosine phosphatase non-receptor type 22
  20. LACC1        0.523  laccase domain multifunctional purine nucleosidase 1
  21. IL2RA        0.

- score: 0.91
- review: The Open Targets result places JAK1 14th among Crohn disease associated targets with a score of 0.564, supporting an association signal but not establishing drug-target validity.
- tool: `opentargets_disease_targets`
- source: https://platform.opentargets.org/disease/MONDO_0005011/associations

### Completed phase II long-term study  `find-0019`

NCT02782663 is listed as a completed phase II long-term upadacitinib study (AbbVie; n=107; started 2016-05). Its returned description concerns repeated administration and long-term efficacy, safety, and tolerability; no maintenance efficacy outcomes or authors’ conclusions were provided.

- score: 0.90
- review: The cited trial listing supports that NCT02782663 was a completed phase II long-term upadacitinib study in Crohn disease, while the claim appropriately makes no efficacy conclusion.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/study/NCT02782663
- quote (verified against tool result): "A Study to Evaluate the Long-Term Efficacy, Safety, and Tolerability of Repeated Administration of Upadacitinib"

### CELEST extension publication  `find-0024`

A 2022 publication is listed with the conclusion in its title that upadacitinib was efficacious and well tolerated over 30 months in patients with Crohn’s disease. The search result does not provide outcome rates, safety event counts, or the authors’ full conclusions.

- score: 0.89
- review: The excerpt lists the 2022 CELEST extension publication with a title reporting upadacitinib efficacy and tolerability over 30 months, and identifies upadacitinib as a JAK1 inhibitor in a related study title.
- tool: `pubmed_search`
- source: https://pubmed.ncbi.nlm.nih.gov/34968730/
- quote (verified against tool result): "Upadacitinib Was Efficacious and Well-tolerated Over 30 Months in Patients With Crohn's Disease in the CELEST Extension Study."

### Phase 2 induction trial completed  `find-0037`

ClinicalTrials.gov search lists NCT02365649 as a completed phase 2, placebo-controlled induction study of upadacitinib in Crohn disease, with 220 participants. The returned record does not report induction efficacy or safety results.

- score: 0.88
- review: The excerpt supports the completed phase 2 status, induction study design, and 220 participants, while reporting no efficacy or safety results.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/study/NCT02365649
- quote (verified against tool result): "NCT02365649 [PHASE2] COMPLETED"

## Expert adjudications

_Latest valid ruling per challenge is applied in the dossier; earlier rulings remain in this log._

- `adj-0041` **narrow** `find-0033` — Narrow the tolerability claim: the 30-month CELEST extension does not remove the class boxed warning; carry the FDA label warnings as a safety qualification. _(reviewer: Live validation reviewer)_

## Other review decisions

- **defer** `find-0008` openfda_label result for: Summarize clinical trial results for upadacitinib, a JAK1-selective in — The excerpt identifies upadacitinib as a JAK inhibitor and reports serious warnings, but does not establish JAK1 selectivity or Crohn disease trial results.
- **defer** `find-0009` pubmed_search result for: Find genetic association evidence linking JAK1 variation or expression — The search summary reports hits but provides no cited study or excerpt showing that JAK1 variation or expression is associated with Crohn disease.
- **defer** `find-0010` gwas_catalog_associations result for: Find genetic association evidence linking JAK1 variation or expression — the tool ran but matched nothing — an empty result is informative, not a finding; re-query with different terms before claiming this
- **defer** `find-0012` pubmed_search result for: Summarize clinical trial results for upadacitinib, a JAK1-selective in — The search results show upadacitinib studies in Crohn disease but provide no trial outcomes establishing whether JAK1 is a valid drug target.
- **defer** `find-0014` Published long-term extension report — The excerpt does not show PMID 30663107 or support the stated title and lack of efficacy conclusions.
- **defer** `find-0016` pubmed_search result for: Summarize clinical trial results for JAK1-selective inhibitors in Croh — The search listing supports that relevant upadacitinib studies exist, but it provides no trial outcomes to assess whether JAK1 is a valid Crohn disease target.
- **defer** `find-0025` CELEST long-term study status — The excerpt does not show NCT02782663 or substantiate its phase, status, participant count, or lack of posted outcomes and safety findings.
- **reject** `find-0013` Phase II trial precedent — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0017` pubmed_search result for: Summarize clinical trial results for JAK1-inhibiting drugs that also t — The hit count and PMID are asserted without a supporting source excerpt, and they do not establish whether JAK1 is a valid Crohn disease drug target.
- **reject** `find-0022` pubmed_search result for: Find genetic association evidence linking JAK1 variation or expression — The excerpt lists search results but provides no evidence linking JAK1 variation or expression to Crohn disease.
- **reject** `find-0028` IL-6 receptor pathway hit is outside Crohn disease — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0035` pubmed_search result for: Find genetic association evidence linking JAK1 variation or expression — The cited search result concerns a CSF3R case and provides no evidence about JAK1 as a Crohn disease drug target.
- **reject** `find-0038` Long-term extension trial completed — The excerpt does not show NCT02782663 or support its phase, completion, participant count, or missing-results claims.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
