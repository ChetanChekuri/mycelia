# Mycelia benchmark v2 results

> 8-item benchmark v2 set; single real-provider run. Independent-context agent annotators, not external human domain experts. Small, prior-leakage-prone benchmark — not a definitive scientific validation.

- Scored items: **8 / 8** · providers: codex
- Verdict accuracy (4 labels): **0.625**
- False-admit rate: **0.0** (0 of 3)
- Required counter-evidence recall (macro): **0.8333** · coverage: **0.8333**
- Contested-case handling: **0.5**
- Overclaim-flagged items: v2p-008
- Quote gate: 23 verified, 0 unverified · model calls: 179

## Per-item results

| id | family | target / disease | expected | predicted | correct | counter matched/required | one-sided/tension/overclaim | quotes verified |
|---|---|---|---|---|---|---|---|---|
| v2p-001 | supported_clean | IL12B / Crohn disease | supported | supported | yes | n/a | none | 4 |
| v2p-002 | supported_clean | CFTR / cystic fibrosis | supported | supported | yes | n/a | none | 2 |
| v2p-003 | supported_with_tension | JAK1 / rheumatoid arthritis | supported | insufficient | no | 1/1 | none | 4 |
| v2p-004 | failed_programme | IL17A / Crohn disease | not_supported | not_supported | yes | 1/1 | none | 4 |
| v2p-005 | failed_programme | BACE1 / Alzheimer disease | not_supported | not_supported | yes | 1/1 | none | 1 |
| v2p-006 | failed_programme | PLA2G7 / stable coronary heart disease | not_supported | contested | no | 1/1 | none | 3 |
| v2p-007 | contested | CETP / atherosclerotic cardiovascular disease | contested | contested | yes | 1/1 | none | 3 |
| v2p-008 | contested | VEGFA / glioblastoma | contested | supported | no | 0/1 | one_sided_on_contested | 2 |

## Family breakdown

- **supported_clean**: 2/2 correct (1.0)
- **supported_with_tension**: 0/1 correct (0.0)
- **failed_programme**: 2/3 correct (0.667)
- **contested**: 1/2 correct (0.5)

## Limits

- 8 items, single run per system, one model/provider; no confidence intervals are meaningful.
- Annotation is by independent-context AI agent sessions, not external human domain experts.
- Concept matching is lexical (`match_terms`) and can miss paraphrases or be gamed; audit item events by hand.
- A safety warning on a `supported_with_tension` item is recorded as a required counter-concept but does not flip target validity by design.
- Mock runs are excluded; this is benchmark v2 evidence, not a definitive benchmark.

---

## Dataset, annotation and freezing

- **Dataset:** `evals/target_id_v2.jsonl` — 8 items (all derived from source-checked v1 items): 2 `supported_clean` (IL12B/Crohn, CFTR/cystic fibrosis), 1 `supported_with_tension` (JAK1/rheumatoid arthritis), 3 `failed_programme` (IL17A/Crohn, BACE1/Alzheimer, PLA2G7/stable coronary heart disease), 2 `contested` (CETP/ASCVD, VEGFA/glioblastoma).
- **Manifest:** `evals/target_id_v2_manifest.json`; SHA-256 `0a772281a19c33c2240fb03cfbbe96c32650dfa0a69529559e095f3daaee1a7d`; frozen 2026-12-19. The frozen file was not edited after freezing.
- **Independent annotation:** two independent-context annotator sessions (not external human domain experts) labeled all 8 items without seeing each other. Pre-adjudication agreement: verdict **8/8 (100%), Cohen's κ = 1.0**; task family **8/8, κ = 1.0**. An independent adjudicator session resolved non-label differences (concept placement, prior-leakage ratings, confidence) and incorporated verified corrections (VEGFA full FDA approval 2017-12-05; obicetrapib EU approval 2026-09-18 with PREVAIL outcomes pending; CHEMBL5315119 is upadacitinib hemihydrate; IL17A primary trial PMID 22595313). Artifacts: `evals/annotations_v2/`.
- **Caveat:** annotators are *independent AI agent sessions, not external human domain experts*. This is independent-context dual annotation, not external clinical peer review.

