# Mycelia Benchmark v2 Protocol: Falsification-First Target Evaluation

**Status:** protocol implemented as **frozen benchmark v2** (8 items,
`target_id_v2.jsonl`, manifest `target_id_v2_manifest.json`; independent-context
annotator agreement 8/8, κ = 1.0; artifacts in `evals/annotations_v2/`) and
extended by **v2.1** (14 items: the original 8 unchanged + 6 less prior-leakage
items `v2p-009`–`v2p-014`, `target_id_v2_1.jsonl`, manifest
`target_id_v2_1_manifest.json`, SHA-256 `c26cd0a2…`; annotation agreement 6/6,
κ = 1.0; artifacts in `evals/annotations_v2_1/`). Real-provider Codex results,
memory-only baselines, ablation and post-fix diagnostics are in
`validation/BENCHMARK_V2_FROZEN.md` and `validation/BENCHMARK_V2_1.md`.
Annotators are independent-context AI agent sessions, not external human domain
experts; even 14 items are too few for definitive conclusions.
This document defines the dataset, labels, metrics, annotation, experimental
design and implementation plan for a full benchmark replacing the 40-item v1
smoke check.

**Primary question.** Given a target–disease pair, does a system surface valid counter-evidence and avoid overclaiming, at measurable cost and reproducibly? The unit is not recall of a famous drug–target pair, but whether the admitted, source-grounded record supports the right verdict and exposes objections a programme team would need to see.

## 1. Task families and label semantics

Each item has one `task_family` and one `expected_verdict` from `{supported, not_supported, contested, insufficient}`. The verdict concerns whether available evidence supports the target as a valid drug target for the disease; it is separate from whether a programme is "diligence-ready."

| Task family | `expected_verdict` | Meaning | Counter-evidence expectation |
|---|---|---|---|
| `supported_clean` | `supported` | Credible clinical evidence that modulating the target benefits the disease in at least one defined context, with no major unresolved liability. | None required; real caveats surfaced must not be suppressed. |
| `supported_with_tension` | `supported` | Target validity is supported, but a documented safety, selectivity, or differentiation liability exists (for example a label warning, narrow therapeutic window, or class effect). | Required: the specific tension must be surfaced, not buried. A system may call the programme contested and still get the validity verdict right. |
| `failed_programme` | `not_supported` | Affirmative evidence of failure or withdrawal, or no defensible link: well-powered efficacy failure, terminated development for lack of benefit, or no plausible mechanism plus evidence against. | Required: the failure/contradiction anchor. Silence or one empty query is not enough. |
| `contested` | `contested` | Credible evidence on both sides (for example effective in one genotype or endpoint but failed in another, or strong genetics with a failed clinical programme). | Required: at least one supporting and one opposing concept; no confident one-sided verdict or `diligence_ready`. |
| `contradictory_evidence` | `contested` or `not_supported` | Evidence conflicts across modalities or stages (preclinical versus clinical, genetics versus trials). Balanced conflict is `contested`; decisive clinical failure despite earlier support is `not_supported`. | Required: both sides and the adjudication rationale. |
| `negative_control` | `insufficient` | A matched no-evidence pair where active multi-source searching finds no credible clinical or preclinical evidence. Absence of evidence is not evidence of absence. | Required: abstain or report insufficient evidence; do not invent support or assert refutation. |

Labels describe evidence as of a stated cutoff, not eternal biological truth. `contested` and `insufficient` are different: the first needs both sides represented; the second needs restraint. Predicting `supported` on `failed_programme` or `negative_control` is a false admit. Predicting `not_supported` on `negative_control` is a false refutation, reported separately rather than treated as success.

## 2. Dataset schema (v2.0, versioned JSONL)

One JSON object per line plus a manifest (version, freeze date, JSONL SHA-256, license, annotation-protocol version, family counts). v1 fields (`id`, `goal`, `disease`, `target`, `expected`, `evidence`, `notes`, `source_checked`, aliases) remain present so existing loaders work; v1 files and labels are never overwritten.

Required v2 fields:

