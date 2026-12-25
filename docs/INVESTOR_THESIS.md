# Mycelia — Investor Thesis

**The Evidence Court for computational biology — AI research that tries to prove itself wrong.**

*Pre-seed narrative · as of 19 December 2026 · Private preview, pre-revenue*

> **How to read this.** **Facts** describe working software verified 19 Dec 2026. **Third-party estimates** (vendor, consultancy, model-based) are labelled and linked; they are not independent audits and preprints are not peer-reviewed. **Hypotheses and illustrations** cover unvalidated pricing, market sizing and plans. Roadmap items are goals. Mycelia has no paid customers, announced design partners, independent human-expert benchmark score, regulatory clearance or wet-lab validation.

## 1. Thesis

Every drug programme begins with a judgment call on a target. Most evidence needed to stress-test that bet is public — trials, labels, adverse events, genetics, expression, structures, chemistry, pathways — but scattered across a dozen interfaces and read by tools optimised to find support, not the trial failure or boxed warning that kills the thesis.

**Mycelia is the Evidence Court for computational biology: a self-falsifying AI research harness that turns public biomedical evidence into decision-ready, auditable dossiers.** Given a goal, role-scoped agents retrieve records and ground each claim in a tool result. Deterministic gates reject ungrounded claims before any model call; a critic admits survivors. Admitted supporting claims are then queued for an adversarial **redteam** pass that searches for counter-evidence; a run that reaches its limit can end with checks still open. Conflicts are shown side by side, scored on a transparent rubric and exported with a content hash.

**Thesis: the scarce asset in AI-assisted drug discovery is not another fluent answer but a defensible, falsifiable evidence record showing what survives scrutiny — and what does not.** Mycelia does not discover drugs; it produces computational dossiers for expert review and wet-lab validation, and is decision support — not a clinical verdict, medical device or regulatory tool.

## 2. The problem

**Fragmented.** Target association, genetics, expression, structure, potency, trials, labels and safety live in separate databases; a target memo takes days and can still miss the safety signal that matters.

**One-sided and opaque.** A citation is not an audit trail. A critic checking a claim against its own source cannot catch a claim supported by one source but contradicted by another.

