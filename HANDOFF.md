# Mycelia handoff

> **Historical record — current status as of 2026-12-22.** This file is a
> session-by-session log last updated 2026-12-14; details below are kept as
> written at that time. Since then the Evidence Court, benchmark v2 (8-item
> frozen), v2.1 extension (6-item), holdout-20, Evidence Watchlist and an MCP
> server with 11 tools have been added. The baseline test suite has 546 tests.
> The "benchmark work deferred" notes below were superseded when the benchmarks
> were run; current facts and limits are in `README.md`,
> `validation/BENCHMARK_HOLDOUT_20.md`, `validation/BENCHMARK_V2_FROZEN.md`,
> `validation/BENCHMARK_V2_1.md`, `docs/REVIEW.md` and `docs/MCP.md`. The
> repository is still described as private; external install/access remains a
> founder decision.

Updated 2026-12-14. Each session reads this first and updates it before ending.

## State
- Branch `integrate/baseline` = origin/main (71a63ca) + the checked-conclusion work that PR #9 merged into `fix/abstracts` instead of main:
  - 5e6e5a4 End each run with a checked answer to its goal
  - 620c57c Do not call a target valid when its drug was blocked
  - 89ff789 Add a held-out 20-item target eval (v2)
  - Conflicts resolved in `mycelia/htmlreport.py` (kept main's dark report theme, added `.conclusion` styles) and `mycelia/llm.py` (kept main's Codex effort/timeout call, added the ProviderTimeout retry).
  - Full suite at that time: 236 tests OK (macOS, Python 3.12). Current baseline: 546 tests; see `README.md`.
  - 25a762b Make the eval rubric match the conclusion rule (evals/README.md; no label changes).
- Session 1 (2026-12-14): branch pushed, PR #10 into main opened. CI on PR #10: Ubuntu 3.10 and 3.13 pass; Windows jobs fail; macOS was still running. Main's own CI also fails (71a63ca), so the Windows failure predates this PR. Session 2 fixes it.
- Tracker sheet: "Mycelia build tracker" in Google Drive. Mark each session Complete there.

## Branch inventory (git cherry against origin/main, 2026-12-14)
Checked by a Haiku 5.5 agent, then confirmed by the lead.
- `feature/conclusion` / `feature/direct-evidence`: 3 commits not on main. Now carried by `integrate/baseline`.
- `site/video` 19eee8e "Add the overview video to the site, with a 3D/2D toggle": not on main, never had a PR. Touches web/ only. Founder decision: open a PR or drop it.
- Every other branch: nothing missing from main.

## Session 2 (2026-12-14): cross-platform and install checks
- Cause of the Windows failure: tests read report.html with the default Windows code page. Product code already named UTF-8.
- d9f0072: every test read and write names UTF-8; `tests/test_encoding.py` fails on any text read, write or open without an encoding; non-ASCII goal resume test; CI installs the package, checks UI assets, runs the demo outside the checkout and checks the conclusion is printed and logged.
- Local clean venv install: UI assets present, demo prints and logs the conclusion.
- CI on d9f0072 (run 49353768524): Ubuntu and Windows (3.10, 3.13) pass. macOS was still queued for a runner at last check; confirm before marking session 2 fully green.

## Session 4 (2026-12-14): direct evidence lookups (done before session 3, which waits)
- Branch `feature/evidence-lookups`, PR #11, based on `integrate/baseline`. Retarget to main after #10 merges.
- ChEMBL now includes protein complexes containing the target; `EvidenceCheck` adds approval and phase 3 trial lookups before the conclusion, with one retry; failed efficacy is not_supported even with a safety problem.
- Live lookups: ITGB7/UC finds vedolizumab, ITGA4/MS natalizumab, TNF/Crohn three approved drugs. No model run or accuracy number yet.