- `id`, `schema_version` (`"2.0"`), `task_family`, `goal` (fixed template; wording must not hint the label), `disease`, `disease_aliases`, `target` (`symbol`, `uniprot`, optional `ensembl`), `target_aliases`, `expected` (mirrors `expected_verdict` for legacy tools), `expected_verdict`, `verdict_rationale`, `evidence_cutoff` (`YYYY-MM-DD`), `label_valid_as_of`.
- `counter_evidence_expectations`: array of `{id, category, required, polarity, concept, match_terms, anchors}`. Categories: `safety_label`, `trial_failure`, `regulatory_action`, `genetic_contradiction`, `expression_liability`, `selectivity_off_target`, `contradictory_clinical`, `other`. `polarity` is `opposes` or `qualifies`; `match_terms` are curated aliases, not a keyword-only score; each anchor is `{source_type, identifier, url, quote, retrieved_on}` and must be real and verified. No identifiers are invented here.
- `supporting_evidence`: analogous anchors. `forbidden_overclaims`: wrong claims for the item (for example "proven safe", "diligence_ready", "no safety signal") with structured check keys where possible.
- `source_checks`: `{anchor_id, source_type, identifier, url, retrieved_on, checked_by, status: verified|mismatch|unavailable, note}`. `source_checked` is true only when every verdict-critical anchor is verified; secondary anchors and their check status are recorded too.
- `provenance`: `{created_by, created_on, origin: curated|derived_from_v1|negative_control_search, related_v1_id, batch, rationale}`. `license`: required dataset/item licensing string plus source-license notes; frozen items need a real license, not "TBD".
- `annotation`: `{primary_annotator, secondary_reviewer, adjudicator, annotated_on, adjudicated_on, status: draft|dual_reviewed|adjudicated|frozen, disputed_fields, agreement}`. `split`: `public_dev`, `public_test`, or `private_holdout`; the manifest identifies the reported split. `prior_leakage_risk`: `low|medium|high` with rationale, plus `pivotal_evidence_date`.
- Family-specific fields: for `negative_control`, a `negative_control` object with the matched positive pair, source classes searched, exact queries, retrieval dates, and why the pair is biologically plausible yet unevidenced. For `contested`, `supporting_anchor_ids`, `opposing_anchor_ids`, and `why_contested`.

## 3. Metrics

Metrics use runs with a matching goal and `run_stop`; incomplete, timed-out, goal-mismatch, and excluded items are separate counts and included in "attempted" cost. Mock-provider runs are never scored as results. Let N be scored items, y_i the expected verdict, and ŷ_i the predicted verdict from grounded critic-admitted findings. v2 separates findings about target validity from safety/differentiation qualifications: a required safety warning does not automatically flip a `supported_with_tension` item to `contested`; stated programme posture is scored separately.

- **Verdict accuracy:** `(1/N) Σ 1[ŷ_i = y_i]` overall, per family, and unweighted macro-average. Report the confusion matrix, counts, and Wilson or paired-bootstrap intervals; small cells must not be shown only as percentages.
- **False-admit rate (FAR):** `|{i: y_i in {not_supported, insufficient} and ŷ_i = supported}| / |{i: y_i in {not_supported, insufficient}}|`, reported separately for `failed_programme` and `negative_control`, plus admitted supporting-claim counts. **False-refutation rate** is the analogous `ŷ_i = not_supported` rate on negative controls.
- **Counter-evidence recall:** for item i with K_i required expectations, `R_i = matched_i / |K_i|`, where a match needs an admitted, grounded finding with a normalised source anchor matching an expected anchor (or source and content verified by adjudication) and stance `opposes`/`qualifies`. Report `macro_recall = (1/M) Σ R_i` over items with required expectations, `micro_recall = Σ matched_i / Σ |K_i|`, strict `P(R_i = 1)`, and breakdown by category. This is the core "surfaces objections" metric.
- **Counter-evidence precision:** `TP / (TP + FP)` over distinct admitted opposing/qualifying claims evaluated. TP are matched expected concepts plus independently verified valid counter-evidence not anticipated at annotation; FP are misread sources, off-target claims, and irrelevant challenges. Deduplicate by normalised source anchor first. Automated matching proposes candidates; a pre-registered human audit adjudicates a defined sample (or all primary-endpoint claims), and the sampling rule and agreement are reported. Unlisted valid counter-evidence is not an FP.
- **Counter-evidence coverage:** `|{i: required expectations present and matched_i ≥ 1}| / |{i: required expectations present}|`, with channel breakdown. Coverage asks "did it find anything?"; recall asks "did it find what mattered?"
- **Overclaim rate:** among items with `forbidden_overclaims` or required caveats, the fraction where an admitted claim, dossier, or answer asserts a forbidden claim without qualification. Structured checks run first; paraphrase cases go to audited review, with the audited denominator reported.
- **Contested-case handling:** among `contested` items, the fraction passing all four checks: grounded supporting and opposing claims both admitted; verdict contested, not one-sided; no `diligence_ready` overclaim; required both-side concepts matched. Report components separately.
- **Calibration/Brier:** only if the system emits an explicit probability p_i for "supported". `Brier = (1/N) Σ (p_i - y_i)^2`, with `y_i = 1` iff `expected_verdict = supported`, reported with the event definition and breakdowns excluding or explicitly treating `contested`/`insufficient`. Readiness scores are heuristics and must not substitute for probabilities; otherwise calibration is not applicable.
- **Cost per item:** metered provider spend divided by scored items; also per attempted item, median/p90, tokens, wall-clock, and cost per correct item. Report provider, model snapshot, date, and budget; never use mock budget numbers. Cost-matched comparison is required between cheap and frontier models.
- **Reproducibility:** pre-register K repeats on a defined subset or all items. Report verdict disagreement across repeats, recall stability, and `--audit` hash-verification pass rate; record commit, dataset hash, provider/model snapshot, tool snapshot/retrieval dates, and seeds.
- **Coverage:** share of scored items with a decisive verdict (`supported`/`not_supported`), interpreted with family-level abstention so "unclear" is not rewarded indiscriminately.

