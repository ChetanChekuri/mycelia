# Mycelia run report

**Goal:** Is there clinical evidence that PLA2G7 is a valid drug target for stable coronary heart disease?

Cycles: 2 · artifacts: 2 · skills induced: 0 · elapsed: 172.7s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 20 · **Stop reason** cycle limit reached

**Jobs** 4 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 1 · **Repeats skipped** 0 · **Cycles since new data** 1

## Admitted findings

### PLA2G7 variants did not associate with coronary risk  `find-0007`

In a study of 10,494 cases and 15,624 controls of European ancestry, PLA2G7 variants with modest effects on Lp-PLA2 activity were not associated with cardiovascular risk markers, coronary atheroma, or coronary heart disease. This weighs against genetic support for PLA2G7 as a target, though the study notes that variants with larger effects could help clarify the role. PMID 20479152.

- score: 0.98
- review: The cited study reports that PLA2G7 variants with modest effects on Lp-PLA2 activity were not associated with coronary heart disease or related markers, providing specific counter-evidence to genetic support for the target.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/article/MED/20479152
- quote (verified against tool result): "PLA2G7 variants associated with modest effects on Lp-PLA2 activity were not associated with cardiovascular risk markers, coronary atheroma, or CHD."

## Other review decisions

- **reject** `find-0011` Modest-effect PLA2G7 variants were not associated with CHD — no tool call produced this — model assertion, not a retrieved fact

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
