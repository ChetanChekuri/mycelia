# Mycelia engineering review

This review covers the local Python package, CLI, tool registry, data adapters,
tests, packaging and static website. It evaluates software behavior. No model
accuracy, clinical validity or external API availability was measured.

## Main findings and changes

| Area | Finding | What changed |
| --- | --- | --- |
| Product and distribution | The README referenced a missing site. Packaging advertised a public source repository and the checkout carried an MIT grant. | Added a scroll-driven walkthrough with an interactive mock terminal. Updated the license notice and package metadata. The preview has no account service or research backend. |
| Run lifecycle | Same-second starts could share a log. A timed shutdown could exit before saving, and failed reports could be silently reported as successful. | Each run creates a unique directory. Shutdown waits for active calls, reports use atomic replacement, and fatal loop or output failures signal an unsuccessful exit. |
| Planning and review | The loop paired jobs and questions by list position. Even a rejected artifact could resolve an unrelated question. | Explicit IDs link work to open questions. A job needs an admitted artifact to resolve its question. Planner retirement remains a separate operation. |
| Evidence | A partial URL, empty source or unrelated last result could be counted as support. | Workers cite a numbered tool result or unique exact source. Reviewers receive a bounded evidence excerpt for summarized findings. Candidate attribution checks for matching structures. This records origin, without establishing scientific truth. |
| Worker isolation | Role filtering affected advertised tools but dispatch accepted other names. | Workers enforce the role allowlist before dispatch. Numeric arguments reject booleans and non-finite values. |
| Providers | Malformed arrays broke parsing and some paths swallowed budget exceptions. | Invalid list fields fall back to empty lists. Retries recheck estimated spend. Budget exhaustion propagates through review and induction. Config summaries and representations hide keys. |
| State and reports | Serialized artifact types displaced the event name. Review reasons were hard to inspect. | The event name stays in kind. Artifact type moves to artifact_kind. Added cycle and budget records, review reasons, a mock warning and /review in the harness. |
| External tools | A sleeping rate limiter blocked unrelated hosts. Concurrent cache writes shared a destination. Enabled Python workers shared a script and inherited secrets. | Throttle locks are per host, cache writes replace complete entries, and optional child interpreters use separate working directories and a minimal environment. |
| Terminal | The transcript scrolled away during input, and findings required copying identifiers. | A responsive dashboard keeps the prompt visible. The four-action menu and a keyboard-driven findings list cover common tasks. Advanced commands remain available through `/help all`. |
| Unattended runs | A readable report previously required an explicit save or shutdown. Queued work could look like running work. | Automatic snapshots preserve progress between cycles. Queued, running, completed and cancelled jobs are counted separately. Manual stepping is optional. |
| Onboarding | Mock reasoning still made network requests and runs were unbounded by default. | The new offline demo uses synthetic tools. A cycle limit works with any provider. Normal runs have no fixed cycle count. The default stop threshold is five consecutive cycles without new source data. |
| Duplicate work | Two workers could publish the same claim, and rewording could look like progress. | The board records exact repeats atomically and tracks unique nonempty tool results supporting admitted or deferred claims. Fingerprints include the tool, source, summary and data. Volatile fields can change the fingerprint. |
| Provider failures | The client retried permanent access failures, and retries could outlive a stop request. | HTTP 401 and 403 stop dispatch. Temporary failures use interruptible backoff. A numeric retry delay longer than the request timeout ends the run. The CLI handles SIGTERM on POSIX. |

## Evidence Court update (2026-12-19)

This review was extended after the following changes; the original findings above
still apply unless superseded.

