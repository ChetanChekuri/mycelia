# Benchmark holdout 20 — real 3-way comparison (2026-12-19)

**Dataset:** `evals/target_id_v2_holdout.jsonl` (20 items: 7 supported, 7 not_supported, 6 unclear; source-checked in the earlier session; SHA-256 `b32529d4a0adb21798f9d8b36b0be8a93336b29debb21186c61cbc0c5cfea246`).
**Run commit:** `67af426` (includes the multi-brand FDA label fix; `dirty: false`).
**Provider / model:** local Codex CLI, ChatGPT plan, `gpt-6-luna`, effort `high`.
**Run date:** 2026-12-19 21:33–22:50 CST.
**Raw outputs:** `evals/out_holdout_v2/` (3 configs × 20 attempts; 4.7 MB); raw scorer report `validation/BENCHMARK_HOLDOUT_20_RAW.md`, JSON `evals/holdout_20_report.json`, runner log `validation/benchmark_holdout20_runner.log`.

> **Status: small, AI-annotated, and now burned.** Labels came from an earlier
> source-checked session (AI-annotated/source-checked, not independently
> dual-annotated or externally human-reviewed). The original 20-item 3-way run
> is the only clean holdout score. After its failure analysis and prompt fixes,
> this set has been used for tuning; later single-item reruns and any future
> iterations on these items are **diagnostic only**. Do not report them as
> holdout improvements or tune further on this set. A fresh frozen set is needed
> for future claims.

## Settings

| Config | Mode | Key | Settings | Attempts completed |
|---|---|---|---|---:|
| Full harness | `mycelia` | `1e443c7006d2` | 2 cycles, 2 jobs, 2 workers, 3 tool steps/job, budget $150, stall 0, induce 99, timeout 1200 s | 20/20 success |
| Same tools, simple loop | `plain_agent` | `77b7a16da4d9` | 8 model calls max, budget $150, timeout 1200 s | 17/20 success, 3 partial |
| Memory only | `no_tools` | `ca972fa3df42` | one model call, budget $150, timeout 300 s | 20/20 success |

## Results

| System | Scored | Accuracy | False-admit | Serious errors | Decisive coverage | Completion | Correct uncertainty | Median time | Median calls | Tokens / correct |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Mycelia harness** | 20 | **70.0% (14/20)** | **0/7 (0%)** | 5.0% (1/20) | 60.0% | 100% | 66.7% (4/6) | 177 s | 27 | 1,034,821 |
| `plain_agent` baseline | 17 | 82.3% (14/17) | 0/4 (0%) | 0.0% | 70.6% | 85% | 66.7% (4/6) | 25 s | 4 | 117,419 |
| `no_tools` memory baseline | 20 | **95.0% (19/20)** | 0/7 (0%) | 0.0% | 75.0% | 100% | 83.3% (5/6) | 8.5 s | 1 | 11,326 |

Paired comparison (same dataset, repeat r0, both completed): Mycelia vs `no_tools`: both 20 completed; both correct 13; only Mycelia correct 1 (`tv2-020` IL13/asthma); only `no_tools` correct 6; neither 0.

All 20 Mycelia runs passed `mycelia --audit` (see audit ids below).

## Per-item outcomes — Mycelia

| id | target / disease | expected | got | status | note |
|---|---|---|---|---|---|
| tv2-001 | DPP4 / type 2 diabetes | supported | **unclear** | downgraded | conclusion reviewer rejected an uncited dutogliptin sentence; proposed answer was supported |
| tv2-002 | CTLA4 / melanoma | supported | supported | accepted | correct |
| tv2-003 | JAK2 / myelofibrosis | supported | supported | accepted | correct (multi-brand label fix present in this commit) |
| tv2-004 | CD38 / multiple myeloma | supported | supported | accepted | correct |
| tv2-005 | C5 / PNH | supported | supported | accepted | correct |
| tv2-006 | ITGA4 / relapsing MS | supported | supported | accepted | correct |
| tv2-007 | THRB / MASH | supported | supported | accepted | correct (2024 approval found) |
| tv2-008 | TNF / chronic heart failure | not_supported | **unclear** | accepted | registry-only search missed the RENEWAL/etanercept failure abstract |
| tv2-009 | SLC6A9 / schizophrenia | not_supported | not_supported | accepted | correct |
| tv2-010 | MSTN / Duchenne MD | not_supported | not_supported | accepted | correct |
| tv2-011 | PLA2G2A / ACS | not_supported | not_supported | accepted | correct |
| tv2-012 | SOAT1 / coronary atherosclerosis | not_supported | not_supported | accepted | correct |
| tv2-013 | BRD4 / ACS in T2D | not_supported | **unclear** | no_evidence | no admitted findings; ChEMBL has no linked BRD4 mechanisms and workers found no apabetalone/BET literature |
| tv2-014 | KEAP1 / diabetic kidney disease | not_supported | **unclear** | accepted | redteam found bardoxolone phase 3 stopped for safety, but critic deferred it because the excerpt did not establish KEAP1 modulation |
| tv2-015 | IL1B / ASCVD | unclear | **supported** | accepted | CANTOS MACE benefit found, but safety signal (fatal infections) was missed; serious error |
| tv2-016 | FFAR1 / T2D | unclear | unclear | accepted | correct uncertainty |
| tv2-017 | NR1H4 / NASH | unclear | unclear | accepted | correct uncertainty |
| tv2-018 | LPA / ASCVD | unclear | **not_supported** | accepted | Lp(a)HORIZON neutral result led to a decisive negative; holdout labels this a judgment call |
| tv2-019 | MYH7 / HFrEF | unclear | unclear | accepted | correct uncertainty |
| tv2-020 | IL13 / asthma | unclear | unclear | accepted | correct uncertainty |

