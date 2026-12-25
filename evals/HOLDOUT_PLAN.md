# Holdout plan (historical; superseded by the actual 20-item holdout)

> **Status: historical plan, not implemented as written.** This 100-question,
> fixed-seed plan was never built and must not be cited as the benchmark that
> exists. The actual holdout is the 20-item `evals/target_id_v2_holdout.jsonl`
> (7 supported, 7 not_supported, 6 unclear; source-checked and AI-annotated, not
> the founder/scientist-reviewed 100-item plan below), documented in
> `validation/BENCHMARK_HOLDOUT_20.md`. That 20-item set has now been used for
> failure analysis and post-run prompt fixes, so it is burned/contaminated for
> future tuning. The 100+ item benchmark remains a future plan; the rules below
> are kept as an advance protocol only and were not applied to the 20-item set
> (which used fewer items, no fixed 40/30/30 mix, and no external scientist
> review).

The holdout is the final test. It is built once, frozen, and never used for tuning.
Session 14 builds it. This file fixes the rules in advance so they cannot drift
toward what Mycelia already does well.

## Rules
- **100 new questions.** None may share a target and disease pair with v1, v2 or
  `dev_v1.jsonl`, and none may be a paraphrase of a development question.
- **Label mix fixed in advance:** about 40 supported, 30 not supported and 30 unclear.
  The final count is reported, whatever it turns out to be.
- **Category mix:** 20 easy, 20 ambiguous (mixed regulators, benefit with a blocker,
  ambiguous names), 20 negative (failed phase 2 or 3, implausible pairs), 20 recent
  (evidence dated after 1 July 2025) and 20 obscure (rare diseases, less familiar
  gene symbols).
- **Choosing pairs:** candidates come from ChEMBL indications (max_phase_for_ind 2
  to 4) and ClinicalTrials.gov phase 2 and 3 studies with posted results, sampled
  with a fixed random seed. Implausible pairs are made by swapping diseases between
  unrelated targets. Nobody looks at any harness output while choosing questions.
- **Labels:** use the rubric in `evals/README.md`. Each item needs:
  - at least one checked source (a PMID with a short quote, an NCT id with its
    status, a ChEMBL field or a regulator URL);
  - an as-of date;
  - an adjudication note.
  
  Haiku agents fetch the sources and the lead decides the labels. The founders'
  scientist reviewer then checks every label, and a disagreement is settled by the
  reviewer.
- **Freezing:** the file is committed with its sha256 written in this plan and in
  HANDOFF.md. Any later change gives a new version, and the earlier results stay
  tied to the earlier sha256.
- **Use:** each configuration runs the holdout once. Results are reported with their
  denominators and the paired table from `score.py`. No setting is chosen after
  seeing holdout results.
