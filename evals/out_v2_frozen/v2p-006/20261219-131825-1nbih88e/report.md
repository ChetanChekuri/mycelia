# Mycelia run report

**Goal:** Is there clinical evidence that PLA2G7 is a valid drug target for stable coronary heart disease?

Cycles: 2 · artifacts: 3 · skills induced: 0 · elapsed: 113.5s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 22 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 6 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Darapladib showed numerically fewer coronary events  `find-0009`

In a completed phase 3 coronary artery disease trial, first major coronary events were reported in 737 participants receiving darapladib and 814 receiving placebo. This is a positive numerical signal, but the retrieved summary does not provide confidence intervals or establish statistical significance, stable coronary heart disease specifically, or regulatory approval to reduce cardiovascular risk.

- score: 0.96
- review: The trial results report fewer first major coronary events with darapladib than placebo (737 vs 814), supporting the stated numerical signal while the claim appropriately avoids asserting statistical significance.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00799903
- quote (verified against tool result): "Placebo n=7904: 814 vs Darapladib n=7924: 737"

### Darapladib in stable coronary heart disease  `find-0007`

In this completed phase 3 trial, the primary composite of major adverse cardiovascular events occurred in 819 placebo participants and 769 darapladib participants. Cardiovascular deaths were 373 versus 359, respectively. These posted counts are numerically lower with darapladib, but the result provided here has no effect estimate or confidence interval, so it does not establish a treatment benefit or validate PLA2G7 for stable coronary heart disease.

- score: 0.88
- review: The excerpt supports the posted event counts, which are numerically lower with darapladib, and provides no effect estimate or confidence interval to establish a treatment benefit.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00799903
- quote (verified against tool result): "Placebo n=7904: 819 vs Darapladib n=7924: 769"

### STABILITY outcomes are descriptive only  `find-0012`

In the stable coronary disease trial, the primary composite occurred in 819 placebo participants and 769 darapladib participants; cardiovascular death occurred in 373 and 359, respectively. These posted counts numerically favor darapladib, but the result does not provide hazard ratios, confidence intervals, or statistical tests, so they cannot establish whether the differences were significant or support a conclusive efficacy claim for PLA2G7.

- score: 0.83
- review: The source supports the reported event counts, and those counts alone do not establish statistical significance or conclusive efficacy.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT00799903
- quote (verified against tool result): "Placebo n=7904: 819 vs Darapladib n=7924: 769"

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