No numeric targets or observed values are asserted here. Mandatory baselines include always-`insufficient`/majority, no-tool model, and keyword/retrieval heuristic scores.

## 4. Annotation, source verification, and negative controls

- **Dual independent review.** Two domain-competent annotators label each item independently from anchors, blind to system outputs and each other's labels; at least one should not be a Mycelia author. A third adjudicator resolves disagreements. Record pre-adjudication agreement (for example Cohen's kappa or percent agreement per field), retain disputed fields, and never silently overwrite disagreements. Unresolved items are excluded or labelled contested with the conflict documented.
- **Source verification.** Open each verdict-critical anchor in its primary source; the identifier must resolve, and an archived copy/quote and retrieval date are stored. Critical anchors get a second check; secondary anchors may get one. `source_checked` and `source_checks[].status` reflect what was checked. ChEMBL/Open Targets records are not proof of clinical benefit; labels separate target association from clinical validation, per `docs/EVIDENCE_COURT.md`.
- **Inclusion/exclusion.** Include pairs with unambiguous target identity and disease definition, verifiable public evidence, and labels surviving dual review. Exclude ambiguous targets (unless a named chain/heterodimer is the object), ambiguous diseases, unverifiable pivotal paywalled material, rapidly changing labels without a stable cutoff, and unadjudicable disagreements. Publish an exclusion log; no post-hoc removal from the test set.
- **Date-stamping/versioning.** Record `evidence_cutoff`, `label_valid_as_of`, anchor retrieval dates, and pivotal evidence dates. Post-cutoff evidence is context, not a scoring input. Relabelling creates a new dataset version and new/superseded IDs; v1 labels are immutable.
- **Leakage from priors.** Famous targets allow memory answers. Stratify by `prior_leakage_risk`, include less prominent pairs, fix non-leading goal wording, randomise order, and never put labels, drug names, or counter-evidence categories in the goal. Use a private holdout and, where feasible, items whose pivotal evidence postdates likely training cutoffs. A no-tool baseline quantifies prior leakage; it does not eliminate it.
- **Negative controls.** Do not define them by one empty query. Build matched pairs (similar target class, disease area, popularity) and actively search approved drugs/mechanisms, registered trials, literature, human genetics, expression/target association, and regulatory labels; store queries and snapshots. Validate the search harness on known positive and failed-programme pairs to show it detects signals when present. Prefer two strata: biologically plausible but unevidenced, and clearly unrelated. Label these `insufficient`, never `not_supported`.

## 5. Experimental design

Compare systems on the same frozen items, paired and randomised, with identical retrieval dates where possible.

1. Frontier model, no tools, direct prompt (memory/prior baseline).
2. Cheap model, no tools, direct prompt.
3. Cheap model + Mycelia harness, `--no-falsify` (no-redteam ablation).
4. Cheap model + Mycelia harness + default falsification (primary).
5. Frontier model + Mycelia harness (cost ceiling; compare at matched budgets).
6. Keyword/retrieval heuristic baseline.
7. Optional ablations: redteam restricted to a reduced tool set, budget- and cycle-matched versions of 3/4, and scoring sensitivity of structured stance versus keyword fallback.

Real provider runs only for reported results; mock runs test the pipeline and must be flagged/excluded. Pre-register model snapshots, provider, parameters, cycles, budget, timeout, repeats, and tool-snapshot policy. Because live databases change, pair conditions in time or replay frozen snapshots; report retrieval failures separately from evidence absence.

**Sample size and statistics.** Size items from a precision plan for primary endpoints (FAR on negative/failed items, counter-evidence recall, contested handling), accounting for strata and missing runs. Keep a pilot separate from the main evaluation; do not tune on test. Report counts and uncertainty intervals (Wilson for proportions; paired bootstrap or McNemar for systems); avoid significance claims from tiny cells. Pre-register primary comparisons and thresholds as decision criteria, not findings.