## PR stack (merge in this order)
1. #10 integrate/baseline -> main (sessions 1-2)
2. #11 feature/evidence-lookups -> integrate/baseline (session 4)
3. #14 feature/conclusion-everywhere -> feature/evidence-lookups (session 3)
4. #13 feature/eval-identity -> feature/evidence-lookups (session 5)
5. #16 feature/eval-baselines -> feature/eval-identity (session 6)
6. #17 feature/dev-set -> feature/eval-baselines (session 7)
7. #15 feature/research-brief -> feature/conclusion-everywhere (session 9)
8. #18 feature/trial-records -> feature/research-brief (session 10)
9. #19 feature/worker-budget -> feature/trial-records (session 12)
10. #20 feature/approvals-verify -> feature/trial-records (session 11; merges cleanly with #19, 319 tests OK combined)
11. #21 feature/targeted-followup -> feature/worker-budget (session 12 follow-up; contains #20 merged in, 328 tests OK)
12. #22 feature/evidence-brief -> feature/targeted-followup (session 16, 353 tests OK)
13. #24 feature/mcp-server -> feature/evidence-brief (MCP server, 364 tests OK)
- #23 site/sample-brief -> site/how-we-test: live sample brief section and /sample-brief page, pilot button. Merge after #12.
- #12 site/how-we-test -> main: Testing section, already live at https://mycelia-livid.vercel.app/#testing (user asked to update the site on 2026-12-14).
After each merge, retarget the next PR's base to main.

## Session 3 (2026-12-14): one conclusion in every view
- `conclusion_view()` in blackboard.py feeds report.md, report.html, CLI, dashboard and the browser UI; the event carries label and note; resume restores the conclusion.
- tests/test_conclusion_views.py checks all views from one demo run. The browser UI check is static (app.js), not clicked through.

## Session 5 (2026-12-14): run identity (Sonnet 5.5 subagent, lead-verified)
- `<out>/<config key>/<item>/r<k>/attempt-<n>/` with manifest.json written first; statuses success/failed/quota/timeout/partial/crashed; resume never deletes; lock per config; score.py reads new and legacy layouts.
- Known limits: Windows pid check untested live; small stale-lock race.

## Session 6 (2026-12-14): baselines and scoring (Sonnet 5.5 subagent, lead-verified)
- `--mode no_tools|plain_agent` run via `python -m evals.baselines`; score.py adds serious errors, correct uncertainty, decisive coverage, completion, time, tokens per usable answer, usage kind, a paired table, and `--check-citations` (network, off by default).
- Not run live yet: baselines, plain_agent on the real registry, citation lookups.

## Session 7 (2026-12-14): development set
- evals/dev_v1.jsonl, 25 items (12/6/7), sources checked by Haiku agents, labels by the lead, all pending scientist review. Disputed-likely: dev-004/005, 009, 012, 014, 018.
- evals/HOLDOUT_PLAN.md: rules only; holdout not built at that time. Superseded by the actual 20-item holdout in `evals/target_id_v2_holdout.jsonl` (see `validation/BENCHMARK_HOLDOUT_20.md`); the 100-item plan itself was never built.

## Session 9 (2026-12-14): research brief
- mycelia/brief.py (brief-v1): templates for target-validity and drug-efficacy questions skip the planner and seed calls; other questions use one planner call. Shown in CLI, dashboard, browser, both reports; restored on resume. `--brief off` keeps the old path.

## Session 10 (2026-12-14): compact trial records
- mycelia/evidence.py EvidenceRecord (ev-NCT...), clinicaltrials_study tool, EvidenceCheck passes record ids, concluder cites records, scope flags downgrade in code. Live: NCT00783718 parsed with posted p-values.

