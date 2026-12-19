# Mycelia run report

**Goal:** Is there clinical evidence that TSLP is a valid drug target for severe asthma?

Cycles: 3 · artifacts: 7 · skills induced: 0 · elapsed: 285.8s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 46 · **Stop reason** cycle limit reached

**Jobs** 9 completed · 0 failed · 0 cancelled · 10 open questions

**Distinct results supporting admitted or deferred claims** 3 · **Repeats skipped** 0 · **Cycles since new data** 1

## Admitted findings

### Phase 3 efficacy  `find-0008`

In NCT03347279, tezepelumab reduced the annual asthma exacerbation rate versus placebo: 0.93 versus 2.10 events per year, with a reported difference of 0.44 (95% CI 0.37 to 0.53; p<0.001). This supports TSLP as a drug target in severe asthma.

- score: 0.99
- review: The cited Phase 3 results report a significantly lower annual exacerbation rate with tezepelumab than placebo in severe uncontrolled asthma, supporting TSLP as a drug target.
- tool: `clinicaltrials_results`
- source: https://clinicaltrials.gov/study/NCT03347279
- quote (verified against tool result): "difference 0.44, 95% CI 0.37 to 0.53, p=<0.001"

### FDA indication  `find-0009`

The label states TEZSPIRE is indicated as add-on maintenance treatment for adults and pediatric patients aged 12 years and older with severe asthma, supporting the TSLP–severe asthma hypothesis.

- score: 0.99
- review: The label indicates tezepelumab, identified as a TSLP blocker, for add-on maintenance treatment of severe asthma in adults and patients aged 12 years and older.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=60f0aa03-ad25-4d48-80ce-7fcfa76f325f
- quote (verified against tool result): "indicated for the add-on maintenance treatment of adult and pediatric patients aged 12 years and older with severe asthma"

### Tezepelumab targets TSLP  `find-0010`

The label identifies tezepelumab as a TSLP blocker, providing the target link between the approved drug and the severe asthma indication.

- score: 0.99
- review: The label explicitly identifies tezepelumab as a TSLP blocker that binds TSLP.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=60f0aa03-ad25-4d48-80ce-7fcfa76f325f
- quote (verified against tool result): "Tezepelumab-ekko is a thymic stromal lymphopoietin (TSLP) blocker"

## Other review decisions

- **defer** `find-0016` Tezepelumab reduced oral corticosteroid use — The excerpt supports the favorable primary outcome and termination status, but does not give slow recruitment as the reason for termination or establish that termination did not reflect a missed endpoint.
- **reject** `find-0011` Safety reporting is limited in the retrieved trial summary — The excerpt contains efficacy outcomes but does not support the claims about adverse-event counts, comparative safety reporting, or the label.
- **reject** `find-0019` Tezepelumab reduced asthma exacerbations — no tool call produced this — model assertion, not a retrieved fact
- **reject** `find-0020` Airway explant evidence identifies stromal cells — no tool call produced this — model assertion, not a retrieved fact

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
