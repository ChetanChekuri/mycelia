# Mycelia handoff

Updated 2026-12-14. Each session reads this first and updates it before ending.

## State
- Branch `integrate/baseline` = origin/main (71a63ca) + the checked-conclusion work that PR #9 merged into `fix/abstracts` instead of main:
  - 5e6e5a4 End each run with a checked answer to its goal
  - 620c57c Do not call a target valid when its drug was blocked
  - 89ff789 Add a held-out 20-item target eval (v2)
  - Conflicts resolved in `mycelia/htmlreport.py` (kept main's dark report theme, added `.conclusion` styles) and `mycelia/llm.py` (kept main's Codex effort/timeout call, added the ProviderTimeout retry).
  - Full suite: 236 tests OK (macOS, Python 3.12).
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

## Lost when the temporary folder was cleared
- Direct-evidence lookups: rebuilt in session 4 (PR #11).
- Raw runs `eval15v2`, the partial `eval20v2` (12 of 20 done at last check), and the re-conclude scripts.
- Historical numbers (10/15 full run, 12/15 conclusion-only re-score) are leads only. No raw data is left to back them.

## Still present
- `site/fun-theme` checkout: uncommitted Results section (`web/index.html`, `web/fun.css`) and `scripts/fill_results.py`.

## Next
Session 3 (one checked conclusion everywhere). Branch it from `feature/evidence-lookups` so it sees the new `evidence` event, or wait for #10 and #11 to merge.