**Wrong early bets are costly — model-based estimates.** HHS ASPE / JAMA Netw Open estimate nonclinical work at **40% of expected capitalized cost per approved drug — $353.5M of $879.3M** — on **$11.8M cash and 31 months per candidate**, with an **8.5% target-to-market probability** in a 2000–2018 model (2018 dollars, 11% cost of capital; nonclinical spend extrapolated at 44.6% of clinical because data are sparse) ([ASPE](https://aspe.hhs.gov/reports/drug-development); [JAMA](https://pmc.ncbi.nlm.nih.gov/articles/PMC11214120/)). These are model estimates, not a forecast for any programme.

**Attrition is severe.** Likelihood of approval from Phase I was **7.9%** in 2011–2020; only **28.9%** of Phase II candidates advanced ([BIO / Informa / QLS, 2021](https://go.bio.org/rs/490-EHZ-999/images/ClinicalDevelopmentSuccessRates2011_2020.pdf)). Deloitte estimates **$2.671B cost per late-stage asset in 2025** and **7.0% IRR** (**2.9% excluding GLP-1**) — an asset-cost metric, not per-approved-drug ([Deloitte, May 2026](https://www.deloitte.com/uk/en/about/press-room/weight-loss-drugs-boom-drives-pharma-r-and-d-returns.html)). **No reliable public preclinical failure rate exists.** Industry metrics start at Phase I; "90% of preclinical programmes fail" is unsourced unless tied to a defined cohort.

**Agents are useful but unreliable.** The best model solved **40.2% of 502 SMDD-Bench tasks** (May 2026 preprint) ([arXiv](https://arxiv.org/abs/2605.21740)); the top agent solved **51.6% of 82 DrugDiscoveryBench tasks** at publication (June 2026) ([Scale / Phylo](https://labs.scale.com/papers/drugdiscoverybench)). Scale notes agents dropping constraints or steps; Mozi cites irreproducible trajectories and compounding hallucinations ([Mozi](https://arxiv.org/abs/2603.03655)). Results are publication snapshots. The buyer's question is not "can a model write a memo?" but "can I defend this decision — and what would change my mind?"

## 3. The product: the Evidence Court

Mycelia is a working command-line harness. A deterministic Evidence Court sits after the model-driven loop; the loop can be wrong, and the case file makes that visible.

1. **Plan and retrieve.** An orchestrator with no science tools plans parallel jobs. Role-scoped workers see only their own tools (of 38 registered: redteam 12, literature 13, target 19) so selection stays reliable as the registry grows. Seven roles: literature, target, structure, chem, clinical, compute and redteam.
2. **Gate and verify.** Free deterministic gates run first: is there a tool call behind the claim; did the search match anything; does the SMILES parse; is this a refusal? Only survivors reach the critic, which checks each claim against its tool result.
3. **Try to refute.** Every admitted supporting claim queues a falsification question, and the loop adds a redteam job even if the planner forgets. A run limit can still end the run before every check is done. Redteam searches terminated or failed trials, regulatory warnings, adverse-event signals, contradictory genetics or expression, and chemical liabilities. It submits only grounded counter-evidence (`opposes` or `qualifies`); if the claim survives, it returns no finding and records sources checked. Raw results are never harvested as refutations, and a failed job cannot manufacture a pass.
4. **Decide and audit.** Claims carry a stance and `{subject, predicate, object}`. A deterministic ledger groups them, links challenges, counts independent channels and source domains, and computes a transparent 0–100 score: **breadth 30** (6 per channel), **triangulation 20** (5 per source domain, max 15, +5 if ≥2 tools), **translational 20** (clinical 10, genetics 5, safety/regulatory 5), **falsification 20** (20 if every support claim closed a check with no admitted challenge; 5 if qualified; 0 if contested/running/not run), **auditability 10** (all claims sourced).

Readiness: Insufficient, Hypothesis, Corroborated, Diligence-ready. Posture (`contested`, `qualified`, `falsification_passed`, `falsification_running`, `not_stress_tested`) is separate; a contested group cannot be diligence-ready even with strong biology.

Each report writes `dossier.md`, self-contained print-friendly `dossier.html` (no JavaScript or external assets, strict CSP, escaped text), `evidence.json` (ledger, rubric, method, `audit_id`) and the report. `mycelia --audit <run-dir|showcase>` rebuilds the ledger offline from `events.jsonl`, compares the content hash and summary counts against `evidence.json`, and checks deliverables — detecting an edited log, stale dossier or missing file.

**Limits.** The score is a transparent heuristic, not a probability of truth or a substitute for expert review or wet-lab validation. It can be gamed by splitting one source into several claims; every claim and source is shown. "Diligence-ready" means ready for expert diligence, never validated. A passed falsification means scheduled searches closed with no admitted challenge, not that contrary evidence does not exist. `--audit` is a content-hash check, not a signature; tool caveats (e.g. FAERS counts are not incidence) are printed in outputs.

## 4. Proof of behaviour: JAK1 / Crohn disease

`mycelia --showcase` builds the bundled case in `showcase/jak1-crohn/` for: *Should a new small-molecule programme target JAK1 for Crohn disease?* **It is a curated public-record snapshot retrieved 2026-12-19, parsed deterministically, with no model calls — not a live LLM run.** It uses the real ledger and report writers, is labelled `provider=public-snapshot`, and carries a snapshot banner.

Verified by `mycelia --audit showcase/jak1-crohn` on 19 Dec 2026 (audit id `75d19183aee545d3`):

- **13 admitted claims, 12 distinct sources:** 10 support, 1 opposes, 2 qualify, plus 1 deferred and excluded from the score.
- **Support — 10 claims across 7 channels:** Open Targets ranks JAK1 **#14 of 6,355** Crohn targets (score 0.564); Phase 3 NCT03345836 and Phase 2 NCT02782663 upadacitinib trials completed with posted results; the DailyMed RINVOQ label (effective 2026-11-19) indicates upadacitinib for Crohn after TNF-blocker failure; ChEMBL has 17 JAK1 mechanism records (9 at phase 4) and 14,914 IC50 records in nM (3.0 and 11.0 nM examples); PDB 6DBN (ligand-bound, 2.48 Å), AlphaFold v6, Reactome (31 pathways), STRING (high-confidence STAT/cytokine network) and reviewed UniProt P23458 (1,154 aa, 52 PDB links) supply structure and systems context.
- **Counter-evidence, admitted alongside support:** the FDA **boxed warning** on RINVOQ (serious infections, mortality, malignancies, MACE, thrombosis) **contradicts** the indication claim. Human Protein Atlas low tissue specificity and **85,284 FAERS spontaneous reports** mentioning upadacitinib **qualify** the case (not incidence; no causation). Deferred: GWAS Catalog v2 returned 0 curated JAK1 + Crohn associations (of 144 general JAK1 associations); ClinVar's 27 matching pathogenic/likely-pathogenic records include multi-gene copy-number variants.
- **Result: Corroborated · Contested · 75/100** (breadth 30 + triangulation 20 + translational 15 + falsification 0 + auditability 10). Decision: *"Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed."* Ten of ten falsification questions closed; 1 conflict, 4 open questions and next checks remain (expert adjudication, a named safety mitigation, resolving the deferred genetics gap).

## 5. Why now

**Inference economics flipped.** Epoch AI estimates fixed-capability inference cost fell roughly **47% per quarter since 2023 (~13× per year)** ([Epoch AI, Sep 2026](https://epoch.ai/publications/the-plunging-price-of-thought)); caveat: multi-call agents can raise total spend. Deterministic gates mean only grounded survivors cost a critic call.

**Public biology is API-shaped.** Open Targets 26.06 publishes **42.4M evidence strings and 17.2M associations across 78.7k targets** ([Open Targets](https://platform-docs.opentargets.org/release-notes)); ChEMBL 36 lists **2.8M compounds and 17.8k targets** ([EMBL-EBI](https://www.ebi.ac.uk/about/news/updates-from-data-resources/chembl-36)); ClinicalTrials.gov lists **612,549 studies** (Nov 2026) with a free REST API v2 ([trends](https://clinicaltrials.gov/about-site/trends-charts); [API](https://clinicaltrials.gov/data-api/api)). A keyless adapter layer composes a live evidence base without a lab.

**Harness quality moves outcomes.** DrugHarness reports lifting a cheap model's affinity accuracy from **62.2% to 81.1%** with no model change on its benchmark (Oct 2026 preprint, not peer-reviewed) ([arXiv](https://arxiv.org/abs/2610.23791)). On DrugDiscoveryBench, GPT-5.5 scored **51.6%** with mini-SWE-agent versus **43.9%** in Codex (both xhigh) at publication ([Scale](https://labs.scale.com/papers/drugdiscoverybench); [Phylo](https://phylo.bio/blog/drugdiscoverybench)). Harness effects can be large even for a fixed model.

**Expectations for auditability are emerging.** FDA's January 2025 draft guidance sets a **seven-step credibility framework** for AI in regulatory decisions; CDER saw **more than 500 AI-containing submissions in 2016–2023** ([FDA](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/considerations-use-artificial-intelligence-support-regulatory-decision-making-drug-and-biological)). FDA and EMA issued **ten good-AI-practice principles** in January 2026 ([FDA/EMA](https://www.fda.gov/about-fda/artificial-intelligence-drug-development/guiding-principles-good-ai-practice-drug-development)). Regulated buyers need evidence trails, not black boxes.

## 6. Market

**Top-down: large and growing, but vendor forecasts disagree about the base.** These are vendor estimates with proprietary methods and differing definitions, not independent audits.

| Vendor | Base | Forecast | CAGR |
|---|---:|---:|---:|
| [Arizton](https://www.arizton.com/market-reports/ai-in-drug-discovery-market) | $1.71B (2024) | $8.52B (2030) | 30.6% |
| [Grand View Research](https://www.grandviewresearch.com/industry-analysis/artificial-intelligence-drug-discovery-market) | $2.35B (2025) | $13.77B (2033) | 24.8% |
| [MarketsandMarkets](https://www.marketsandmarkets.com/Market-Reports/ai-in-drug-discovery-market-151193446.html) | $3.92B (2025); $5.09B (2026) | $17.56B (2031) | 28.1% |
| [Precedence Research](https://www.precedenceresearch.com/artificial-intelligence-in-drug-discovery-market) | $6.93B (2025) | $17.81B (2035) | 9.9% |

2025/base estimates span roughly **3× ($2.35B–$6.93B)**; CAGRs range **9.9%–30.6%**; forecasts run from **$8.52B (2030) to $17.81B (2035)**. We anchor on the range, not one number.

**Beachhead.** The first buyer is narrower: a CSO, head of computational biology or translational lead at an emerging biotech, translational team or specialist CRO who must defend a target choice and needs a dossier in days.

**Bottom-up (illustrative assumption, not a forecast or verified count).** Assume **2,000** discovery teams and a blended **$60k** ACV hypothesis: a **$120M** annual pool at full penetration; **5% penetration = $6M ARR**. Both inputs must be tested with paid design partners.

## 7. Business model

We sell a dossier, then expand into the evidence record. **All prices are hypotheses; Mycelia has no paid customers yet.**

| Tier | Price hypothesis | Scope | Purpose |
|---|---|---|---|
| **Pilot — discovery sprint** | **$20k / 6 weeks** | One scoped target–disease question, redteam pass, decision-ready dossier, expert walkthrough | Prove value on the buyer's question; calibrate the rubric with real adjudications |
| **Team workspace** | **$30k / year** | Three seats, ongoing dossiers, audit exports, steering, resume, model routing, shared skill library | Land and expand; priced per team, not per token, so customers route each role to the best model |
| **Enterprise — private evidence layer** | **$150k–$400k / year** | Self-hosted/private-cloud, SSO, custom adapters, private data connectors, retention policy, priority support, audit exports | Pharma R&D innovation teams, biotech platforms and CROs |

Each new programme or indication becomes its own evidence record and expansion path. Mycelia is model-agnostic (nine providers plus OpenAI-compatible endpoints), so customers are not locked to one vendor and Mycelia earns a software fee, not a token spread. Pricing and team counts remain hypotheses to test with paid design partners.

## 8. Go-to-market

**Founder-led, land-and-expand, proof before platform.**

1. **Land:** founder-led paid target-diligence pilots ($20k / 6 weeks hypothesis) with emerging biotech, translational teams and specialist CROs — a scoped question and fixed deliverable, not enterprise procurement.
2. **Prove:** a larger benchmark with adversarial negatives, blinded expert review and published case studies of decisions changed by counter-evidence.
3. **Expand:** programme-wide subscriptions, private deployments, custom adapters and CRO/consultancy partnerships.
4. **Compound:** reviewed skills, challenge patterns and adjudications improve routing, rubric calibration and benchmark performance.

No design partners are announced as of 19 Dec 2026; the website waitlist form is not yet enabled and private access is requested via https://mycelia-livid.vercel.app.

## 9. Competition

The category is well funded, but most capital goes to proprietary pipelines, design models and knowledge search; Mycelia sits beside them as a neutral evidence layer. This assessment uses public positioning as of December 2026, is **not exhaustive**, and is not an independent benchmark; absence of a direct equivalent in public materials is not proof none exists.

| Category | Representative players | What they primarily sell (public positioning) | Where Mycelia differs |
|---|---|---|---|
| **Pipeline owners and design platforms** | Isomorphic Labs, Insilico Medicine, Recursion, Relay Therapeutics, Schrödinger | Proprietary programmes, design/co-folding models, simulation software | Vendor-neutral evidence layer across public data and models; usable alongside any design stack |
| **Knowledge and literature platforms** | BenchSci, Causaly, Aitia | Search, causal knowledge graphs, target-biology aggregation | Adversarial redteam, explicit conflicts, readiness rubric, machine-readable ledger, audit check |
| **Generalist science agents** | Biomni, Mozi, DrugHarness | Broad tool use, bioinformatics execution, research orchestration | Falsification-first protocol, role-scoped tools, critic gates, curated dossiers, offline case files |
| **Mycelia** | Working CLI, private preview | Evidence Court: self-falsifying target diligence and auditable dossiers | Try to refute each admitted claim; show both sides; score transparently; expose what is missing |

Adjacent capital: Isomorphic Labs raised **$600M (Mar 2025), $2.1B (May 2026) and $5B (Nov 2026)** ([Isomorphic](https://www.isomorphiclabs.com/articles/isomorphic-labs-announces-series-c-investment-round)); Chai Discovery **$400M at a $3.8B valuation** (Jul 2026) ([Chai](https://www.chaidiscovery.com/news/series-c)).

## 10. Moat (honest: to be earned)

We claim no moat today; a pre-seed company with no paid customers has no proven lock-in. Four sources of advantage we intend to earn:

- **Protocol:** a redteam job the planner cannot skip, stance-aware critic, conflict linking, provenance gates and versioned rubric are replicable in principle but hard to retrofit credibly onto an answer-generation product.
- **Adjudication data:** design-partner challenges, reviews and outcomes show which checks catch real objections and which add noise, improving routing, skill induction and rubric calibration.
- **Evidence record:** once a dossier is the artefact used to defend a target choice, later evidence and decisions accumulate in it; switching costs rise with each programme — if we win the workflow.
- **Model and tool agnosticism:** harness gains stay with the customer and Mycelia as models improve.

We claim no lock-in until design partners, benchmark results and repeat usage exist.

## 11. Traction (facts as of 19 Dec 2026)

- **38 registered tools, 30 live keyless tools** across literature, target, structure, chemistry, clinical/regulatory and cheminformatics. Eight entries are unavailable by default: seven placeholders needing a GPU, licence or heavy install, plus `python_exec` (off by default; not a security sandbox).
- **7 agent roles** — literature, target, structure, chem, clinical, compute and a dedicated **redteam** falsifier — with role-scoped tool access.
- **An offline test suite** (`python3 -m unittest discover -s tests`) covering falsification scheduling, rubric thresholds, dossier escaping, audit tamper detection, resume, showcase offline build and mocked HTTP adapters.
- **Verified JAK1/Crohn showcase:** 13 admitted claims, 12 distinct sources, 10/10 falsification checks closed, 1 conflict, 4 open questions, **Corroborated · Contested · 75/100**, audit id `75d19183aee545d3`. Curated public-record snapshot retrieved 2026-12-19; deterministic extraction; **no model calls**; not a live LLM run.
- **Outputs and operations:** `dossier.md`, self-contained `dossier.html`, `evidence.json`, `report.md/html`, `--audit`, `--resume`, steering, pause/next, provider routing, budget guard, offline `--demo`.
- **First benchmarks, and Mycelia did not win on accuracy:** on 20 held-out questions Mycelia got **14/20**, the same model answering from memory got **19/20**, and the same model with the same tools in a simple loop got 14/20 (3 runs did not finish). On the frozen 8-item set it was 5/8 against 7/8 from memory; on 6 newer items, 6/6 against 5/6. Mycelia called none of the 7 failed targets supported in the held-out set, but called one unclear target supported. The sets are small, single-run and labelled by AI sessions, and most targets are well known (`validation/BENCHMARK_HOLDOUT_20.md`).
- **Evidence Watchlist (next differentiator, working):** saved projects keep versioned evidence briefs and watch schedules; `mycelia --monitor` refreshes due projects, saves each new version and classifies the diff into decision changes, new counter-evidence, safety/label warnings, approvals, trials, changed or removed evidence. Local-first (plain files, no hosted scheduler), with browser, CLI and MCP access (`docs/WATCHLIST.md`).

**Not yet claimed:** no paid customers, no announced design partners, no independent human-expert benchmark score for Mycelia, no regulatory qualification, no wet-lab validation, no peer-reviewed methods paper. These gaps define the raise.

## 12. Twelve-month roadmap (goals, not guarantees)

| When | Goals |
|---|---|
| **Now — Dec 2026** | Evidence Court v0.1 working; Evidence Watchlist MVP (versioned refresh + change alerts); 30 live keyless tools, JAK1 dossier, audit, first small benchmarks; begin design-partner recruitment. |
| **Q1 2027** | **5 paid design partners.** Falsification benchmark v2: **100+ target–disease pairs** with adversarial negatives and structured scoring. Hosted workspace alpha. |
| **Q2–Q3 2027** | **10 design partners.** Redteam for candidate molecules/ADMET; portfolio view; methods preprint with external scientific advisors; security readiness. |
| **Q4 2027** | **Enterprise GA. 15–20 customers; $300k–$500k ARR run-rate goal;** CRO/consultancy partnership; private deployment and audit exports. |

## 13. The ask

**Raising $2.5M pre-seed for an 18-month runway** to turn a working Evidence Court into a validated category leader.

| Use of funds (plan) | Share | What it funds |
|---|---:|---|
| Product and engineering | **45%** | Hosted workspace, enterprise controls, benchmark infrastructure, redteam expansion to molecules/ADMET |
| Scientific validation and advisors | **25%** | Benchmark v2 with adversarial negatives, blinded expert adjudication, external scientific review, methods preprint |
| Go-to-market and design partners | **15%** | Founder-led paid pilots, design-partner recruitment, case studies |
| Infrastructure, security and legal | **15%** | Private deployment, SSO, retention/audit controls, security preparation, legal |

**What the raise must prove:** redteam falsification changes real decisions; a falsification-first benchmark can become a standard; buyers pay for an auditable evidence record.

**Planned team:** founder Chetan Chekuri plus, as planned hires, two engineers and a computational biologist / scientific lead. These are plans, not current employees; no advisors are announced.

**Commercial plan:** 6+ paid design partners over the plan (5 by Q1 2027; 10 by Q2–Q3) and 15–20 customers at a $300k–$500k ARR run-rate goal by Q4 2027. These are plans, not commitments or guarantees; any securities offering would be made only through definitive documents.

## 14. Risks and mitigations

| Risk | How we think about it |
|---|---|
| **Models misread a source** | Gates, a separate critic and redteam reduce but do not eliminate this. Dossiers require expert review; none is marketed as a clinical or investment verdict. |
| **Rubric wrong or gameable** | It counts channels and can be inflated by splitting sources. We publish the breakdown and every source, version the rubric and are building benchmark v2 with adversarial negatives and external adjudication. |
| **Public APIs break or drift** | Caching, per-host rate limits, retries and empty-versus-error handling; a curated offline showcase keeps demos reproducible, and live snapshots are dated and re-checked. |
| **Incumbents move in** | Pipeline owners are partners as much as competitors. Speed must be earned through a neutral falsification-first layer and benchmark leadership. |
| **Slow pharma sales cycles** | Start with paid, fixed-scope diligence pilots for emerging biotech and specialist CROs; use case files to reach larger R&D groups via translational teams. |
| **Regulatory misunderstanding** | Decision support with an audit trail — not a qualified medical device, FDA-cleared tool or regulatory submission replacement. Intended use and evidence limits are stated explicitly. |

## 15. Team

**Chetan Chekuri — founder.** Founder-led at pre-seed across product, engineering and early customer conversations. No credentials, employees, advisors or design partners are claimed beyond what exists. The plan funds two engineers and a computational biologist / scientific lead (planned hires) plus external scientific validation; no advisors have been announced as of 19 Dec 2026.

## 16. Sources and caveats

Links reflect the 19 Dec 2026 snapshot; figures are rounded. Preprints are not peer-reviewed; vendor and model estimates are not independent audits.

- **Cost, attrition, returns (model-based/cohort estimates):** HHS ASPE (2024) https://aspe.hhs.gov/reports/drug-development (2000–2018 model, 2018 $, 11% cost of capital; nonclinical share extrapolated at 44.6% of clinical because data are sparse); JAMA Netw Open https://pmc.ncbi.nlm.nih.gov/articles/PMC11214120/ (same model; 8.5% target-to-market); BIO/Informa/QLS (2021) https://go.bio.org/rs/490-EHZ-999/images/ClinicalDevelopmentSuccessRates2011_2020.pdf (2011–2020 cohort); Deloitte (May 2026) https://www.deloitte.com/uk/en/about/press-room/weight-loss-drugs-boom-drives-pharma-r-and-d-returns.html (cost per late-stage asset, not per approved drug).
- **Market (vendor estimates; methods differ):** Arizton https://www.arizton.com/market-reports/ai-in-drug-discovery-market ($1.71B 2024 → $8.52B 2030, 30.6% CAGR); Grand View https://www.grandviewresearch.com/industry-analysis/artificial-intelligence-drug-discovery-market ($2.35B 2025 → $13.77B 2033, 24.8%); MarketsandMarkets https://www.marketsandmarkets.com/Market-Reports/ai-in-drug-discovery-market-151193446.html ($3.92B 2025 → $17.56B 2031, 28.1%); Precedence https://www.precedenceresearch.com/artificial-intelligence-in-drug-discovery-market ($6.93B 2025 → $17.81B 2035, 9.9%). Base estimates span roughly 3×; none is an independent audit.
- **Why now / technical:** Epoch AI (Sep 2026) https://epoch.ai/publications/the-plunging-price-of-thought (~47% quarterly fall since 2023; multi-call agents can raise total spend); Open Targets 26.06 https://platform-docs.opentargets.org/release-notes; ChEMBL 36 https://www.ebi.ac.uk/about/news/updates-from-data-resources/chembl-36; ClinicalTrials.gov https://clinicaltrials.gov/about-site/trends-charts and https://clinicaltrials.gov/data-api/api (612,549 studies, Nov 2026); DrugHarness preprint https://arxiv.org/abs/2610.23791; DrugDiscoveryBench https://labs.scale.com/papers/drugdiscoverybench and https://phylo.bio/blog/drugdiscoverybench; SMDD-Bench preprint https://arxiv.org/abs/2605.21740; Mozi preprint https://arxiv.org/abs/2603.03655; FDA draft guidance (Jan 2025) https://www.fda.gov/regulatory-information/search-fda-guidance-documents/considerations-use-artificial-intelligence-support-regulatory-decision-making-drug-and-biological (seven-step framework; >500 AI-containing CDER submissions 2016–2023); FDA/EMA principles (Jan 2026) https://www.fda.gov/about-fda/artificial-intelligence-drug-development/guiding-principles-good-ai-practice-drug-development.
- **Competitive/funding (public announcements; not exhaustive):** Isomorphic Labs https://www.isomorphiclabs.com/articles/isomorphic-labs-announces-series-c-investment-round ($600M Mar 2025, $2.1B May 2026, $5B Nov 2026); Chai https://www.chaidiscovery.com/news/series-c ($400M at $3.8B, Jul 2026); Biomni https://www.biorxiv.org/content/10.1101/2025.05.30.656746v1 (bioRxiv May 2025; Science Jul 2026).
- **Mycelia evidence (local repository, verified 19 Dec 2026):** `README.md`, `docs/EVIDENCE_COURT.md`, `web/thesis.html`, `showcase/jak1-crohn/` (audit id `75d19183aee545d3`), `evals/`; `validation/BENCHMARK_HOLDOUT_20.md`; `mycelia --audit showcase/jak1-crohn` verifies; `mycelia --showcase` and `mycelia --demo` run offline. Site: https://mycelia-livid.vercel.app (contact via the website only). The JAK1 showcase is a curated public-record snapshot retrieved 2026-12-19 with deterministic extraction and no model calls — not a live LLM run; `--audit` is a content-hash check, not a signature.
