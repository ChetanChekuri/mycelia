# Mycelia handoff

Updated 2026-12-14. Each session reads this first and updates it before ending.

## State
- Branch `integrate/baseline` = origin/main (71a63ca) + the checked-conclusion work that PR #9 merged into `fix/abstracts` instead of main:
  - 5e6e5a4 End each run with a checked answer to its goal
  - 620c57c Do not call a target valid when its drug was blocked
  - 89ff789 Add a held-out 20-item target eval (v2)
  - Conflicts resolved in `mycelia/htmlreport.py` (kept main's dark report theme, added `.conclusion` styles) and `mycelia/llm.py` (kept main's Codex effort/timeout call, added the ProviderTimeout retry).
  - Full suite: 236 tests OK (macOS, Python 3.12).
- Not pushed yet. Session 1 pushes it and opens a PR.

## Lost when the temporary folder was cleared
- Direct-evidence lookups (uncommitted): ChEMBL protein-complex mechanisms, `EvidenceCheck`, tests. Rebuild in session 4.
- Raw runs `eval15v2`, the partial `eval20v2` (12 of 20 done at last check), and the re-conclude scripts.
- Historical numbers (10/15 full run, 12/15 conclusion-only re-score) are leads only. No raw data is left to back them.

## Still present
- `site/fun-theme` checkout: uncommitted Results section (`web/index.html`, `web/fun.css`) and `scripts/fill_results.py`.

## Next
Session 1 in the prompt pack.
