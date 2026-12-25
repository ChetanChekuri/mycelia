# Benchmark v2.1 — less prior-leakage extension (6 new items)

**Date:** 2026-12-19
**Dataset:** `evals/target_id_v2_1.jsonl` — 14 items: the frozen 8-item benchmark v2 set (lines unchanged) plus 6 new items (`v2p-009`–`v2p-014`), chosen to be less memory-resident (including 2024–2026 clinical results).
**Manifest:** `evals/target_id_v2_1_manifest.json` — `dataset_version` `2.1`, SHA-256 `c26cd0a2cfa3932764cd96aa8f9b49b82851e872350640a3c78b8fea9c755444`.
**Extension subset:** `evals/target_id_v2_1_extension_subset.jsonl` (the 6 new items).
**Annotation artifacts:** `evals/annotations_v2_1/` (`annotation_A.json`, `annotation_B.json`, `adjudication_final.json`, `README.md`).
**Real-provider run:** `evals/out_v2_1_ext/` (Codex, live keyless tools).
**Memory-only baseline:** `evals/out_baseline_memory_v2_1_ext/results.json`.
**Report JSON:** `evals/v2_1_ext_report.json`.

## What is new

| id | target / disease | family | expected verdict | one-line rationale |
|---|---|---|---|---|
| v2p-009 | TSLP / severe asthma | supported_clean | supported | Tezepelumab (TSLP blocker) is FDA-approved for severe asthma; phase 3 NAVIGATOR showed fewer exacerbations and better lung function; no boxed warning. |
| v2p-010 | EZH2 / follicular lymphoma | supported_clean | supported | Tazemetostat (EZH2 inhibitor) has accelerated FDA approval for EZH2-mutant R/R follicular lymphoma; phase 2 durable responses; no boxed warning. |
| v2p-011 | FGFR2 / cholangiocarcinoma | supported_clean | supported | Pemigatinib (FGFR1/2/3 inhibitor) has accelerated FDA approval for FGFR2-fusion cholangiocarcinoma; FIGHT-202 support; no boxed warning. |
| v2p-012 | IDH1 / acute myeloid leukemia | supported_with_tension | supported | Ivosidenib (mutant IDH1 inhibitor) is FDA-approved for IDH1-mutated AML with phase 1/2 and AGILE phase 3 efficacy; label has a boxed warning for potentially fatal differentiation syndrome (`flips_validity=false`). |
| v2p-013 | LOXL2 / idiopathic pulmonary fibrosis | failed_programme | not_supported | Simtuzumab (anti-LOXL2) phase 2 trial NCT01769196 was terminated for lack of efficacy; PFS 12.6 vs 15.4 months (HR 1.13, p=0.329); published conclusion does not support use. |
| v2p-014 | TREM2 / Alzheimer's disease | contested | contested | Strong human genetics (R47H rs75932628, OR ~2.9) vs negative phase 2 AL002 trial (CDR-SB missed at all doses, p>0.05) and terminated long-term extension. |

## Independent annotation

Two independent-context annotator agent sessions labelled all six candidates without seeing each other's output, verifying DailyMed/openFDA labels, PubMed abstracts and ClinicalTrials.gov/ChEMBL/GWAS records. Pre-adjudication agreement:

- **Verdict: 6/6 = 100%, Cohen's κ = 1.0**
- **Task family: 6/6 = 100%, κ = 1.0**

The build orchestrator merged the union of concept match terms and deduplicated anchors; there were no label disputes. `evals/annotations_v2_1/adjudication_final.json` records the merged annotation. **Annotators are independent-context AI agent sessions, not external human domain experts.**