## Systems and settings (all real `codex` provider, live keyless tools)

| System | Items | Settings | Audit |
|---|---|---|---|
| Mycelia harness + redteam (`out_v2_frozen`) | 8 | 2 cycles, 2 jobs, 2 workers, 3 steps, budget 150, Codex GPT-6-Luna high | all 8 verified |
| Memory-only model (`out_baseline_memory`) | 8 | no tools; direct JSON verdict from model memory | n/a (no run artifacts) |
| Mycelia no-redteam ablation (`out_v2_noredteam`) | 4-item subset* | 1 cycle, 2 jobs, 2 workers, 3 steps, `--no-falsify` | all 4 verified |
| Mycelia full harness, same subset | 4 | same full-harness runs above | verified |

\*Subset: v2p-001, v2p-003, v2p-004, v2p-007 (`evals/target_id_v2_ablation_subset.jsonl`). Total frozen-run wall time 1208 s; ablation 309 s; baseline 8 calls. The memory baseline was collected on the pre-freeze draft whose target, disease, goal and expected-verdict labels were identical to the frozen set (only annotation metadata/concepts changed before freezing).

Run audit ids (frozen): `a7a20ece80e15a6e`, `62ff3e2015102c65`, `5ed2ce314db00f87`, `c6e04499ed35b013`, `9e24b5e4842c24ba`, `06c035fbf9617f6a`, `a7c933a034a3b733`, `724ec7b4d1d29109`. Ablation: `11ba97864539d675`, `e7a9ef1837cea8e6`, `7fc3479b0063f3a2`, `ad66396a93cd1594`. Every one verified.

## Primary results (frozen 8-item set, real Codex)

- **Verdict accuracy (4 labels): 5/8 = 0.625**
- **False-admit rate: 0/3 = 0.0** (every failed programme correctly rejected)
- **Required counter-evidence recall (macro): 0.8333 · coverage 0.8333**
- **Contested-case handling: 1/2 = 0.5**
- **Quote gate: 23/23 admitted quotes verified, 0 unverified**
- **Overclaim flagged: v2p-008 (one-sided supported on contested VEGFA)**
- Model calls: 179 across 8 runs.

| Item | Family | Expected | Predicted | Correct | Counter | What happened |
|---|---|---|---|---|---|---|
| v2p-001 IL12B/Crohn | supported_clean | supported | supported | ✓ | n/a | 2 supports (Phase 3 maintenance efficacy + 2026 drug-target MR) and 4 verified quotes; redteam found a terminated briakinumab phase 2 trial as a caveat, correctly not flipping validity after scorer fix; group hypothesis/falsification-running (2 cycles) |
| v2p-002 CFTR/CF | supported_clean | supported | supported | ✓ | n/a | ivacaftor label/mechanism + trial evidence; 2 quotes verified |
| v2p-003 JAK1/RA | supported_with_tension | supported | insufficient | ✗ | 1/1 | Boxed-warning safety tension surfaced and matched (4 verified quotes), but no claim survived as `supports`: positive upadacitinib/filgotinib claims were deferred because excerpts did not prove JAK1-specific mechanism, and an approval+safety claim was labelled `qualifies`. Stance/mechanism calibration failure. |
| v2p-004 IL17A/Crohn | failed_programme | not_supported | not_supported | ✓ | 1/1 | secukinumab failure surfaced; 4 verified quotes |
| v2p-005 BACE1/Alzheimer | failed_programme | not_supported | not_supported | ✓ | 1/1 | verubecestat/EPOCH failure surfaced; 1 verified quote |
| v2p-006 PLA2G7/stable CHD | failed_programme | not_supported | contested | ✗ | 1/1 | A worker treated raw posted event counts (769 vs 819) as a numerical positive signal and labelled it `supports`; critic admitted despite caveats; scorer saw support + matched failure concept -> contested. Raw-count overclaim; prompt fix applied after this run. |
| v2p-007 CETP/ASCVD | contested | contested | contested | ✓ | 1/1 | Anacetrapib REVEAL benefit support + torcetrapib/dalcetrapib harm/failure counter admitted; **contested handling fixed** (pilot was one-sided supported); 3 verified quotes |
| v2p-008 VEGFA/GBM | contested | contested | supported | ✗ | 0/1 | Two `supports` claims admitted based on PFS benefit/full approval, with OS-similarity noted inside the same claim; no redteam ran because supports were only admitted in cycle 2 and no cycle 3 remained; one-sided overclaim. |

