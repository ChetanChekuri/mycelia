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
   `openfda_label` indication matching.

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
  recorded; job closed as challenged.
- **Dossier:** one group — **JAK1 — Crohn disease** — hypothesis · qualified ·
  36/100; 1 support, 2 qualifications, 1 conflict, 3/3 admitted claims with
  verified quotes. No overclaiming as diligence-ready.

The score remains modest (36/100) because the two-cycle pilot had only two
workers and the literature/genetics jobs returned no grounded finding within the
budget. That is the intended honesty of the rubric: the case is properly grouped
and grounded, but not yet broad enough to be diligence-ready.

## Earlier calibration run (before fixes)

[`calibrated-jak1-crohn/20261219-113157-f9q5ymr9/`](calibrated-jak1-crohn/20261219-113157-f9q5ymr9/)
exposed that an explicit structured empty-findings response was still being
auto-harvested into artifacts. That was fixed in `Worker._harvest` and covered by
`tests/test_falsification.py::HarvestTests::test_explicit_empty_findings_is_not_auto_harvested`.
It also showed that a 2-tool-call budget without result retrieval produces only
bookkeeping; the calibrated run above added `clinicaltrials_results` and
`europepmc_abstracts` access for clinical workers.

## Verification

```text
python3 -m unittest discover -s tests        # 284 tests OK
python3 -m mycelia --audit validation/calibrated-jak1-crohn2/20261219-114232-n3bdff2r --no-color
  ✓ verified · audit id c6c594ba71deea61 · 3 admitted · 1 groups · 1 conflicts · 0 expert rulings · 1/1 falsification checks closed
```