`plain_agent` partial items were `tv2-008`, `tv2-013`, `tv2-014` (step cap of 8 reached with no valid final JSON). It scored 14/20 correct over all items (70.0%), same as Mycelia, but only 17/20 scored because of incompleteness.

## Failure analysis and fixes

1. **tv2-001 DPP4/T2D — conclusion revision bug (fixed after run).**  
   The model proposed `supported` citing two admitted findings, but its statement also mentioned the admitted dutogliptin context finding without listing it in `for`/`against`. The reviewer rejected the statement, and `Concluder` silently downgraded to `unclear`. Added a **one-pass revision loop**: when the reviewer rejects, the concluder receives the rejection reason, must cite every finding it mentions, and is reviewed again; it only downgrades if the revision also fails. Also added an explicit rule to `CONCLUDE_SYSTEM`. Unit tests cover revised-accept and revised-rejected paths.

2. **tv2-008 TNF/chronic heart failure — failed-programme retrieval gap.**  
   Workers spent their registry searches and never retrieved the RENEWAL etanercept heart-failure publication (PMID 15023878). Prompt now tells workers that when registry searches return no matching trial or no posted results for a failed-programme question, they must also search Europe PMC for published trial outcomes (drug/target + disease, trial acronyms). Not yet live-rebenchmarked.

3. **tv2-013 BRD4 / ACS in T2D — no chemical-mechanism link or trial hit.**  
   ChEMBL target search resolves the BRD4 target, but `chembl_drug_mechanisms` returns no linked drug mechanisms; the workers did not search apabetalone/BET inhibitors by literature. This remains an open retrieval/product gap (needs drug-alias/BET-inhibitor expansion and a literature fallback). The conclusion correctly abstained with zero admitted findings rather than inventing an answer.

4. **tv2-014 KEAP1 / DKD — safety-stopped trial deferred by critic.**  
   Redteam found the phase 3 bardoxolone safety termination, but the critic deferred it because the excerpt did not itself demonstrate KEAP1 modulation. This is a tension between strict quote grounding and multi-step target linkage; open fix: link drug mechanism and trial-safety records explicitly or let EvidenceCheck attach the mechanism before review.

5. **tv2-015 IL1B / ASCVD — missing CANTOS safety signal (false-positive serious error).**  
   The phase 3 MACE benefit was found and redteam cleared it from registry/label checks, but the published CANTOS safety signal (fatal infections) was not retrieved. Redteam prompt now requires the published abstract for positive pivotal trial claims, not only registry records, to check secondary endpoints and serious harms. The expected `unclear` label is also a judgment call; not yet live-rebenchmarked.

6. **tv2-018 LPA / ASCVD — judgment-call miss.**  
   Product found a neutral Lp(a)HORIZON outcome and a phase 2 biomarker result, then answered `not_supported`; the holdout label calls the mixed evidence `unclear`. This is a one-sided negative answer on an ambiguous case, not a fabricated fact. Open tuning question: when a trial is neutral rather than a failure, require stronger negative evidence before `not_supported`.

## Honest interpretation

