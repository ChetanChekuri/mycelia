# Mycelia — The Evidence Court for computational biology

*AI research that tries to prove itself wrong.*

**Pre-seed · $2.5M · as of 19 Dec 2026 · Private preview, pre-revenue**

**Thesis.** Drug programmes begin with a target bet defended on fragmented, one-sided evidence. Most AI research tools are optimised to produce an answer, not to find the trial failure or boxed warning that kills the thesis. Mycelia is a self-falsifying research harness: role-scoped agents ground every claim in a tool result, deterministic gates reject ungrounded claims, a critic admits survivors, and every admitted supporting claim faces a guaranteed **redteam** pass that searches for counter-evidence. Outputs are a decision dossier, a machine-readable evidence ledger and a content hash. The scarce asset is not another fluent answer; it is a defensible evidence record showing what survives scrutiny. Mycelia does not discover drugs; it produces computational hypotheses for expert review and wet-lab validation.

**The problem (three stats).**
- **40%** of expected capitalized cost per approved drug is nonclinical — **$353.5M of $879.3M** — on $11.8M cash and 31 months per candidate, with an **8.5%** target-to-market probability in a 2000–2018 model ([ASPE](https://aspe.hhs.gov/reports/drug-development); [JAMA](https://pmc.ncbi.nlm.nih.gov/articles/PMC11214120/)).
- **7.9%** Phase I to approval in 2011–2020; only **28.9%** of Phase II candidates advanced ([BIO / Informa / QLS](https://go.bio.org/rs/490-EHZ-999/images/ClinicalDevelopmentSuccessRates2011_2020.pdf)).
- Best model solved **40.2% of 502** SMDD-Bench tasks (May 2026 preprint) ([arXiv](https://arxiv.org/abs/2605.21740)); top agent solved **51.6% of 82** DrugDiscoveryBench tasks at publication ([Scale / Phylo](https://labs.scale.com/papers/drugdiscoverybench)).

*Caveats: cost and attrition figures are model-based or cohort estimates, not forecasts for any programme; preprints are not peer-reviewed; no reliable public preclinical failure rate exists.*

**What is built (verified 19 Dec 2026).** Working CLI with **38 registered / 30 live keyless tools**, **7 agent roles** including a dedicated redteam falsifier, deterministic hard gates plus critic, a transparent 0–100 readiness rubric, conflict linking, `dossier.md`/`dossier.html`, `evidence.json`, `--audit`, `--resume`, steering, offline demo, **evidence watchlist** (versioned project refresh with decision/safety/counter-evidence change alerts) and **546 offline tests passing**. Model-agnostic across nine providers.

**Proof point — JAK1 / Crohn disease.** `mycelia --showcase` is a **curated public-record snapshot retrieved 2026-12-19, deterministically extracted with no model calls — not a live LLM run**. **13 admitted claims, 12 sources: 10 support across 7 channels, 1 contradicts, 2 qualify; 1 deferred; 10/10 falsification checks closed; audit id `75d19183aee545d3`.** Verdict: **Corroborated · Contested · 75/100** — strong biology and the FDA boxed warning shown side by side. Decision: *"Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed."*

**Market (vendor estimates; methods differ).** AI in drug discovery: 2025/base estimates **$2.35B–$6.93B** (roughly 3× spread); forecasts **$8.52B (2030, Arizton)** to **$17.81B (2035, Precedence)**; CAGRs **9.9%–30.6%** ([Arizton](https://www.arizton.com/market-reports/ai-in-drug-discovery-market), [Grand View](https://www.grandviewresearch.com/industry-analysis/artificial-intelligence-drug-discovery-market), [MarketsandMarkets](https://www.marketsandmarkets.com/Market-Reports/ai-in-drug-discovery-market-151193446.html), [Precedence](https://www.precedenceresearch.com/artificial-intelligence-in-drug-discovery-market)). Illustrative bottom-up assumption, not a forecast: 2,000 discovery teams × $60k ACV = $120M pool; 5% penetration = $6M ARR.

**Business model (all prices are hypotheses; no paid customers yet).** $20k / 6-week target-diligence pilot → $30k/year team workspace (3 seats) → $150k–$400k/year enterprise private evidence layer. Land with a dossier, expand into the evidence record.

**Traction, honestly.** Working product and verified showcase; **no paid customers, no announced design partners, no independent human-expert benchmark score, no regulatory clearance, no wet-lab validation.** Founder-led; the only named person is founder Chetan Chekuri.

**The ask.** **$2.5M pre-seed, 18-month runway.** Use of funds: **45%** product and engineering, **25%** scientific validation and advisors, **15%** go-to-market and design partners, **15%** infrastructure, security and legal. Milestones (goals): 5 paid design partners and benchmark v2 (100+ pairs) in Q1 2027; 10 design partners by Q2–Q3; 15–20 customers with a $300k–$500k ARR run-rate goal by Q4 2027.

**Contact:** https://mycelia-livid.vercel.app (request private access via the site; no other contact address is published).