| Area | Change |
| --- | --- |
| Adversarial review | Added a first-class `redteam` role (12 role-scoped tools) and automatic falsification scheduling for admitted support claims. The loop injects redteam jobs if the planner omits them. Counter-evidence passes the same hard gates and critic and is admitted alongside — not over — the original claim. Failed redteam jobs release the question; raw redteam outputs are never auto-harvested. |
| Evidence model | Findings can carry structured `stance` (`supports`/`opposes`/`qualifies`/`context`) and `claim` (`subject`/`predicate`/`object`); legacy findings default sensibly. `evals/score.py` prefers structured stance and retains the keyword fallback. |
| Verbatim quote gate | A real URL attached to an invented summary is a plausible failure mode. Workers are prompted for a verbatim quote; a deterministic boundary-aware check verifies it against the cited result summary. Supplied quotes that do not match reject before a model call; legacy artifacts without quotes remain compatible. Verified quotes appear in reports, dossiers and the ledger. |
| Expert adjudication | Added append-only human rulings (`uphold`, `reject`, `narrow`) on admitted counter-evidence via `/adjudicate` or `mycelia --adjudicate`. Latest ruling wins; rejected challenges are excluded from score but shown, narrowed ones become qualifications, upheld ones stay in force. Reports/dossiers are rewritten atomically and audit still verifies. Resume and `evals/score.py` apply rulings consistently. |
| Decision dossier | Every report write now produces `dossier.md`, `dossier.html` and `evidence.json`: grouped hypotheses, supporting vs counter-evidence, unresolved conflicts, deferred claims, open questions, transparent 0–100 rubric, breakdown, blockers, next checks and a content-hash `audit_id`. All fields are escaped; HTML has strict CSP, no JS and safe-link handling. |
| Audit | `mycelia --audit <run-dir|latest>` replays `events.jsonl`, rebuilds the ledger, compares the decision fields of `evidence.json` against the replay, and verifies the report/dossier files against a SHA-256 `deliverables` manifest. It reports a non-object `evidence.json` cleanly and fails on edited prose or edited decision fields. It is a content-integrity check, not a signature or scientific validation. |
| Translational tools | Added ten keyless tools: ChEMBL mechanisms, ClinVar, GWAS Catalog v2, Human Protein Atlas, STRING, Reactome, openFDA label (indication-focused excerpt), FAERS aggregate signals and Drugs@FDA approvals. Registry: 38 registered, 30 available (7 GPU/licence placeholders + `python_exec`). Every result carries its own caveat (FAERS not incidence/causation, ClinVar records ≠ patients, etc.). |
| Showcase | Added `mycelia --showcase`, an offline, deterministic build of a real public-record snapshot for JAK1 in Crohn disease (retrieved 2026-12-19). It produces a corroborated but **contested 75/100** dossier with 10 supports, 1 opposition, 2 qualifications, 1 deferred genetics gap and 4 open questions. Explicitly labelled as a curated snapshot, not a live model run. |
| Demo/sample compatibility | Falsification is disabled in offline demo and Study 17 sample modes so their scripted counts remain stable; they still emit dossiers with simulation banners. Resume log schema remains 1; structured fields round-trip inside existing artifact payloads. |
| Verification | 540 offline tests pass (up from 174), including rubric/conflict tests, redteam scheduling and retry, resume round-trips, dossier injection/escaping, showcase offline build, audit tamper detection, structured-stance scoring, verbatim quote-gate matching/rejection, expert adjudication rulings and latest-wins persistence, CLI adjudication, worker closing-turn synthesis, posted trial-results parsing, label indication/mechanism handling, benchmark v2 four-label scoring/contested handling, and mocked HTTP tests for all ten new tools. `mycelia --showcase`, `--audit` and `--adjudicate` were run end-to-end. |
| Live validation | A real `codex` provider run on "Is JAK1 a valid drug target for Crohn disease?" completed 8 cycles, 16 jobs and 93 model calls. It produced 9 verified quotes, a live redteam challenge admitted against a supporting claim, a recorded expert adjudication (`narrow`) and a verified audit (`a283fb506ed3bdc9`). Validation evidence is in `validation/README.md` and `validation/live-jak1-crohn/`. The live run also found and fixed three issues: workers needing a final no-tools synthesis turn, volatile priority ordering breaking audit replay, and `openfda_label` failing to match “Crohn’s disease” against `indication="Crohn disease"`. |
| Frozen benchmark v2 | `evals/target_id_v2.jsonl` (8 items, SHA-256 `0a772281…`) frozen with two independent-context annotator sessions (8/8 verdict/family agreement, κ = 1.0; adjudicated; artifacts in `evals/annotations_v2/`). Full real-Codex run: **5/8 verdicts (0.625), false-admit 0/3, counter-evidence recall 0.833, contested handling 0.5, 23/23 quotes verified**, all 8 audits verified. Memory-only baseline scored 7/8 (prior leakage), no-tool/no-redteam ablation on a 4-item subset scored 3/4 with contested handling 0 vs full harness 4/4 on same subset with contested handling 1.0. Post-freeze diagnostic reruns with the updated product fixed the three frozen misses: JAK1/RA predicted `supported` with 6/6 quotes verified (audit `bc196cf2afe4b560`), VEGFA/GBM predicted `contested` with 1.0 contested handling (audit `423f17e0a72a8086`), and PLA2G7/CHD predicted `not_supported` via a negative genetic association (audit `bd76ab11305638a9`; STABILITY trial-failure retrieval remained budget-limited and the scorer's lexical match was manually audited as over-broad). Product fixes: ChEMBL drug-name mechanism lookup, split-finding/mechanism attribution prompts, citation-sorted Europe PMC with `TITLE_ABS` field queries and conclusion-preserving abstracts, `clinicaltrials_search(has_results, phase)`/analysis extraction, alias-safe citation grounding, worker no-tool nudge, and a grace falsification cycle. Full results and limits: `validation/BENCHMARK_V2_FROZEN.md`, comparison `validation/BENCHMARK_V2_COMPARISON.md`. |
| Benchmark v2.1 & PR merge | Merged the newer `origin/main` PRs (research brief, compact records/approvals, worker budgets, targeted follow-up, evidence brief UI, local web UI, MCP server, site and eval identity/baselines) with the Evidence Court work; reconciled `mycelia/evidence.py` as a combined ledger/record module and kept the held-out 20-item eval as `target_id_v2_holdout.jsonl` alongside the frozen benchmark `target_id_v2.jsonl`. Added 6 less prior-leakage items (`target_id_v2_1.jsonl`, 14 items, manifest SHA-256 `c26cd0a2…`; independent-context annotators agreed 6/6, κ = 1.0; artifacts in `evals/annotations_v2_1/`). Real-Codex extension run: **6/6 verdicts, 0 false admits, counter recall 1.0, contested handling 1.0, 18/18 quotes verified**, 6/6 audits verified; memory-only baseline 5/6. Registry now 38 registered / 30 available; merged offline suite 540 tests OK. Results: `validation/BENCHMARK_V2_1.md`; remote docs (`HANDOFF.md`, `docs/DATA.md`, `docs/MCP.md`, `evals/HOLDOUT_PLAN.md`) preserved. |
| Label lookup across brands | `openfda_label(drug="ruxolitinib", indication="myelofibrosis")` returned only the newest label (OPZELURA topical vitiligo) and reported the indication NOT FOUND, missing JAKAFI oral myelofibrosis. `openfda_label` now fetches multiple labels and prioritises one whose indications match the requested disease; `drug_label` accepts an optional indication and `EvidenceCheck` passes the disease; regression tests cover the ruxolitinib multi-brand case. |
| TUI polish (2026-12-19) | Dashboard now renders redteam/falsification events (`⚔ falsify`, `⚔ survived`, `⚔ challenge`, `⚠ falsify`), adjudication rulings and redteam status as first-class rows; status strip shows falsification checks closed and adjudication rulings; long verdict reasons, briefs, findings metadata and panel output wrap with SGR colour preserved instead of clipping; findings view shows stance, quote-verification and claim metadata, and `/inspect` shows stance, claim, challenge target, verified quote and latest ruling. The `/` picker lists primary actions followed by all other commands (including `/dossier` and `/adjudicate`). The final epilogue panel shows conclusion, dossier path, audit id, conflict count and falsification status. README terminal screenshots refreshed. |
| Calibration & benchmark v2 pilot | Prompt/claim calibration plus `clinicaltrials_results` produced a properly grouped calibrated live JAK1/Crohn run (audit `c6c594ba71deea61`; 1 support, 2 qualifications, 3/3 quotes verified; `validation/CALIBRATION.md`). The four-item benchmark v2 pilot (`evals/target_id_v2_pilot.jsonl`, `evals/score_v2.py`) ran for real with Codex: 2/4 verdicts correct, false-admit 0/1, counter-evidence recall 1.0 on matched items, 11/11 quotes verified, all 4 audits verified. JAK1/RA supported-with-tension and IL17A/Crohn failed-programme were correct; IL12B/Crohn was under-called and CETP/ASCVD one-sided. After exposing the label mechanism section and clarifying positive-signal stance, a post-pilot live rerun of IL12B/Crohn produced the correct `supported` verdict with 2 verified quotes and a verified audit (`750af8771d2e0096`). Pilot only: four derived items, no dual annotation or confidence intervals; results and limits in `validation/BENCHMARK_V2_PILOT.md`. |

---

## Operational limits

1. **Keep generated Python disabled on a workstation with secrets.** A subprocess can still read local files, make network requests and consume resources. A separate execution environment is needed before exposing that option to other users.
2. **Treat spend as an estimate.** Fixed token rates and reported usage drive the counter. Concurrent requests can overshoot. When a provider omits usage, tokens are estimated from text length (about four characters a token) and the report says how many calls were estimated. Use provider-side spending controls for paid workloads.
3. **Review results before acting.** A model can misinterpret a correctly cited record. The chemistry fallback is a heuristic and seven external tool registrations are placeholders. Validate adapter responses against fixtures and measure review quality on a labeled evaluation set before making performance claims.
4. **Plan for long runs.** Job history is capped at 100 records. Artifacts, questions, steering history and disk logs still grow. `--resume <run-dir|latest>` rebuilds the board from `events.jsonl` (design and limits in `mycelia/resume.py`). Jobs in flight at a stop are cancelled and re-planned, and spend from a killed cycle after its last logged job is not recovered. Requests already in progress may delay shutdown.
5. **Treat files as sensitive.** Logs, Markdown and the HTTP cache can contain research topics and external content. Serve only the web directory. The mock terminal accepts commands against a fixed sample in browser memory. A production shared workspace would require authentication, access control and a retention policy.
6. **Check distribution separately.** The local notice and package metadata do not configure remote repository visibility, change Git history or remove previously distributed copies.

## Verification

Run from the repository root after installing the launcher with `uv tool install --editable .`.

```sh
python3 -m unittest discover -s tests
mycelia --demo
mycelia --demo --step
node --test tests/console.test.cjs
mycelia --list-tools
python3 -m http.server 8020 --bind 127.0.0.1 -d web
```

Offline tests cover the harness, dashboard and keyboard. The integration
suite uses the non-demo provider adapter with simulated HTTP responses and
a local catalog. Tests cover duplicate submissions, changed records, access
failure, retry delays and a CLI subprocess receiving SIGTERM. A POSIX
pseudoterminal exercise checked automatic completion, command selection,
record inspection, window resizing and terminal restoration. The images in
the README render frames from those sessions.

The original walkthrough was checked in a browser at desktop and narrow
widths. The latest mock console was checked with Node and a simulated DOM.
A browser was unavailable for the final visual pass. The terminal film used a live
ChatGPT sign-in through Codex with GPT-6-Luna at high reasoning. The recorded
sample made three worker calls and three review calls over synthetic documents.
Other live providers, external databases, GPU tools, native Windows terminals
and deployment remain unverified.
