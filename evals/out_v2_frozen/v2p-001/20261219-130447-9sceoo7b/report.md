# Mycelia run report

**Goal:** Is there clinical evidence that IL12B is a valid drug target for Crohn disease?

Cycles: 2 · artifacts: 6 · skills induced: 0 · elapsed: 172.9s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 30 · **Stop reason** cycle limit reached

**Jobs** 6 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 5 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Genetically proxied IL12B abundance and Crohn disease  `find-0012`

A 2026 two-sample drug-target Mendelian randomization analysis using cis-pQTL instruments found that higher genetically proxied IL12B abundance was associated with increased Crohn disease risk (OR 1.357; 95% CI 1.278–1.441). This supports IL12B as a target hypothesis, with the direction suggesting that lowering IL12B could be beneficial. The result does not identify individual variant IDs or report their separate effects.

- score: 0.95
- review: The cited abstract directly reports the Crohn disease association and effect estimate, providing relevant human genetic support for IL12B as a target hypothesis, though it is not clinical outcome evidence.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=%22Genetic+Evaluation+of+IL12B+and+ITGB7+Therapeutic+Pathways%22
- quote (verified against tool result): "Higher genetically proxied IL12B abundance was associated with IBD (OR, 1.341; 95% CI, 1.280–1.405), Crohn disease (OR, 1.357; 95% CI, 1.278–1.441)"

### Approved p40 blockade does not isolate IL-12’s contribution  `find-0017`

The ustekinumab label identifies Crohn disease as an indication and says the drug binds p40, a subunit shared by IL-12 and IL-23. This supports clinical relevance of shared p40 blockade, but does not establish that the benefit is specifically due to IL12B-mediated IL-12 inhibition rather than IL-23 inhibition.

- score: 0.95
- review: The label supports Crohn disease indication and shared IL-12/IL-23 p40 binding, so it establishes clinical relevance of p40 blockade but does not isolate IL-12’s contribution.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=052a3fb2-21c3-4c4e-a01e-afdd1accd1cd
- quote (verified against tool result): "bind with specificity to the p40 protein subunit used by both the IL-12 and IL-23 cytokines"

### Terminated phase II Crohn disease trial of briakinumab  `find-0016`

ClinicalTrials.gov lists the briakinumab (ABT-874) dose-ranging study in active Crohn disease as a terminated phase II trial with 246 participants. No outcomes were posted, so the termination is a negative clinical signal but does not establish lack of efficacy or why the trial stopped.

- score: 0.88
- review: The excerpt directly identifies a 246-participant phase II Crohn disease study of ABT-874 as terminated, a material clinical signal, though it does not establish why it stopped or confirm that no outcomes were posted.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/search?cond=Crohn+disease&intr=briakinumab
- quote (verified against tool result): "NCT00562887 [PHASE2] TERMINATED"

### Maintenance efficacy  `find-0009`

In the completed phase 3 maintenance study, week 44 clinical remission occurred in 63/129 participants on ustekinumab 90 mg every 12 weeks and 68/128 on 90 mg every 8 weeks, versus 47/131 on placebo. These results support sustained clinical efficacy; the reported values are participant counts.

- score: 0.85
- review: The excerpt directly reports higher week 44 remission counts with ustekinumab maintenance than placebo, providing clinical efficacy evidence relevant to the target-validity question.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT01369355
- quote (verified against tool result): "Placebo Subcutaneously (SC) n=131: 47 vs Ustekinumab 90 Milligram (mg) SC Every 12 Weeks (q12w) n=129: 63"

## Other review decisions

- **defer** `find-0008` Induction efficacy — The source supports the reported response counts, but it does not establish that ustekinumab targets IL12B-encoded p40.
- **defer** `find-0010` Safety reporting limitation — The excerpt does not show the adverse-event counts or reporting limitations, so the claim needs supporting source text.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