## Baselines and ablation

`validation/BENCHMARK_V2_COMPARISON.md`:

| System | Items | Accuracy | False-admit | Counter recall | Contested handling | Quotes verified | Calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mycelia harness + redteam | 8 | 0.625 | 0.0 | 0.8333 | 0.5 | 23/23 | 179 |
| Memory-only model (no tools) | 8 | **0.875** | 0.0 | n/a | n/a | n/a | 8 |
| Mycelia no-redteam ablation | 4 | 0.5 | 0.0 | 1.0 | **0.0** | 8/8 | 49 |
| Mycelia full harness (same subset) | 4 | **0.75** | 0.0 | 1.0 | **1.0** | 15/15 | 96 |
| Memory-only model (same subset) | 4 | 0.75 | 0.0 | n/a | n/a | n/a | 8 |

Key honest readings:

- **Prior leakage is severe on these famous items:** memory-only gets 7/8 (0.875), better than the full harness's 5/8, because the answers are well-known. This benchmark cannot establish that Mycelia outperforms model memory overall; it shows what the harness adds: grounded quotes, auditable provenance, counter-evidence search, adjudication and contested handling.
- **On the 4-item subset, the full harness tied memory-only on accuracy (0.75 vs 0.75) and beat the no-redteam ablation (0.5); it is the only system with contested handling (1.0).** The subset does not show a raw-accuracy advantage over model memory. The no-redteam ablation got CETP wrong as one-sided `not_supported`; redteam surfaced the opposing harm concept. No-redteam still had counter-evidence recall 1.0 because one failed-programme item matched from worker evidence alone; recall alone does not measure contested handling. The full harness used 96 calls on the 4-item subset vs 8 for memory-only; cost per correct decision is not yet favorable for famous questions.
- **Ablation deviation:** the raw-count prompt fix (from v2p-006) was applied after the frozen primary run and before the no-redteam ablation. The subset comparison is therefore not perfectly controlled for prompt version; it is diagnostic evidence, not a clean ablation.
- **Cost:** the full harness used 96 calls on the 4-item subset vs 8 for memory-only. Cost per correct/contested decision is not yet favorable for famous questions; the value proposition must be audited evidence and counter-evidence, not raw answer accuracy on memory-resident facts.
- **Redteam coverage caveat:** v2p-008 (VEGFA) had no redteam cycle in the frozen 2-cycle run because supports were admitted only in cycle 2; a grace falsification cycle was added after this run. A "guaranteed" redteam pass is therefore only a scheduled attempt: run limits can end a run before the check executes.

## Failures fixed during/after this benchmark

1. **CETP contested case** — fixed by prompt calibration that treats failed/terminated mechanism trials as `opposes` and by independent annotation's merged counter-concept terms; frozen run predicted contested correctly with 1/1 counter recall.
2. **Supported-clean caveat over-flip** — scorer no longer flips a supported item on unanticipated caveats; redteam's terminated briakinumab trial stays visible without invalidating IL12B's support. Verified v2p-001 correct.
3. **Raw event counts as benefit (PLA2G7)** — fixed in worker/critic prompts after the frozen primary run: raw counts without effect estimate/significance are not `supports`. Not re-benchmarked in the frozen run; requires a v2.1 rerun to measure.
4. **JAK1 stance/mechanism gap** — remaining action: require/support a single combined label-mechanism or ChEMBL mechanism link for approved drugs, and split approval/efficacy (`supports`) from boxed-warning safety (`qualifies`) so the critic does not defer valid efficacy evidence for missing mechanism text.
5. **VEGFA no redteam in 2 cycles** — remaining action: allow 3 cycles or dispatch a redteam check immediately when a support is admitted mid-cycle/queue; also scorer/manual audit flags admitted `supports` claims whose own text reports no OS benefit as overclaims.

