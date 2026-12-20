# Mycelia — Investor Materials

**As of 19 December 2026.** Private-preview, pre-seed, pre-revenue software for computational biology. This directory indexes the pitch materials and explains how to verify every product fact in them.

## Contents

| File | What it is | Length |
|---|---|---|
| [`docs/INVESTOR_THESIS.md`](../docs/INVESTOR_THESIS.md) | Full investor narrative: thesis, problem, Evidence Court, why now, market, business model, GTM, competition, moat, traction, 12-month roadmap, $2.5M ask, risks, team and sourced caveats | ~3,500 words |
| [`investor/Mycelia_Investor_Deck.pptx`](Mycelia_Investor_Deck.pptx) · [`investor/Mycelia_Investor_Deck.pdf`](Mycelia_Investor_Deck.pdf) | 17-slide pre-seed investor deck with speaker notes, including the frozen benchmark v2 results and honest limits | 17 slides |
| [`investor/ONE_PAGER.md`](ONE_PAGER.md) | One-page teaser with core thesis, 3 problem stats, what is built, JAK1 proof point, market range, pricing hypotheses, ask and website contact | ~590 words |
| [`investor/DEMO_SCRIPT.md`](DEMO_SCRIPT.md) | Five-minute live demo using real commands, a `dossier.html` walkthrough, a 60-second cut and anticipated Q&A | — |
| [`investor/README.md`](README.md) | This index, verification steps and pre-send checklist | — |
| [`investor/INVESTOR_FAQ.md`](INVESTOR_FAQ.md) | Companion investor and scientist Q&A / objection handling (diligence document; adds no claims beyond the verified product state) | — |
| [`investor/FINANCIAL_MODEL_NOTES.md`](FINANCIAL_MODEL_NOTES.md) · [`investor/Mycelia_Financial_Model.xlsx`](Mycelia_Financial_Model.xlsx) | Companion illustrative financial model notes and editable spreadsheet; every forward-looking figure is an assumption or plan, not a forecast | — |
| [`web/thesis.html`](../web/thesis.html) | Public-facing thesis page (local, reviewed; deployment blocked on Vercel credentials) | — |
| [`validation/BENCHMARK_V2_FROZEN.md`](../validation/BENCHMARK_V2_FROZEN.md) | Frozen 8-item benchmark v2 results, baselines, failure analysis and limits | — |
| [`validation/BENCHMARK_V2_1.md`](../validation/BENCHMARK_V2_1.md) | 6-item less prior-leakage v2.1 extension (14-item dataset), annotation agreement and real-Codex vs memory-only results | — |
| [`docs/EVIDENCE_COURT.md`](../docs/EVIDENCE_COURT.md) | Technical protocol: falsification, rubric, dossier, audit and limits | — |
| [`docs/WATCHLIST.md`](../docs/WATCHLIST.md) | Evidence Watchlist: versioned project refresh, change alerts, CLI/cron scheduling, browser and MCP access | — |
| [`showcase/jak1-crohn/`](../showcase/jak1-crohn/) | Prebuilt verified public-record snapshot: dossier, ledger, events and report | — |

## Honesty conventions used in these materials

- **Facts** are repository-verified as of 19 Dec 2026: working product; **38 registered / 30 live keyless tools**; **7 roles** including redteam; **546 offline tests passing**; verified JAK1/Crohn showcase (**Corroborated · Contested · 75/100**, audit id `75d19183aee545d3`).
- **Not claimed:** no paid customers, no announced design partners, no independent human-expert benchmark score, no regulatory clearance, no wet-lab validation, no peer-reviewed methods paper. An 8-item frozen benchmark v2 pilot scored 5/8 verdicts with 0/3 false-admits, 0.833 counter-evidence recall and 23/23 quotes verified; a memory-only baseline scored 7/8 because of high prior leakage, and an AI-session-annotated set is not external human validation. A 6-item less prior-leakage extension (`evals/target_id_v2_1.jsonl`, combined 14 items) scored 6/6 on one real-Codex run (18/18 quotes verified, 6/6 audits verified) vs memory-only 5/6; it is small and AI-annotated, not external validation (`validation/BENCHMARK_V2_1.md`). Pricing ($20k/6-week pilot, $30k/year team, $150k–$400k/year enterprise), bottom-up market sizing (2,000 teams × $60k ACV), milestones and use of funds are **hypotheses or plans**, clearly labelled.
- **Third-party estimates** (vendor forecasts, HHS ASPE/JAMA model, BIO/Informa/QLS cohort, Deloitte, Epoch AI, benchmark preprints) are linked at the point of use and in the thesis sources section. They are not independent audits; preprints are not peer-reviewed.
- **JAK1 showcase:** a **curated public-record snapshot retrieved 2026-12-19, parsed deterministically with no model calls — not a live LLM run.** `--audit` is a content-hash integrity check, not a cryptographic signature or scientific validation.
- **Team:** only founder Chetan Chekuri is named. Planned hires (two engineers and a computational biologist / scientific lead) are plans, not current employees. No advisors or design partners are announced.
- **Contact:** only via https://mycelia-livid.vercel.app. No email address is published or invented; the website waitlist form is not yet enabled.
- **No existing repository files were edited** to create these materials.

