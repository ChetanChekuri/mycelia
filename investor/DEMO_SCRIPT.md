# Mycelia — Live Demo Script

**As of 19 Dec 2026.** Five-minute live demo for investors, with a 60-second cut and anticipated questions. Every command below is real and was verified against the repository on 19 Dec 2026 (if `mycelia` is not on your PATH, use `python3 -m mycelia`).

## Before the call (2 minutes)

```sh
# From the repository checkout (or use the installed `mycelia` command)
cd /path/to/mycelia
python3 -m unittest discover -s tests     # expect: Ran 538 tests ... OK
mycelia --audit showcase/jak1-crohn       # expect: ✓ verified
```

- Have the repo open in a terminal at a readable font size.
- Optionally pre-open https://mycelia-livid.vercel.app in a browser tab as the contact/waitlist link.
- Note on honesty: say up front that `--showcase` is a **curated public-record snapshot retrieved 2026-12-19, parsed deterministically with no model calls — not a live LLM run**, and that `--demo` is an **offline synthetic walkthrough with simulated reasoning**. The live run mode exists, but this demo does not depend on network or an API key, so it will not break on stage.

---

## Five-minute script

### 0:00–0:30 — Frame the question

**Say:** "Drug programmes start with a target bet defended on fragmented, one-sided evidence. Mycelia is the Evidence Court for computational biology: a self-falsifying research harness that tries to prove its own conclusions wrong. I'll show you a real public-record case file, verify it, then run the offline loop."

**Show:** the question on screen from the upcoming output: *"Should a new small-molecule programme target JAK1 for Crohn disease? Assess clinical validation, tractability and the safety/differentiation bar."*

### 0:30–1:15 — Build the JAK1 dossier

```sh
mycelia --showcase --run-dir /tmp/mycelia-demo
```

**Point at the terminal output:**
- `curated public-record snapshot` banner.
- `JAK1 — Crohn disease` → `corroborated · contested · 75/100`.
- Decision: *"Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed."*
- Three next checks printed.
- Paths printed: `dossier.html`, `dossier.md`, `evidence.json`, `report.html`, `report.md`; snapshot date `2026-12-19 · no model calls · re-query live sources before acting`.

**Say:** "This is deterministic extraction from public records retrieved on 19 December 2026. No model was called. It uses the real ledger and report writers, so what you see is the product's output format."

**Open the printed `dossier.html`** in a browser (for example `xdg-open <printed-path>/dossier.html` on Linux or `open <printed-path>/dossier.html` on macOS).

### 1:15–1:50 — Verify the evidence ledger

```sh
mycelia --audit showcase/jak1-crohn
```

**Read the output:**
- `✓ verified showcase/jak1-crohn`
- `audit id 75d19183aee545d3`
- `provider public-snapshot · cycle 2`
- `ledger 13 admitted · 1 groups · 1 conflicts · 10/10 falsification checks closed`
- `files events.jsonl ok · report.md ok · report.html ok · dossier.md ok · dossier.html ok · evidence.json ok`
- `note content-hash integrity check only; not a signature or scientific validation`

**Say:** "The audit re-reads the event log, rebuilds the ledger offline and compares the content hash and summary counts against `evidence.json`. It catches an edited log, a stale dossier or a missing file. It is a content hash, not a cryptographic signature and not scientific validation — those are different things."

### 1:50–3:50 — Read `dossier.html` together

Scroll in this order; click one or two source links, not all of them.

1. **Top banner and tiles.** Read the banner aloud: *"Curated public-record snapshot · Deterministic extraction from bundled records; no model reasoning. Re-query live sources before acting."* Tiles: **1** group, **13** admitted claims, **1** contested group, **0** diligence-ready, **10/10** falsification checks closed, **12** distinct sources, **0** expert rulings.
2. **Decision posture table.** JAK1 — Crohn disease: **Corroborated** · **Contested** · **75/100** · support/oppose/qualify **10 / 1 / 2**. Read the decision sentence.
3. **JAK1 card — rubric and blockers.** Point at the five-part breakdown: **30** evidence breadth, **20** triangulation, **15** translational, **0** falsification, **10** auditability = **75**. Read the blockers: *"contradicted by admitted counter-evidence; materially qualified by admitted counter-evidence."* **Say:** "The falsification component is zero because the programme is contested. It cannot be diligence-ready while blockers stand."
4. **Supporting case (10 claims, 7 channels).** Do not read all ten. Pick three:
   - Open Targets: JAK1 ranks **#14 of 6,355** Crohn disease targets (score 0.564).
   - ClinicalTrials.gov: Phase 3 **NCT03345836** and Phase 2 **NCT02782663** upadacitinib trials completed with posted results.
   - DailyMed RINVOQ label (effective 2026-11-19): indicated for Crohn disease after TNF-blocker failure.
   - Mention the rest in one breath: ChEMBL (17 mechanism records, 9 at phase 4; 14,914 IC50 records in nM), PDB **6DBN** at 2.48 Å, AlphaFold v6, Reactome (31 pathways), STRING, UniProt P23458.