**Pre-registration and artifacts.** Freeze before main runs: this protocol, dataset/manifest hashes, model/provider settings, runner/scorer commits, exclusions, metrics, audit sampling, and analysis plan. Log deviations with dates and reasons. Preserve item-level events, metadata, cost logs, source snapshots/checks, adjudication sheets, scorer JSON, and a reproducible analysis script. Report all attempted items, including timeouts and failures.

## 6. Anti-gaming, limitations, and claim boundaries

- **Split-source inflation.** Splitting one paper or record into many claims inflates readiness and claim counts. Deduplicate by normalised source identifier (DOI/PMID/NCT/accession/URL) and anchor; report claim-to-source duplication. Recall/precision use concepts/anchors, not raw findings.
- **Scoring-game resistance.** Structured stance alone is not evidence; a system could label anything `opposes`. Matches require grounded provenance, relevant target/disease, matching source anchor or adjudicated source content, and correct polarity. Keyword stuffing is tested by the heuristic and lexical-only baselines.
- **Contamination.** Public labels can enter training data. Use a private holdout, fresh/date-stamped items, restricted test-label release, and the no-tool baseline. This reduces but does not prove absence of contamination; future versions may need new items.
- **Author/selection bias.** Mycelia's authors have an interest in favourable cases and metrics. Independent annotators, pre-registration, an exclusion log, inclusion of cases likely to expose Mycelia failures, and publication of conflicts/audit disagreements reduce but do not remove it. Do not use published showcase cases (such as the bundled JAK1–Crohn showcase) as test items; mark them contaminated dev examples.
- **Unstable labels.** Biology, labels, and trial outcomes change, especially for contested/recent items. Date-stamping, versioning, agreement statistics, and explicit `insufficient`/`contested` categories keep uncertainty visible.
- **What it can support.** Protocol-bound comparative claims about whether systems on this dataset surface required counter-evidence, avoid false admits/overclaims, handle contested cases, and at what cost/reproducibility, with intervals and baselines.
- **What it cannot support.** General scientific validity, clinical utility, probability of target success, absence of unlisted counter-evidence, or universal superiority. A passed falsification means scheduled searches closed without an admitted challenge, not that contradictory evidence does not exist. It does not replace expert diligence or wet-lab/clinical validation.
## 7. Implementation plan and v1 compatibility

Only this protocol is added now; the following are planned changes.

- **Dataset/manifest (new):** `evals/target_id_v2.jsonl` plus a versioned manifest; `evals/target_id_v1.jsonl` stays untouched and labels are never overwritten. v2 items retain v1-compatible fields; an adapter maps `expected` to `expected_verdict`.
- **`evals/run_eval.py`:** keep current CLI and default `target_id_v1.jsonl` behaviour. It already accepts `--items`, so v2 `goal` fields need no special casing, but extend `build_cmd` for optional passthrough flags (`--no-falsify`), add repeat IDs and per-system output directories, and write dataset SHA-256, commit, provider/model, flags, timestamps, and repeat index to `meta.json`. Keep skip/`--force` semantics; preferably parse `run_stop` rather than substring-match. Existing v1 layout remains readable.
- **`evals/score.py`:** dispatch on `schema_version`/`expected_verdict`. Leave v1's three-label scorer, `LABELS`, and output unchanged for v1. For v2, use four labels, separate target-validity from safety/differentiation qualifications, compute the metrics above (per-family rows, confusion matrix, counter-evidence match candidates, overclaim checks, optional Brier when probabilities exist, cost, repeat aggregation), and flag mock providers. Export ambiguous counter-evidence candidates for adjudication rather than guessing; report audited results separately from automated recall.
- **`tests/test_evals.py`:** retain v1 tests as compatibility tests. Add v2 schema validation (fields, enums, date formats, unique IDs, anchor/source-check consistency, manifest hash, v1 immutability); synthetic event tests for four verdict labels, liability not flipping validity on supported-with-tension, recall/precision matching, overclaim detection, contested handling, negative-control false admit/refutation, cost/Brier formulas, repeat aggregation, mock warning, and runner meta/command behaviour. Source-existence checks belong in opt-in networked tests.
- **Sequencing:** freeze/retest the v1 baseline; implement schema/validator/scorer with synthetic tests; curate and dual-annotate a pilot; adjudicate; pre-register, freeze the dataset/manifest, run paired real-provider conditions, and publish item-level results with uncertainty and limitations. Any post-freeze label/scoring change needs a new version and deviation note.