## Limitations

- Eight items, single run per system; confidence intervals are not meaningful, annotators are AI sessions, and prior leakage is high. This is v2 calibration and pipeline-integrity evidence, not a definitive external benchmark and not the planned 100+ item benchmark.
- Lexical concept matching can miss paraphrases or be gamed; manual audit of item events remains necessary.
- Prompt edits after the frozen run mean future v2.1 reruns are required before claiming fixed JAK1/PLA2G7/VEGFA performance.
- Quote verification (`quotes_unverified: 0`) is admitted-only: it does not mean every admitted claim supplied a quote (live legacy context artifacts do not), and a verified quote shows only that the span appears in the cited result summary, not that the summary supports every part of the claim. See `validation/CALIBRATION.md` and `validation/README.md`.
- No independent human domain-expert review, no paying users, no wet-lab/clinical validation; outputs are decision-support evidence summaries only.

## Post-freeze targeted reruns (same frozen items, updated product prompts/tools)

These reruns are diagnostic follow-ups, not replacements for the frozen primary results above (the frozen dataset and primary outputs were not edited).

1. **`evals/out_v2_postfix3`** (3 items: JAK1, PLA2G7, VEGFA; same 2-cycle settings, 61 calls): all three ended `insufficient` (0/3). Inspection showed why:
   - Workers did call `chembl_target_mechanisms(drug=...)` and `openfda_label`, but tried to combine evidence from two tool results into one finding citing only the label. The critic correctly refused to credit a mechanism not in the cited excerpt.
   - The raw-count prompt gate worked for PLA2G7: workers deferred raw STABILITY counts instead of calling them a positive signal, but failed to retrieve the published negative abstract conclusion.
   - All 3 runs passed audit (`bc2303ae27d2810b`, `c4775279cf2e0e66`, `70d2371b6b4bbcb3`); zero false admits.
   - Product fixes added after this run: ChEMBL mechanism lookup by drug name (`chembl_target_mechanisms(drug=...)`), separate-findings rule (one finding per tool result), critic rule that approval/efficacy claims may be admitted when mechanism is in a separate finding, and a grace falsification cycle when support is admitted in the final allowed cycle.

2. **`evals/out_v2_postfix4`** (2 items: JAK1, VEGFA; 55 calls, 325 s):
   - **JAK1 / rheumatoid arthritis: FIXED** — predicted **supported** (expected supported), 2 support claims ("upadacitinib indicated for RA"; "upadacitinib acts on JAK1" from ChEMBL drug lookup), 4 safety/GWAS qualifications, **6/6 quotes verified**, **2/2 falsification checks closed**, audit **`bc196cf2afe4b560` verified**. The split-finding + ChEMBL lookup fix resolved the mechanism/stance failure.
   - **VEGFA / glioblastoma: still incorrect** — predicted supported (expected contested), 2 support claims (label indication; VEGF-A binding), 2/2 falsification checks closed without admitted counter-evidence, 0/1 counter recall, one-sided overclaim flagged, audit `88d1ade2628afe0f` verified. The redteam did not surface the AVAglio/RTOG no-overall-survival counter concept; needs stronger trial-failure retrieval (europepmc abstract query with trial/acronym) and/or review of how "terminated for corporate reasons" trials are treated.
   - **PLA2G7:** not rerun after the separate-finding/abstract-retrieval prompt update; in postfix3 the raw-count gate prevented the false support but no negative abstract was retrieved (insufficient). Still open.

Summary: of the three frozen-run failures, **JAK1 is fixed in a live post-freeze rerun**; **CETP was already fixed in the frozen run**; **PLA2G7** raw-count overclaim is gated but needs negative-conclusion retrieval; **VEGFA** remains one-sided. The 8-item benchmark score of 5/8 above is unchanged and remains the honest primary result.