5. **Counter-evidence & qualifications.** This is the heart of the demo.
   - **CONTRADICTS — `find-0024`:** FDA boxed warning on RINVOQ (serious infections, mortality, malignancies, MACE, thrombosis); it challenges `find-0006`, the label indication.
   - **QUALIFIES — `find-0025`:** Human Protein Atlas low tissue specificity; a safety-by-expression flag, not a toxicity verdict.
   - **QUALIFIES — `find-0026`:** FAERS **85,284** spontaneous reports mentioning upadacitinib; counts are not incidence and do not establish causation.
   - **Deferred:** GWAS Catalog v2 returned **0** curated JAK1 + Crohn associations (of 144 general JAK1 associations); ClinVar's 27 matching pathogenic/likely-pathogenic records include multi-gene copy-number variants. Excluded from the score.
   - Click **one** source link (for example the DailyMed label) to show that every claim links to its public record.
6. **What would change our mind / Unresolved conflicts / Open questions.** Show the explicit conflict pair `find-0006` vs `find-0024`, the four open questions (e.g. whether a gut-restricted or JAK1-selective modality can improve the safety margin), and the next checks: expert adjudication, a named mitigation with measurable assay, resolving the deferred genetics gap.
7. **Method, rubric and limits (bottom).** Read the caveat that counts can be gamed by splitting sources and that a passed falsification only means scheduled searches closed without an admitted challenge. Footer links: **Full run report · evidence.json · report.md**.

**Say:** "This is the behaviour we sell: strong biology is recognised, the safety objection is not hidden, and the dossier refuses to call a contested programme ready."

### 3:50–4:30 — Run the offline loop

```sh
mycelia --demo
```

**Narrate what happens (you can also run `mycelia --demo --cycles 1` for a single pass, or add `--step` to pause between passes):**
- Offline, no API key, no network; three synthetic sample records are checked by three workers.
- Cycle 1: **one reject** (`find-0004`, Protein link: record identifiers differ), **one defer** (`find-0005`, Trial outcomes: planned outcomes only), **one admit** (`find-0006`, Citations: citations match the sample index).
- Cycle 2: the loop revisits an unresolved question; the sample is unchanged, so the recheck adds no duplicate finding and it stops at the cycle limit. It saves `report.md` and prints the path.

**Say:** "This is a simulation of the loop mechanics — mock findings and verdicts, offline and reproducible. Falsification is disabled automatically in demo mode so the scripted counts stay stable; the real Evidence Court behaviour is what you saw in the JAK1 dossier."

### 4:30–5:00 — Optional registry view and close

```sh
mycelia --list-tools
```

**Point at:** **33 tools registered, 25 available** (keyless). Roles see only their own tools: `literature 8`, `target 14`, `structure 5`, `chem 11`, `clinical 8`, `compute 0`, `redteam 12`. Eight entries are unavailable by default: seven placeholders needing a GPU, licence or heavy install, plus `python_exec` (off by default; not a security sandbox).

**Close (30 seconds):** "Working software: 38 registered / 30 live keyless tools, 7 roles including redteam, 538 passing offline tests, and this verified JAK1 dossier. No paid customers yet. We're raising $2.5M pre-seed for 18 months — 45% product and engineering, 25% scientific validation and advisors, 15% go-to-market and design partners, 15% infrastructure, security and legal — to convert paid design partners and build benchmark v2. More at https://mycelia-livid.vercel.app."

---

## 60-second version

**0:00–0:10 — Say:** "Mycelia is the Evidence Court for computational biology. Most AI research tools try to produce an answer; we try to prove our own conclusions wrong."

**0:10–0:25 — Run:**
```sh
mycelia --showcase --run-dir /tmp/mycelia-demo
```
**Say:** "This is a curated public-record snapshot retrieved 19 December 2026, deterministic extraction, no model calls. It scores JAK1 in Crohn disease **75 out of 100: corroborated, but contested** — ten supporting claims across seven channels, against an FDA boxed warning, broad expression and 85,000-plus FAERS reports. The decision says: do not advance until the counter-evidence is resolved or the claim is narrowed."

**0:25–0:35 — Run:**
```sh
mycelia --audit showcase/jak1-crohn
```
**Say:** "Verified: audit id `75d19183aee545d3`, 13 admitted claims, one conflict, 10 of 10 falsification checks closed, all deliverables present. Content-hash integrity, not scientific validation."

**0:35–0:50 — Run:**
```sh
mycelia --demo
```
**Say:** "Offline synthetic walkthrough, no API key: three sample records, one reject, one defer, one admit, then an automatic recheck and a saved report. Simulated reasoning, real loop mechanics."

**0:50–1:00 — Close:** "38 registered tools, 30 live keyless, 7 roles including a redteam falsifier, 538 passing offline tests. Pre-revenue, raising $2.5M pre-seed for 18 months to win paid design partners. Contact via https://mycelia-livid.vercel.app."

