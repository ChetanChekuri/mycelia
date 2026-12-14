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

## Lost when the temporary folder was cleared
- Direct-evidence lookups (uncommitted): ChEMBL protein-complex mechanisms, `EvidenceCheck`, tests. Rebuild in session 4.
- Raw runs `eval15v2`, the partial `eval20v2` (12 of 20 done at last check), and the re-conclude scripts.
- Historical numbers (10/15 full run, 12/15 conclusion-only re-score) are leads only. No raw data is left to back them.

## Still present
- `site/fun-theme` checkout: uncommitted Results section (`web/index.html`, `web/fun.css`) and `scripts/fill_results.py`.

## Next
Session 2 in the prompt pack (cross-platform and install checks).
