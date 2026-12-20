# Mycelia — Investor & Scientist Q&A / Objection Handling

**Status: 19 December 2026 · pre-seed diligence document.** Mycelia is pre-revenue private-preview decision-support software for computational biology. This document is written to be useful under hostile questioning: direct answers, explicit limits, no invented team, credentials or customers. Nothing here is an offer to sell securities; any offering would be made only through definitive documents.

**Current facts (verified in the repository on 2026-12-19):** Evidence Court v0.1 works; 38 tools registered, 30 live keyless tools (8 unavailable by default: 7 GPU/licence placeholders plus `python_exec`); 7 roles including a dedicated redteam falsifier; 540 offline tests pass; an offline JAK1–Crohn showcase dossier is corroborated but contested at 75/100 and passes `mycelia --audit` (audit id `75d19183aee545d3`). **Not yet:** paid customers, announced design partners, independent human-expert benchmark score for Mycelia, regulatory qualification, wet-lab validation, or a live LLM run used as the showcase. External preprints are flagged as preprints; market forecasts are flagged as vendor estimates.

**What we will not claim:** paid customers or design partners; a measured accuracy advantage on a large human-expert benchmark; FDA clearance or compliance; wet-lab results; unnamed advisors or un-hired team members; that the showcase is a live agent run; or that a single vendor TAM number is fact.

---

## 1. Product & science

**Q1. Is this just a wrapper around an LLM?**
No. The LLM is a swappable component — Mycelia runs on mock, Codex, DeepSeek, OpenAI-compatible endpoints, Anthropic, Ollama and others — and the value sits in the harness: role-scoped workers, deterministic hard gates before model review, guaranteed redteam scheduling, structured claims and a deterministic ledger, dossier writers and an audit check. A wrapper passes a prompt through to a model; Mycelia enforces provenance, tries to refute its own admitted claims, and writes a machine-readable evidence record (`evidence.json`, `audit_id`). Honest caveat: the reasoning still comes from third-party models and public databases, and we have not yet shown the harness beats a strong baseline on an external benchmark — that is what benchmark v2 is for.

**Q2. How do you know the rubric works?**
Today we know it is deterministic, tested and internally consistent, not that it is scientifically calibrated. The 0–100 rubric in `docs/EVIDENCE_COURT.md` is a transparent heuristic (evidence breadth 30, triangulation 20, translational data 20, falsification 20, auditability 10), covered by offline tests, and on the JAK1–Crohn showcase it produces the intended posture: 10 supporting claims across 7 channels are recognised as strong biology, while the FDA boxed warning and two qualifications hold the programme at "corroborated, contested, 75/100" instead of "ready". We do not claim it is a probability of truth, and it can be gamed by splitting one source into several claims. Calibrating it against blinded expert adjudications and adversarial negatives is a funded milestone (benchmark v2), not a result we have yet.

**Q3. Why redteam? Isn't that just a second opinion?**
A critic asks whether a claim is supported by the source it cites; it does not look for evidence *against* the claim. Mycelia therefore queues a falsification question for every admitted support claim and guarantees a redteam job even if the planner forgets, using 11 targeted tools (trials, labels, FAERS, ClinVar, GWAS, HPA, ChEMBL mechanisms/structural alerts, literature). The redteam worker may submit only grounded `opposes` or `qualifies` counter-evidence; a separate critic reviews it and challenges are shown alongside the original claim, never overwritten. Limits: a passed check means no admitted counter-evidence was found in the scheduled searches, not that contradictory evidence does not exist, and redteam is disabled in the scripted demo/sample.

**Q4. What about BenchSci, Causaly, Biomni, Isomorphic Labs and the rest?**
Those are serious, well-funded companies and we have not independently benchmarked against them. Public positioning (Dec 2026) suggests they mainly sell proprietary pipelines/design models (Isomorphic, Insilico, Recursion, Schrödinger), knowledge search/graphs (BenchSci, Causaly), or broad generalist science agents (Biomni, Kosmos, DrugHarness); Mycelia's bet is to be a vendor-neutral, model-agnostic evidence and falsification layer that sits beside any of them. The claimed difference is the guaranteed redteam pass, explicit conflicts, transparent readiness rubric and audit-grade evidence record — not access to proprietary data or a better base model. Absence of a direct equivalent in public materials is not proof none exists, and a large incumbent could build this.

**Q5. What if the model is wrong?**
It will be wrong sometimes, and the system is designed to contain rather than deny that. Deterministic gates run before any model call and reject findings with no tool call, no provenance, empty results or refusals; a separate critic checks admitted claims against a bounded source excerpt; redteam attacks surviving support claims; and the dossier keeps counter-evidence visible and requires expert review. None of that eliminates misinterpretation of a correctly cited record — the engineering review says so explicitly. That is why we sell an auditable record and falsification protocol, not a truth oracle, and why false-admit rate is a primary metric in `evals/score.py`.