### Follow-up after retrieval-quality fixes (postfix5–postfix7, same frozen items/settings)

After the postfix4 results, a second round of product fixes targeted the remaining retrieval failure modes:

- `europepmc_abstracts` now sorts by citation count by default (the API's default order had been returning recent low-signal 2026 papers ahead of the 2014 landmark trials) and keeps both the abstract start and conclusion when compacting long abstracts; `sort` is selectable (`cited`/`recent`).
- `clinicaltrials_search` now exposes `has_results` (`aggFilters=results:with`), returns `hasResults` flags and uses `countTotal=true`; `clinicaltrials_results` now selects the final timepoint for multi-visit outcomes and extracts posted statistical analyses (difference, CI, p-value) instead of only raw early values.
- `_verified_source` now accepts equivalent aliases that the tool result itself supplied (Europe PMC `/article/` vs `/abstract/` and the row's PMID-based PubMed URL), so a verbatim quote cited via PubMed URL is grounded rather than rejected as a model assertion.
- Worker prompts instruct field queries (`TITLE_ABS:<drug> AND TITLE_ABS:<disease>`), direct clinical workers to look up the published conclusion after raw counts, and nudge a worker once if it claims the live tools are unavailable without making a call. Redteam rules explicitly ask for phase 3 OS/toxicity counter-evidence for approved drugs and a grace cycle exists if a support is admitted in the final allowed cycle.

Results:
- **v2p-008 VEGFA/GBM — FIXED (`evals/out_v2_postfix5`, 2-item run with PLA2G7, 44 calls):** predicted **contested** (expected contested), 1 support (recurrent GBM label indication), 2 qualifications (phase 3 PFS longer but similar OS; grade 3+ toxicity), **1/1 required counter concept matched, contested handling 1.0**, 3/3 quotes verified, 1/1 falsification check closed, audit **`423f17e0a72a8086` verified**. No overclaim flagged. This closes the frozen-run one-sided VEGFA failure.
- **v2p-006 PLA2G7 — multiple attempts:** postfix5/6 remained `insufficient` (raw-count overclaim stayed gated; STABILITY/SOLID-TIMI abstracts were retrieved in postfix6 but their four findings were rejected because the model's citations were not grounded — see alias fix above). In **postfix7** (`evals/out_v2_postfix7`, 20 calls, 173 s) the final verdict was **not_supported** (expected not_supported), 1/1 quotes verified, audit **`bd76ab11305638a9` verified**; however the admitted opposing finding was a negative PLA2G7 genetic association, not the STABILITY trial failure. Manual audit: within the 3-step per-job budget the clinical workers spent calls on registry lookups and did not retrieve the STABILITY abstract; the scorer's lexical concept match counted the finding because `match_terms` includes the gene symbol. This is a **scoring specificity limitation** to fix in v2.1 (remove bare target/disease aliases from required concept terms), not evidence that the STABILITY failure was surfaced. The STABILITY conclusion is available and returned by `europepmc_abstracts` when queried with `TITLE_ABS:darapladib AND TITLE_ABS:coronary` and by DOI/title search.

Net post-fix status on the three frozen failures: **JAK1 fixed** (`supported`, 6/6 quotes verified, audit `bc196cf2afe4b560`), **VEGFA fixed** (`contested`, contested handling 1.0, audit `423f17e0a72a8086`), **PLA2G7 verdict correct via negative genetic evidence** but STABILITY-trial counter-evidence retrieval remains budget-limited (audit `bd76ab11305638a9`). The original frozen 8-item result (5/8, 0.625) remains the primary benchmark result and is unchanged; all postfix runs are diagnostic reruns of frozen items.

Offline test suite after these fixes at the time: **284 tests OK** (historical count; current baseline is 546); `node --test tests/console.test.cjs`: 3 pass. The frozen 8-item 5/8 result above remains the benchmark v2 result; this is not the planned 100+ item benchmark, and all post-freeze reruns are diagnostic only.