## Session 12 (2026-12-14): workers and one budget ledger
- --workers auto|solo|N with provider/machine range, UI slider, --max-jobs, --max-calls; Budget books calls per stage with reasons (model_call events), reserves room for the final answer, partial answer in code when spent.
- Not done: targeted follow-up (needs session 11's concluder); browser slider not clicked through.

## Session 18 (2026-12-14): founder packet (drafts, kept out of the public repo)
- Google Doc "Mycelia founder packet (drafts, 2026-12-14)" and Sheet "Mycelia funding model inputs" in the user's Drive. Interview guide, pilot offer and scorecard, dated competitor sheet, pitch outline, two cold emails, funding model. All numbers ASSUMPTION; no results claimed; nothing sent.

## Session 11 (2026-12-14): approvals, dedupe, both sides (Sonnet 5.5 subagent, lead-verified)
- Approval, label, mechanism and paper records (openFDA, ChEMBL, PubMed) with licence and source version; resolve_drug; paper-trial same_study links; balance(), evidence_status and missing list in the conclusion and reports.

## Session 16 (2026-12-14): evidence brief in the local app
- mycelia/evidence_brief.py (brief from the event log; html/md/csv/json exports; diff by evidence id), mycelia/projects.py (projects/ folder: versions, reviewer notes, review status), web API routes, CLI `--export RUN --format`, guided target/disease entry, docs/DATA.md. UI by a Sonnet 5.5 subagent, lead-verified.
- Browser check (bb18da4): phone width 375px now fits (header wraps, brief table scrolls in its box); printable brief CSP allows only the search script by hash, search works. Result posted on PR #22.
- Keyboard walkthrough (87e0a0b): five focus drops fixed, slider focus ring added; 353 tests OK.
- Not checked: real print to PDF, serious theme by keyboard, screen reader. Refresh auto-save needs the page open.

## Stopping point before investor emails (2026-12-14)
Chosen stop: before any benchmark runs (sessions 8, 13, 14, 15 wait for funding/spending limit).
- Live sample brief: ITGB7 / ulcerative colitis, GPT-6-Luna high via Codex, 45 model calls, answer Supported (vedolizumab label + BLA; etrolizumab GARDENIA trial cited against). Run folder was in the session scratchpad; the exported page is committed in #23 (web/sample-brief.html).
- Two harness fixes found by that run, on #22: 20a6c2a (a call cap keeps calls for the final answer: non-final stages stop up to 3 calls early) and bd6733e (another drug's discontinuation does not undo an approval; code keeps supported when an approval or label record is cited for it). ITGB7 is a dev case.
- MCP server (#24): mycelia-mcp / mycelia --mcp, stdio only, 8 tools at that time (now 11 tools; see `docs/MCP.md`), runs in ~/.mycelia/runs. Checked with Claude Code headless and a clean venv install. Live start_research through MCP, with the server started from / as Claude Desktop does, passed on 2026-12-14 (TACR1 / CINV, Codex, answer Supported) after fix 662b893: the HTTP cache had been written to .cache/http in the client's folder, which failed with OSError 30 on a read-only folder.
- Site PRs have no Vercel preview attached; a preview deploy needs the founders' yes. Pilot form needs the Formspree URL.
- Installing from git+https://github.com/ChetanChekuri/mycelia.git (site Get started) stops working once the repo is private.

## Next

Historical note (2026-12-14): the session plan listed benchmark sessions as waiting on founders; those benchmark runs were later completed and are recorded under `validation/`. Founder-dependent items still open include the site waitlist endpoint, production deploy approval, external access/install path, music licence/ad audio decisions and private-repo access mechanism. See `README.md` and `docs/REVIEW.md` for current limits.

## Blocked on founders
- Session 8, 13, 14, 15: need a usage/spending limit for benchmark runs (tracker row F5).
- Session 14: also needs the scientist reviewer (F6) and a Gemini decision (F7).
- Session 17: needs the Formspree form ID (F8).

## Lost when the temporary folder was cleared
- Direct-evidence lookups: rebuilt in session 4 (PR #11).
- Raw runs `eval15v2`, the partial `eval20v2` (12 of 20 done at last check), and the re-conclude scripts.
- Historical numbers (10/15 full run, 12/15 conclusion-only re-score) are leads only. No raw data is left to back them.

## Still present
- `site/fun-theme` checkout: uncommitted Results section (`web/index.html`, `web/fun.css`) and `scripts/fill_results.py`.