---

## Anticipated questions and answers

**Q: Is the JAK1 showcase a live LLM run?**
A: No. `mycelia --showcase` is a curated public-record snapshot retrieved 2026-12-19, parsed deterministically with no model calls and no network access at build time. It uses the real ledger and report writers and is labelled `provider=public-snapshot` with a banner. It proves the protocol, scoring and dossier format, not that a live model can run the loop. Live runs use a configured provider and the keyless tool registry.

**Q: Does 75/100 mean JAK1 has a 75% chance of success?**
A: No. It is a transparent heuristic over critic-admitted claims: breadth 30 + triangulation 20 + translational 15 + falsification 0 + auditability 10. It does not weigh study quality statistically and is not a probability of truth or a clinical/investment verdict. Because the programme is contested, falsification scores 0 and blockers prevent a "diligence-ready" status.

**Q: How is this different from ChatGPT/Claude with web search, or from Biomni, Mozi or DrugHarness?**
A: The difference is the protocol: role-scoped tools, deterministic provenance gates before model calls, a stance-aware critic, a guaranteed redteam pass on every admitted support claim, conflict linking (counter-evidence is admitted alongside the original claim, never overwritten), a deterministic ledger/rubric and an audit command. It is model-agnostic and tool-agnostic. We have not independently benchmarked these systems, and we do not claim they cannot add similar features.

**Q: What stops the rubric from being gamed?**
A: It can be gamed by splitting one source into several claims — we say so in the dossier. Every claim and source is listed so a reviewer can inspect duplication, the rubric is versioned, and the planned benchmark v2 adds adversarial negatives and blinded expert adjudication. There is no independent human-expert benchmark score for Mycelia today.

**Q: What happens if the redteam search finds nothing?**
A: The falsification question closes as "no admitted counter-evidence" and the worker records the sources checked. That is not proof that no contrary evidence exists — only that the scheduled adversarial searches closed without an admitted challenge. Raw search results are never auto-harvested as refutations, and a failed redteam job is retried and cannot produce a pass.

**Q: Is `--audit` a cryptographic signature or regulatory-grade validation?**
A: No. It recomputes the ledger from `events.jsonl` and verifies the content hash and deliverables, catching edited logs, stale dossiers and missing files. It does not prove who wrote a file or that the science is correct. Enterprise hardening — SSO, retention controls, private deployment — is planned with the raise.

**Q: Do you have customers, revenue, partners or a benchmark score?**
A: No paid customers, no announced design partners, no independent human-expert benchmark score, no regulatory clearance and no wet-lab validation. Pricing ($20k / 6-week pilot, $30k/year team, $150k–$400k/year enterprise) is a hypothesis. Converting paid design partners is what the raise funds. The v1 eval set of 40 target–disease questions is a small internal check, not a benchmark; we claim no accuracy number from it.

**Q: Where does the data come from, and how fresh is it?**
A: `--showcase` uses a bundled snapshot retrieved 2026-12-19 from Open Targets, ClinicalTrials.gov, DailyMed/openFDA, ChEMBL, PDB, AlphaFold DB, Reactome, STRING, UniProt, Human Protein Atlas, GWAS Catalog v2 and ClinVar. Live runs call keyless public APIs and depend on upstream availability; the dossier tells you to re-query live sources before acting. Tool limitations (FAERS not incidence, HPA not a toxicity verdict, ClinVar records not patients, ChEMBL phase not indication approval) are printed in outputs.

**Q: What about model costs and accuracy?**
A: Deterministic hard gates run before model calls, so ungrounded or empty claims do not spend critic calls. `--budget` is an estimated stopping guard, not exact provider billing, and concurrent calls can exceed it. Mock and demo verdicts are simulated; we do not quote accuracy numbers for Mycelia because we have no external benchmark yet.

**Q: What is the moat, and why won't incumbents copy this?**
A: Honest answer: there is no proven moat today. The intended advantages are the protocol, adjudication data from design partners, the accumulating evidence record and model/tool agnosticism. They have to be earned through paid design partners and benchmark results.

**Q: What does the $2.5M buy?**
A: 18 months of runway: 45% product and engineering, 25% scientific validation and advisors, 15% go-to-market and design partners, 15% infrastructure, security and legal. Planned hires are two engineers and a computational biologist / scientific lead alongside founder Chetan Chekuri. Goals: 5 paid design partners and benchmark v2 (100+ pairs) in Q1 2027; 10 design partners by Q2–Q3; 15–20 customers and a $300k–$500k ARR run-rate goal by Q4 2027. These are goals, not guarantees.

**Q: Is this a regulated medical device or a substitute for expert review?**
A: No. Mycelia is decision-support software that produces computational hypotheses and evidence summaries for expert review and wet-lab validation. It does not discover drugs, provide medical advice, or replace regulatory processes.