## Verify the product facts

Run from the repository root on Python 3.10+ (an installed `mycelia` command also works; `python3 -m mycelia` is equivalent):

```sh
# 1. Offline test suite — expect 546 tests and OK
python3 -m unittest discover -s tests

# 2. Audit the bundled JAK1 showcase — expect "verified", audit id 75d19183aee545d3,
#    13 admitted claims, 1 conflict, 10/10 falsification checks closed, all files ok
python3 -m mycelia --audit showcase/jak1-crohn --no-color

# 3. Rebuild the showcase into a scratch directory (does not modify showcase/)
python3 -m mycelia --showcase --run-dir /tmp/opencode/mycelia-showcase-check --no-color
#    Open the printed dossier.html; expect Corroborated · Contested · 75/100

# 4. Inspect registry and role scoping — expect "33 tools registered, 25 available"
python3 -m mycelia --list-tools --no-color

# 5. Run the offline synthetic demo (falsification disabled in demo mode)
python3 -m mycelia --demo --run-dir /tmp/opencode/mycelia-demo-check --no-color
```

Expected audit details (19 Dec 2026): provider `public-snapshot`, cycle 2, 1 group, 13 admitted claims (10 support / 1 oppose / 2 qualify, 1 deferred), 12 distinct sources, 1 conflict, 4 open questions, score breakdown 30 + 20 + 15 + 0 + 10 = 75.

## Rebuild and update the materials

These documents are hand-authored Markdown; there is no build script. To refresh them after a product or evidence change:

1. **Re-run the verification block above.** Rebuild the showcase with `python3 -m mycelia --showcase --run-dir /tmp/opencode/mycelia-showcase-check` and copy nothing over `showcase/` unless you intend to refresh the bundled case (that modifies an existing tracked artifact; do it deliberately and commit it).
2. **Update every changed number in all four files** (thesis, one-pager, demo script, this README): audit id, test count, tool count, claim/source counts, score, date.
3. **Re-check word targets:** `wc -w docs/INVESTOR_THESIS.md` should stay around 2,500–3,500; `wc -w investor/ONE_PAGER.md` around 450–600.
4. **Re-check every market/cost/benchmark URL and figure** in the thesis sources section before sending; vendor estimates and preprints may update. Keep the caveats attached.
5. **Check the honesty invariants:** JAK1 is described as a curated public-record snapshot with deterministic extraction and **no model calls** (not a live LLM run); no invented customers, revenue, partnerships, team members, advisors, clinical results, regulatory clearance or Mycelia accuracy numbers; only Chetan Chekuri is named; ask is $2.5M pre-seed for 18 months with 45/25/15/15 use of funds.
6. **If `web/thesis.html` changes,** remember the public site is deployed by hand with the Vercel CLI (`vercel deploy --prod` from the repository root), not on push.

## Pre-send checklist

- [ ] `python3 -m unittest discover -s tests` → 546 tests, OK
- [ ] `mycelia --audit showcase/jak1-crohn` → verified, `75d19183aee545d3`
- [ ] `mycelia --showcase --run-dir /tmp/opencode/mycelia-showcase-check` → dossier opens, 75/100 contested
- [ ] `mycelia --demo` → runs offline with simulation banner
- [ ] No paid-customer/revenue/partnership/team claims added
- [ ] Market range shows all four vendor forecasts with URLs and the ~3× base-spread caveat
- [ ] Pricing tiers labelled hypotheses; ask and 45/25/15/15 allocation match `web/thesis.html`
- [ ] Contact is https://mycelia-livid.vercel.app only