**Q6. Can Mycelia discover drugs?**
No. It produces computational hypotheses, evidence summaries and auditable dossiers that a wet lab and expert team must test. It does not run experiments, model clinical attrition, or establish safety or efficacy; docking scores correlate weakly with measured binding and ADMET predictors have wide error bars. The cheminformatics tools (SMILES validation, Lipinski/Veber filters, reactive-substructure pre-screen, ChEMBL potency/mechanism) are triage aids. We will not pitch it as autonomous drug discovery.

---

## 2. Evidence & validation

**Q7. What benchmark exists today?**
A small smoke check, not a benchmark: `evals/target_id_v1.jsonl` has 40 target–disease items (24 supported, 11 not supported, 5 unclear) built from public knowledge, with 28 source-checked. `python3 evals/run_eval.py --provider <p>` and `evals/score.py` report accuracy, confusion matrix, false-admit rate, coverage and cost per item, and mock-provider scores are explicitly meaningless. It is too small, positives outnumber negatives, and models may answer well-known targets from memory. We have no independent human-expert benchmark score yet for Mycelia. Our own small frozen benchmark v2 (8 items, 5/8 vs memory-only 7/8, high prior leakage) and a 6-item less-leaky v2.1 extension (6/6 vs memory-only 5/6) are documented with failures and limits in `validation/BENCHMARK_V2_FROZEN.md` and `validation/BENCHMARK_V2_1.md`; both use AI-session annotators, not external human experts. A larger human-adjudicated benchmark (100+ pairs, adversarial negatives) is a funded Q1 2027 milestone. For context, published snapshots report the best model at 40.2% on 502 SMDD-Bench tasks (May 2026 preprint) and the top agent at 51.6% on 82 DrugDiscoveryBench tasks (Jun 2026) — both preprints, not peer-reviewed, and neither evaluates Mycelia.

**Q8. What would falsify Mycelia's claim?**
We want to be concrete about what would make us revise the thesis. It would be falsified if benchmark v2 showed redteam plus the Evidence Court does not improve false-admit rate or contested-case detection over a critic-only baseline, if blinded experts judged redteam challenges to be noise rather than real objections, if design partners did not change any decision or renew, or if customers would not pay for an auditable record. Operationally, missed milestones (no paid pilots, no benchmark v2, no enterprise-ready controls) would force a pivot. We commit to publishing those results and revising the roadmap publicly when evidence changes.

**Q9. What about data licensing and terms of use?**
Mycelia reads public, largely keyless sources — PubMed, Europe PMC, bioRxiv/medRxiv, ClinicalTrials.gov, Open Targets, UniProt, Human Protein Atlas, STRING, Reactome, ClinVar, GWAS Catalog v2, RCSB PDB, AlphaFold DB, ChEMBL, PubChem, openFDA/DailyMed/Drugs@FDA — with per-host rate limits, retries, caching and bounded excerpts. We do not claim ownership of that data or relicense it; terms, licences and attribution requirements vary by source and need legal review before commercial hosted or enterprise redistribution. A curated offline snapshot is bundled for reproducible demos (`mycelia --showcase`), and tool outputs carry their own caveats and source links. Private customer data connectors and formal data-processing terms are not built yet; they are roadmap/enterprise items, and `python_exec` is off by default for safety.

**Q10. How dependent are you on a particular model provider?**
Structurally, we are provider-agnostic: the registry supports mock, Codex, DeepSeek, Groq, Together, OpenRouter, OpenAI, Anthropic, Ollama and any OpenAI-compatible endpoint via environment variables, and customers can route the best model to each role. That is deliberate, because harness gains should survive model upgrades and price changes. Commercially, we are still exposed to provider terms, price/availability changes, and the fact that goals and tool excerpts are sent to third-party models unless a customer uses a local/private deployment. Budget accounting is an estimate and concurrent calls can exceed the configured threshold, so paid workloads need provider-side controls. Model quality also matters: a weak model in the loop still produces weak reasoning, and parallelism does not fix that.

**Q11. Can a scientist reproduce a result?**
Two different things are reproducible. The offline showcase is deterministic and auditable: `mycelia --showcase` rebuilds the curated JAK1 snapshot from bundled public records with no model or network calls, and `mycelia --audit showcase/jak1-crohn` replays `events.jsonl`, recomputes the ledger and verifies the `evidence.json` content hash and deliverables (currently audit id `75d19183aee545d3`). Live LLM runs are not bit-for-bit reproducible — wording and verdicts can vary — but every run writes an append-only `events.jsonl`, report, dossier and ledger, supports `--resume`, and passes through the same deterministic rubric. `--audit` is a content-hash integrity check, not a cryptographic signature or scientific validation; live snapshots must be dated and re-queried before decisions. The offline suite has 540 tests passing locally; CI is configured to run on Linux, macOS and Windows with Python 3.10 and 3.13, though external databases and most live providers remain unverified.

