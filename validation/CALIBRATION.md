# Target-validity calibration validation

**Date:** 2026-12-19
**Question:** *Is JAK1 a valid drug target for Crohn disease?*
**Provider:** `codex` (GPT-6-Luna, high reasoning, ChatGPT plan via local Codex CLI)
**Calibrated run:** [`calibrated-jak1-crohn2/20261219-114232-n3bdff2r/`](calibrated-jak1-crohn2/20261219-114232-n3bdff2r/)
**Audit id:** `c6c594ba71deea61` — verified.

## What changed before the calibrated run

The earlier live run (see [`README.md`](README.md)) produced 3 groups, mostly
bookkeeping qualifications, and never formed a decisive supporting case under
the target. Calibration added:

1. Target-validity seed questions spanning clinical/regulatory proof, failed
   programmes, human genetics, expression/association, tractability and safety.
2. Planner rules keeping the target gene symbol and disease stable and asking
   for outcomes/failures/genetics/liabilities rather than existence checks.
3. Worker claim calibration: `subject` must be the gene symbol, not the drug;
   explicit `supports`/`opposes`/`qualifies`/`context` definitions; bookkeeping
   is rejected as a finding; empty findings plus a note is acceptable.
4. Critic guidance to defer/reject availability bookkeeping.
5. A hard gate that **never admits auto-harvested raw tool output** (deferred,
   not support/context), and no auto-harvest when the worker explicitly returned
   a structured empty `findings` list.
6. New `clinicaltrials_results` tool for posted outcome values and CIs, plus
   `europepmc_abstracts` for clinical workers, and possessive-tolerant
   `openfda_label` indication matching. The label fix is verified by its unit
   test, a live recheck (`matched True`) and this calibrated run; the earlier
   archived live report (`validation/live-jak1-crohn/`) was not regenerated and
   still contains the pre-fix false negative in `find-0033`.

## Calibrated run result

- 2 cycles, 4 completed jobs, 24 model calls, 5 artifacts: 3 admitted, 2 rejected.
- **Opening questions** covered approvals, human genetics, Crohn biology,
  expression, structure/chemical matter and safety liabilities.
- **Clinical worker** called `clinicaltrials_search` → `clinicaltrials_results`
  (NCT03345836) → `openfda_label` (upadacitinib, indication "Crohn disease") →
  `clinicaltrials_results` (NCT02914561), then synthesized findings.
- **Admitted claim `find-0008`** (`supports`): Phase 3 upadacitinib 45 mg
  clinical remission 38.9% vs 21.1% placebo and endoscopic response 34.6% vs
  3.5%, with verified quote `"Upadacitinib 45 mg n=324: 38.9 (95% CI 33.6–44.2)"`.
- **Admitted claim `find-0009`** (`qualifies`): FDA label Crohn indication plus
  boxed warning for serious infections, mortality, malignancy, MACE, thrombosis.
- **Falsification queued** for `find-0008`; cycle 2 injected a redteam job. The
  redteam worker called `openfda_label`, `clinicaltrials_search`,
  `clinicaltrials_results` and `openfda_adverse_events`, returning a verified
  quote and a qualifying safety challenge.
- **Challenge admitted** `find-0012` (`qualifies`, target `find-0008`), conflict
  recorded; the falsification question `q-0011` closed as challenged
  (`job-0004`).
- **Duplicate counter-evidence disclosure:** `find-0012` is not independent of
  `find-0009`. Both are `qualifies` findings from the same `openfda_label` call
  (`drug: upadacitinib`, `indication: Crohn disease`, `limit: 1`) on the same
  DailyMed label, with the same quote and the same `result_hash`
  (`0cef59bfac4106337f7280585a1f8279a1ab71d1ae701ec201dccec47a876797`).
  The 3 admitted claims and 3 verified quotes therefore come from **2 distinct
  results**; the redteam challenge re-fetched the same safety label rather than
  uncovering an independent source. This overstates source independence in the
  rubric's triangulation count.
- **Quote coverage caveat:** the quote gate checks admitted claims; `3/3` quotes
  verified and `quotes_unverified: 0` do not mean every admitted claim supplied
  a complete quote. `find-0008`'s quote supports the remission numbers
  (`Upadacitinib 45 mg n=324: 38.9 (95% CI 33.6–44.2)`), not the endoscopic
  response figures (`34.6% vs 3.5%`) also stated in the claim summary.
- **Dossier:** one group — **JAK1 — Crohn disease** — hypothesis · qualified ·
  36/100; 1 support, 2 qualifications, 1 conflict, 3/3 admitted claims with
  verified quotes from 2 distinct tool results. No overclaiming as
  diligence-ready.

The score remains modest (36/100) because the two-cycle pilot had only two
workers and the literature/genetics jobs returned no grounded finding within the
budget. That is the intended honesty of the rubric: the case is properly grouped
and grounded, but not yet broad enough to be diligence-ready.

## Earlier calibration run (before fixes)

[`calibrated-jak1-crohn/20261219-113157-f9q5ymr9/`](calibrated-jak1-crohn/20261219-113157-f9q5ymr9/)
shows the salvage path auto-harvesting raw `pubmed_search` outputs when a worker
never emitted a findings block (`find-0010`, `find-0012`; each recorded
"auto-harvested, worker never emitted a findings block" and deferred by the
critic). **The earlier wording that an explicit structured empty-findings
response was auto-harvested is not supported by the archived artifacts:** the
events show missing findings blocks, not an explicit empty `findings: []`
response, and no raw tool/worker transcript is stored to settle what the worker
emitted. The explicit-empty guard was added and is covered by
`tests/test_falsification.py::HarvestTests::test_explicit_empty_findings_is_not_auto_harvested`,
but that earlier incident itself remains unverified from the artifacts. The
earlier run also showed that a 2-tool-call budget without result retrieval
produces only bookkeeping; the calibrated run above added
`clinicaltrials_results` and `europepmc_abstracts` access for clinical workers.

## Honest limits of this validation

- **What the run directory holds:** `events.jsonl`, the reports, the dossier and
  `evidence.json`, plus console logs in `validation/logs/`. It does not hold raw
  worker transcripts, worker prompts, the commit hash or the full configuration.
- **Audit scope:** the output below is copied by hand. `--audit` is a
  content-hash check, not a signature and not scientific validation.
- **Provider:** recorded as `codex`. The files alone do not prove which account
  or plan was used.
- **Single run, one question, non-deterministic subscription model:** this is
  validation evidence, not a benchmark or accuracy measurement; live APIs can
  change or rate-limit, and no scientific claim has been externally validated.

## Verification

```text
python3 -m unittest discover -s tests        # passed at the time
python3 -m mycelia --audit validation/calibrated-jak1-crohn2/20261219-114232-n3bdff2r --no-color
  ✓ verified · audit id c6c594ba71deea61 · 3 admitted · 1 groups · 1 conflicts · 0 expert rulings · 1/1 falsification checks closed
```