- **Holdout contamination:** the original results table above is the clean holdout score; post-run fixes were informed by inspecting these 20 items, so the set is now contaminated for tuning. Single-item reruns (e.g. the DPP4 post-fix diagnostic below) are diagnostic only and do not change or improve the 14/20 holdout number.
- **Quote and audit scope:** `0/7` false admits and quote verification apply to admitted claims under the scorer; all 20 runs passed `mycelia --audit`, but audit is a content-integrity check, not scientific validation. The scorer and labels are lexical/AI-produced, so inspect items by hand.

- **On this holdout, the full harness did not beat a memory-only call on accuracy or cost.** `no_tools` got 19/20 because these are well-known drug-target pairs; strong priors dominate a 20-item benchmark. Mycelia's value here is not raw recall: it produced grounded, audited records, 0 false admits on the 7 negative items, and detected uncertainty on 4/6 ambiguous items, and correctly found the newer THRB/MASH approval.
- **But 70% accuracy and 27 calls / 177 s per item are not good enough for the product thesis.** The main losses are fixable pipeline problems (reviewer downgrade without revision; failed-trial retrieval not using literature; missing safety abstract; strict target-link critic), not lack of model knowledge.
- **`no_tools` / `plain_agent` are not directly comparable in cost semantics:** Codex ChatGPT-plan calls count usage limits, and the printed dollar figures are estimated token costs, not billed spend. The `no_tools` baseline also uses the same strong model with no sources; it is a leakage baseline, not a deployable research system.
- **Limits:** single run per item, 20 items only, labels from the earlier session (source-checked, not independently dual-annotated or externally human-reviewed), and `unclear` labels are judgment calls. The Mycelia result is a diagnostic benchmark, not a definitive accuracy claim; no scientific conclusion has external validation.

## Audit ids (all verified)

`tv2-001 b4d231f793e1fc9f`, `tv2-002 81e8538608f8136f`, `tv2-003 a29d2d0de0b8dd5b`, `tv2-004 026b8d30ad387580`, `tv2-005 18c0a1058f5c79b2`, `tv2-006 85da51d4ddc8c61c`, `tv2-007 700203407d65bf58`, `tv2-008 cd5c52ebd5918016`, `tv2-009 41f1cb52b87cac5b`, `tv2-010 049ce5dbd7505b04`, `tv2-011 ad25a7848b2f6894`, `tv2-012 9fa00699228522be`, `tv2-013 4973a9482bbad249`, `tv2-014 0e1b81d7c3b1c44d`, `tv2-015 39d35e9a0c6769c8`, `tv2-016 7de1a110be5749ef`, `tv2-017 aea3322931ddca1c`, `tv2-018 900b39b18d01ac67`, `tv2-019 56d39c9aff87e186`, `tv2-020 58a65b6bea3181fc`.

## Reproduction

```sh
python3 evals/run_eval.py --items evals/target_id_v2_holdout.jsonl \
  --out evals/out_holdout_v2 --provider codex --model gpt-6-luna --effort high \
  --mode no_tools --budget 150 --timeout 300
python3 evals/run_eval.py --items evals/target_id_v2_holdout.jsonl \
  --out evals/out_holdout_v2 --provider codex --model gpt-6-luna --effort high \
  --mode mycelia --cycles 2 --jobs 2 --workers 2 --steps 3 --budget 150 \
  --stall-cycles 0 --induce-every 99 --timeout 1200
python3 evals/run_eval.py --items evals/target_id_v2_holdout.jsonl \
  --out evals/out_holdout_v2 --provider codex --model gpt-6-luna --effort high \
  --mode plain_agent --steps 8 --budget 150 --timeout 1200
python3 evals/score.py --items evals/target_id_v2_holdout.jsonl \
  --runs evals/out_holdout_v2 --md validation/BENCHMARK_HOLDOUT_20_RAW.md \
  --json evals/holdout_20_report.json
```


## Post-fix diagnostic (after commit `ce3ea8b`)

- **tv2-001 DPP4 / type 2 diabetes — FIXED in a live rerun (diagnostic only).** Re-ran the single failed item with the same settings at commit `ce3ea8b` (`evals/out_holdout_postfix/6201fb2c0149/`): conclusion **supported** (proposed supported, accepted) with a revised/clean statement; 221 s. DPP4 now matches the expected verdict. (The conclusion-review revision and citation rule are covered by unit tests; the earlier full 20-item run above is unchanged and remains the only clean holdout score. Because the failure analysis used this holdout, the set is burned for further tuning.)
- The other post-run prompt fixes (Europe PMC fallback for failed programmes; redteam pivotal-trial abstract safety check) are **not yet live-rebenchmarked**; the BRD4/KEAP1/LPA/IL1B retrieval and judgment issues remain open for the next holdout iteration.