---

## 3. Market & business model

**Q12. Who pays?**
The first buyer is a CSO, head of computational biology or translational lead at an emerging biotech who must defend a target choice to a board, partner or investor, plus specialist CROs and consultancy teams; the job is a defensible decision dossier in days, not a platform migration. Proposed entry offer is a fixed-scope paid diligence sprint ($20k / 6 weeks, hypothesis), expanding to a team workspace (~$30k/year) and an enterprise private evidence layer ($150k–$400k/year) for pharma R&D innovation teams, biotech platforms and CROs. All three price points are hypotheses; Mycelia has no paid customers or announced design partners yet. Converting 6+ paid design partners is the use of this raise.

**Q13. Why won't buyers just build this in-house?**
Some will try, and at large pharma with platform teams that is a real competitive threat. The argument for buying is that the value is in the ongoing protocol and plumbing — 30 live keyless adapters, role-scoped gates, guaranteed falsification scheduling, structured claims, rubric/audit outputs, and adjudication data from repeated design-partner use — while a small biotech or translational team typically has no spare platform engineers and needs a defensible answer now. The architecture is replicable in principle; retrofitting falsification and an audit trail credibly onto a product optimised for answer generation is harder, but not impossible. Paid design partners will tell us whether speed, neutrality and auditability beat building a scraper with prompts.

**Q14. Do you have pricing evidence?**
No. The $20k sprint, $30k team workspace and $150k–$400k enterprise tiers in `web/thesis.html` are hypotheses to test with design partners, not observed prices. We have no paid customers and no willingness-to-pay data yet. The raise is explicitly meant to produce that evidence through 6+ paid design partners by Q4 2027, after which we will publish what we learn about pricing and usage rather than hide it. Pricing is per team rather than per token so the customer can route the best model per role; inference costs sit with the provider/configuration and budget estimates can overshoot.

**Q15. What is the sales cycle?**
Pharma sales cycles are slow, with procurement, security and legal review, and we are not pretending otherwise. The strategy is to start with paid, fixed-scope diligence pilots ($20k / 6 weeks) with emerging biotech, translational teams and specialist CROs, then use those case files to enter larger R&D organisations through innovation/translational teams. Roadmap goals are 5 paid design partners in Q1 2027, 10 by Q2–Q3, and 15–20 customers / $300k–$500k ARR run-rate by Q4 2027 — goals, not guarantees. Enterprise readiness items needed for bigger deals (SSO, retention/audit controls, private deployment, security preparation) are funded and scheduled but not yet built.

**Q16. Is the market-size story honest?**
Not if you quote a single top-down number: vendor forecasts for AI in drug discovery disagree roughly 3× on the 2025 base ($2.35B–$6.93B) and project $8.52B (2030), $13.77B (2033), $17.56B (2031) and $17.81B (2035) with CAGRs from 9.9% to 30.6%, using proprietary methods — treat them as vendor estimates, not independent audits. Our bottoms-up illustration (2,000 discovery teams × $60k blended ACV = $120M full-penetration pool; 5% = $6M ARR) is explicitly assumption-driven, not a verified count or forecast. The honest statement is that the beachhead is narrower and reachable, and its size and willingness to pay are what design partners are for; we will report actual conversion rather than defend a TAM number.

---

## 4. Team & execution

**Q17. Isn't a solo founder a major risk?**
Yes, and it should be priced in: today Mycelia is a solo-founder project, so key-person, bus-factor and bandwidth risks exist across engineering, science, sales and fundraising. What exists is a working v0.1 built despite that constraint — 540 offline tests, 30 live keyless tools, the falsification protocol, showcase dossier and audit — and the raise is planned to add a founder plus two engineers and a computational biologist/scientific lead early. We do not claim a team that is not hired yet, and we will not pad the slide with invented credentials. Mitigations include hiring the scientific lead early, documented protocols (`docs/EVIDENCE_COURT.md`, `docs/REVIEW.md`), external advisors and paid expert adjudication.

**Q18. Why you / why this founder?**
Judge the founder on the shipped artifacts rather than narrative: a working Evidence Court v0.1, 38 registered / 30 live tools, guaranteed redteam scheduling, deterministic rubric, dossier/audit pipeline, offline showcase, 540 passing offline tests and detailed engineering/limits documentation (`docs/REVIEW.md`). The founder has demonstrated the ability to build and document a non-trivial research harness solo, and the raise is designed to add the scientific and commercial experience this stage lacks. We are not going to claim a pharma R&D or clinical track record that is not in the materials; the honest gap is domain leadership, which the scientific-lead hire and advisors are meant to close.

