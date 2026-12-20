# Mycelia run report

**Goal:** Is there clinical evidence that C5 is a valid drug target for paroxysmal nocturnal hemoglobinuria?

Cycles: 2 · artifacts: 2 · skills induced: 0 · elapsed: 130.9s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 20 · **Stop reason** cycle limit reached

**Usage by stage**

| Stage | Model calls | Tokens in | Tokens out | Source calls |
|---|---:|---:|---:|---:|
| work | 14 | 417,479 | 4,764 | 10 |
| plan | 2 | 22,387 | 887 | 0 |
| review | 2 | 22,343 | 367 | 0 |
| conclude | 2 | 21,617 | 617 | 0 |
| evidence_check | 0 | 0 | 0 | 2 |
| total | 20 | 483,826 | 6,635 | 12 |

Run time 131s

**Jobs** 4 completed · 0 failed · 0 cancelled · 6 open questions

**Distinct results supporting admitted or deferred claims** 2 · **Repeats skipped** 0 · **Cycles since new data** 0

## Research brief

> Is there clinical evidence that C5 is a valid drug target for paroxysmal nocturnal hemoglobinuria?

_read by the target validity template (no planner call) · brief-v1_

| Field | Value | From |
|---|---|---|
| Decision | Is C5 a valid drug target for paroxysmal nocturnal hemoglobinuria: supported, not supported or unclear? | question |
| Target | C5 | question |
| Disease | paroxysmal nocturnal hemoglobinuria | question |
| Population | people with the disease, any age, unless a source says otherwise | assumption |
| Mechanism | drugs acting on C5, or on a complex that contains it | assumption |
| Comparison | standard of care or placebo, as each trial defines it | assumption |
| Region | any region; approvals from FDA or EMA count | assumption |
| Evidence up to | 2026-12-19 | assumption |

**Assumptions**

- No population was named, so evidence in any patient group counts.
- No region was named, so an FDA or EMA approval counts.
- Evidence published up to the run date (2026-12-19) counts.
- "C5" is read as an HGNC gene symbol for a human protein.

**Required checks**

- Approved drugs acting on C5 for paroxysmal nocturnal hemoglobinuria (ChEMBL mechanisms and indications)
- Phase 2 and 3 trials of drugs on C5 in paroxysmal nocturnal hemoglobinuria: outcome and whether results were posted
- Failed or stopped programmes, and why they stopped (efficacy, safety or business)
- Safety or regulatory problems that block an otherwise working drug

## Conclusion

**Supported.** Eculizumab’s label has a PNH indication, supporting C5 as a clinical drug target for this disease [find-0009]. The phase 3 switch trial favored pegcetacoplan on hemoglobin, but it did not test initiating C5-directed treatment and does not negate the PNH indication; the meningococcal infection warning is a safety limitation, not a reported blocking problem [find-0007, find-0009].

- evidence for: `find-0009`
- evidence against: `find-0007`
- strongest evidence for: none found
- strongest evidence against: none found
- evidence status: No evidence record was found.
- missing: lookup failed: chembl_drug_mechanisms: HttpError: HTTP 400 for https://www.ebi.ac.uk/chembl/api/data/target/search?q=C5&format=json&limit=20 {"error_message": "Search query too short"}
- Review: The findings state that eculizumab has a PNH indication and describe a safety warning and a switch-trial result, but report no blocking problem for C5-directed treatment in PNH.

## Admitted findings

### Boxed warning for serious meningococcal infections  `find-0009`

The eculizumab label carries a boxed warning that complement inhibition increases the risk of serious meningococcal infection, with life-threatening and fatal infections reported. This is a material safety limitation for C5-directed treatment of PNH and requires a safety strategy; it qualifies the target’s clinical viability without negating the label’s PNH indication.

- score: 0.98
- review: The cited label directly identifies serious, life-threatening, and fatal meningococcal infections as a risk of eculizumab products, which bind C5 and are indicated for PNH, supporting a material safety qualification.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=002f9748-b0e8-4b6e-a38b-56930a839491
- quote (verified against tool result): "increase the risk of serious infections caused by Neisseria meningitidis"

### Phase 3 switch trial favored pegcetacoplan over eculizumab for hemoglobin  `find-0007`

NCT03500549 was completed with results posted. In the randomized comparison, the primary hemoglobin outcome favored pegcetacoplan-to-pegcetacoplan over eculizumab-to-pegcetacoplan: difference 3.84 g/dL (95% CI 2.33 to 5.34; p<0.0001). This qualifies C5 as a PNH target because it shows a benefit for switching from the C5 inhibitor eculizumab to pegcetacoplan, but the trial does not establish the efficacy of initiating C5-directed treatment.

- score: 0.92
- review: The posted Phase 3 results directly support the hemoglobin advantage for continued pegcetacoplan over switching from eculizumab, providing relevant evidence that qualifies C5 as a PNH target without claiming to test C5 treatment initiation.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT03500549
- quote (verified against tool result): "difference 3.84, 95% CI 2.33 to 5.34, p=<0.0001"

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