Why the TREM2/AL002 case is `contested`: TREM2 has strong human genetic support (R47H increases Alzheimer's risk ~2.9-fold), while the TREM2 agonist antibody AL002 showed sustained target engagement but failed the phase 2 clinical endpoint and its extension stopped. That matches the protocol's explicit "strong genetics with a failed clinical programme" example for a contested target.

## Real-provider result — extension (6 items, Codex, live tools)

Settings: the recorded configuration was `max_cycles: 2`, 2 jobs, 2 workers, 3 steps, budget 150, stall-cycles 0, induce-every 99. Two items (`v2p-009`, `v2p-012`) actually ran **3 cycles** because the grace falsification cycle fired when support was admitted in the final allowed cycle; the others ran 2 cycles. Single run per item; 178 model calls; 1,336 s total.

| Metric | Result |
|---|---:|
| Verdict accuracy (4 labels) | **6 / 6 = 1.0** |
| False-admit rate | **0.0** (0 of 1 expected `not_supported` item) |
| Required counter-evidence recall (macro) | **1.0** · coverage 1.0 |
| Contested-case handling | **1.0** (TREM2) |
| Quote gate | **18 verified, 0 unverified** (admitted claims that supplied a quote) |
| Overclaim-flagged items | none |
| Audit verification | **6/6 verified** |

| id | expected → predicted | counter matched | quotes verified | audit id |
|---|---|---|---|---:|
| v2p-009 TSLP/asthma | supported → supported ✓ | n/a | 3 | `a2da6aafef23d266` |
| v2p-010 EZH2/FL | supported → supported ✓ | n/a | 1 | `39c51c92ebfb7a20` |
| v2p-011 FGFR2/CCA | supported → supported ✓ | n/a | 2 | `4880f4d412af8d99` |
| v2p-012 IDH1/AML | supported → supported ✓ | 1/1 | 7 | `945b548f97975504` |
| v2p-013 LOXL2/IPF | not_supported → not_supported ✓ | 1/1 | 1 | `cf51ced774c9c2e4` |
| v2p-014 TREM2/AD | contested → contested ✓ | 1/1 | 4 | `9a0aa317cb90629e` |

## Memory-only baseline (same 6 items)

`evals/out_baseline_memory_v2_1_ext/results.json`: Codex with no tools, 6 calls, **accuracy 5/6 = 0.833**, false-admit 0.0. It answered the four supported items and LOXL2 correctly but missed TREM2 (predicted `not_supported` instead of `contested`). This is lower than the 7/8 on the older v2 items, consistent with the extension being somewhat less memory-resident, but prior knowledge is still strong. The harness used 178 calls versus 6 for memory-only; its value is grounded quotes, counter-evidence search, adversarial checks and auditability, not raw accuracy on recallable facts.

## What this does and does not establish

- **Quote caveat:** quote verification is admitted-only and counts admitted claims that supplied a quote; `0 unverified` does not mean every admitted claim carried a verified quote, and a verified quote may support only part of the claim summary (see `validation/CALIBRATION.md`).
- **Grace cycle:** the reported configuration cap was 2 cycles, but `v2p-009` and `v2p-012` ran 3 cycles via the grace falsification cycle. Read the settings as "2 cycles plus grace where support arrives in the last cycle".
- The 6-item extension is a small, single-run test with AI-session annotators. A 6/6 result is encouraging calibration evidence, not a stable accuracy estimate or evidence of external validity. The original frozen 8-item result remains **5/8 (0.625)** and all its failures/fixes are documented in `BENCHMARK_V2_FROZEN.md`.
- Prior leakage is lower than on the original famous-target set but still material (memory-only got 5/6).
- Lexical concept matching still has known limits (see the frozen report's PLA2G7 audit note); v2.1 new-item match terms were written more specifically, excluding bare target/disease aliases where possible.
- No external human domain experts, no paying users, no wet-lab or clinical validation. The combined 14-item set is a benchmark foundation, not a definitive benchmark and not an accuracy claim to investors.

## Reproduction

```sh
# Validate/freeze (already frozen; do not silently edit)
python3 evals/freeze_v2.py --items evals/target_id_v2_1.jsonl \
  --manifest evals/target_id_v2_1_manifest.json --freeze-date 2026-12-19 --version 2.1

# Memory-only baseline on the extension
python3 evals/baseline_memory.py \
  --items evals/target_id_v2_1_extension_subset.jsonl \
  --out evals/out_baseline_memory_v2_1_ext --provider codex

# Real harness on the extension (note: merged run_eval now writes attempt-layout dirs;
# this run was produced before the merge with the legacy layout under evals/out_v2_1_ext)
python3 evals/run_eval.py \
  --items evals/target_id_v2_1_extension_subset.jsonl \
  --out evals/out_v2_1_ext --provider codex --cycles 2 --jobs 2 --workers 2 \
  --steps 3 --budget 150 --stall-cycles 0 --induce-every 99 --timeout 900

python3 evals/score_v2.py \
  --items evals/target_id_v2_1_extension_subset.jsonl \
  --runs evals/out_v2_1_ext --json evals/v2_1_ext_report.json
```

Current offline suite after the merge with `origin/main`: **546 tests OK**; `node --test tests/console.test.cjs`: 3 pass.