**Q19. What advisors do you have?**
None are announced or named in current materials, and we will not invent advisory logos or credentials. This is a genuine gap at pre-seed; 25% of use of funds is allocated to scientific validation and advisors, specifically external expert review/adjudication for benchmark v2 and a methods preprint with external scientific advisors in Q2–Q3 2027. The plan is to recruit independent computational biologists and translational scientists who can challenge the rubric and redteam quality, not decorative names. Until then, the published limits and engineering review are designed to make the gaps scrutable.

---

## 5. Fundraising & use of funds

**Q20. Why $2.5M and 18 months?**
$2.5M is pre-seed runway for 18 months to fund a lean team (founder + two engineers + computational biologist/scientific lead), 6+ paid design partners, falsification benchmark v2 with external expert review and a methods preprint, and enterprise/security readiness. Planned allocation is 45% product & engineering, 25% scientific validation & advisors, 15% go-to-market & design partners, 15% infrastructure, security & legal. The goal is to reach a $300k–$500k ARR run-rate and the evidence needed for a next round or default-alive path by Q4 2027. Budget and milestones are plans, not commitments or guarantees, and any securities offering would be made only through definitive documents.

**Q21. What are the milestones, and what would make you pivot?**
Roadmap milestones are: 5 paid design partners, benchmark v2 (100+ pairs with adversarial negatives and structured scoring) and hosted workspace alpha in Q1 2027; 10 design partners, redteam for candidate molecules/ADMET, portfolio view, methods preprint and security readiness in Q2–Q3 2027; enterprise GA with 15–20 customers and a $300k–$500k ARR run-rate goal in Q4 2027. They are goals and will be revised publicly when evidence changes. Evidence that should force a pivot includes inability to convert paid pilots, benchmark v2 showing falsification adds noise rather than catching real objections, or enterprise requirements (security, data controls, integration) costing more than the beachhead can bear — in which case we would narrow toward the auditable evidence-layer/benchmark wedge or partner distribution rather than keep the original plan. We would rather change the plan on evidence than defend a dead one.

---

## 6. Regulatory & ethical

**Q22. Are you making FDA claims or regulated as a medical device?**
No. Mycelia is research/diligence decision-support software with an audit trail; it is not a qualified medical device, not FDA-cleared or approved, and not a substitute for regulatory submissions. FDA's January 2025 draft guidance on AI for regulatory decision-making and FDA/EMA's January 2026 good-AI-practice principles are context for why regulated buyers want evidence trails, not a compliance credential we hold. We would be explicit about intended use and evidence limits before any regulated or clinical use, and we have no regulatory qualification or wet-lab validation. Any future claim about regulatory use would require separate validation and legal review.

**Q23. Do you give medical advice or handle patient data?**
No medical advice: Mycelia does not diagnose, treat or recommend care, and outputs are for expert research review, not clinical decisions. It uses public aggregate biomedical records rather than patient data; no PHI is ingested by the current product, and there is no hosted account service or private data connector yet (the website console is a fixed in-memory sample). Run logs, reports and caches can contain research topics and external content and must be treated as sensitive; a production shared workspace would require authentication, access control, retention policy and security review, which are funded enterprise-readiness items. If private customer data connectors are added later, they need data-protection terms and a security review before launch.

**Q24. What is the intended use, and who is accountable?**
Intended use is computational-biology target diligence: helping expert teams assemble, challenge and defend evidence around a target–disease (and later molecule) decision, with every claim traceable to tools and sources. The output is a prioritisation aid, not a probability of truth or a clinical/investment verdict; `diligence_ready` means "ready for expert review", never "validated" or "approved". Human experts remain accountable for interpreting primary sources, study quality and safety; the dossier states blockers and next checks rather than deciding. The same standard applies to our own pitch: the JAK1 showcase is a curated public-record snapshot, not a live agent run, and benchmark/preprint/vendor figures must stay labelled as such.

---

## Verify it yourself

From the repository root (`/home/chetan/Downloads/mycelium/mycelia`):

```sh
python3 -m unittest discover -s tests          # 540 offline tests
python3 -m mycelia --showcase --no-color       # rebuild the offline JAK1 dossier
python3 -m mycelia --audit showcase/jak1-crohn --no-color  # recompute ledger + content hash
python3 -m mycelia --list-tools                # 38 registered, 30 available, 8 unavailable
```

Primary references: `README.md` ("Honest limits"), `docs/EVIDENCE_COURT.md` (protocol, rubric, tool caveats, verification), `docs/REVIEW.md` (engineering findings and operational limits), `evals/README.md` (what v1 evaluates and does not), `web/thesis.html` (positioning, hypotheses, risks) and `showcase/jak1-crohn/` (dossier, report, `evidence.json`, `events.jsonl`).
