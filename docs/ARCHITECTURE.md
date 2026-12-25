# Mycelia — what a drug-discovery agent harness actually needs

> Working name. **Check trademark availability before you use it on anything public.**

This document is the research step: what a harness has to contain before it can do
useful work in drug discovery, what the published prior art already achieves, and the
architecture that follows from both. **Sections 1–4 describe the design thesis and
prior art; sections 5–8 separate what is implemented in this repository today from
what is only planned/aspirational.**

---

## 1. The honest version of the thesis

The pitch "cheap models + massive parallelism = faster drug discovery" is half right. The
half that is right is the valuable half, and it is now backed by published evidence rather
than vibes.

**The finding to build the company on:** in the DrugHarness paper (arXiv 2610.23791,
Oct 2026), the same benchmark was run with an expensive frontier model and a cheap one:

| Configuration | Affinity accuracy | Screening | Optimization success | Valid JSON output |
|---|---|---|---|---|
| Expensive model (GPT-5.6 "Terra", xhigh reasoning) | **91.9%** | 98.0% | 94.9% | — |
| Cheap model (Qwen3.7-Max), bare harness | **62.2%** | 96.0% | 79.5% | 87.2% |
| Cheap model, **after harness self-evolution** | **81.1%** | 100.0% | 87.2% | 100.0% |

The cheap model closed roughly **two-thirds of the gap to the frontier model without
anyone touching the model**. All of that lift came from the scaffolding around it: induced
skills, applicability conditions, format validation, and a review agent.

That is the real product thesis, and it is defensible in a room full of people who know
biotech:

> **Harness quality substitutes for model quality in scientific agents. We industrialise
> that substitution.**

Note what the same table shows, because a good investor will find it: evolution *hurt* one
metric (virtual-screening Hit@3 fell 60.0 → 48.0). Scaffolding is not a free lunch, it
trades breadth for reliability. Say that out loud before someone says it to you.

### What parallelism actually buys

Parallelism does **not** buy you better reasoning. It buys three specific things, and you
should only ever claim these three:

1. **Throughput over a frontier.** Drug discovery is a search problem with a wide, cheap
   frontier (hundreds of targets, thousands of analogues, tens of thousands of papers).
   Fan-out converts wall-clock time into coverage.
2. **Variance reduction by consensus.** N cheap samples with a filter beats 1 expensive
   sample when the filter is cheap and sound — which it is here, because docking scores,
   structural alerts, and ADMET predictors are deterministic programs, not model opinions.
3. **Failure isolation.** Independent workers (up to six for API providers, two for ChatGPT and Claude plans, one for Ollama) mean one hallucinated tool call kills one job, not the run. Prior art lists exactly this as a top failure mode.

### What this cannot do (write this on the wall)

- It cannot discover a drug. It produces **computational hypotheses** that a wet lab must
  test. DrugHarness's own headline result — a real synthesized compound at 14.19 nM
  IC50 — required human medicinal chemists and a synthesis lab.
- Every in-silico number is a proxy. Docking scores correlate weakly with real binding.
  ADMET predictors are trained on small, biased datasets.
- The bottleneck in pharma is not idea generation. It is clinical attrition. Nothing in
  this architecture touches Phase II failure, which is where the money actually dies.

**So the product is not "AI discovers medicine". The product is: the preclinical
computational work that currently takes a comp-chem team three weeks takes an afternoon,
with a full audit trail.** That is a real, sellable, non-fraudulent claim.

---

## 2. The pipeline, stage by stage, and what each stage needs

Prior art converges on five stages. For each: what the agent must be able to *do*, and the
concrete tool that does it. Status column: `free` = keyless public API, verified reachable
on 2026-12-10; `oss` = open-source, installable; `gpu` = needs a GPU; `$` = commercial.

### Stage 1 — Target identification & validation

*"Given a disease, which protein should we drug, and is that a good idea?"*

| Capability | Tool | Status |
|---|---|---|
| Disease → gene association scores | Open Targets Platform GraphQL | free |
| Literature evidence | Europe PMC, PubMed E-utilities, bioRxiv/medRxiv | free |
| Human genetic validation | ClinVar, GWAS Catalog | free |
| Tissue expression / safety-by-expression | GTEx, Human Protein Atlas | free |
| Cancer dependency | cBioPortal, DepMap | free |
| Protein–protein context | STRING, Reactome | free |
| Known-druggability prior | Therapeutic Target Database, ChEMBL target classes | free |
| Competitive landscape | ClinicalTrials.gov v2, FDA openFDA, Google Patents | free |

**Why this stage matters most for a startup:** it is entirely API-and-reasoning work. No
GPU, no license, no lab. A harness can do a genuinely complete job here *today*. This is
where your demo should live.

### Stage 2 — Structure & binding-site preparation

*"Get a usable 3D structure and find the pocket."*

| Capability | Tool | Status |
|---|---|---|
| Sequence, domains, mutations | UniProt REST | free |
| Experimental structures | RCSB PDB data + search API | free |
| Predicted structures | AlphaFold DB API | free |
| Structure ↔ sequence mapping | SIFTS | free |
| Fix missing atoms/loops, protonate | PDBFixer (OpenMM) | oss |
| Pocket detection | fpocket, P2Rank | oss |
| Ligand prep for docking | Meeko, Open Babel | oss |
| Co-folding / structure prediction | Boltz-2, Chai-1, OpenFold | oss + gpu |

### Stage 3 — Hit identification

*"Find or generate molecules that might bind."*

| Capability | Tool | Status |
|---|---|---|
| Bioactivity lookup (IC50/Ki/EC50) | ChEMBL, BindingDB, PubChem BioAssay | free |
| Chemical structure / similarity search | PubChem PUG-REST, ChEMBL substructure | free |
| Purchasable library screening | ZINC22, Enamine REAL | free / $ |
| Cheminformatics primitives | **RDKit** | oss |
| Fast docking | AutoDock Vina, smina | oss |
| GPU docking at scale | QuickVina2-GPU, Uni-Dock | oss + gpu |
| ML rescoring | Gnina, EquiScore, Boltz-2 affinity | oss + gpu |
| Structure-based generation | DiffSBDD, Pocket2Mol, FlowMol | oss + gpu |

### Stage 4 — Hit to lead / lead optimization

*"Make the molecule better without making it worse."*

| Capability | Tool | Status |
|---|---|---|
| Property calculation (MW, cLogP, TPSA, QED, SAS) | RDKit | oss |
| Nuisance-compound filters | PAINS, Brenk, NIH alerts (RDKit FilterCatalog) | oss |
| ADMET prediction | **ADMET-AI** (Chemprop-RDKit GNN), DeepPurpose | oss |
| Multi-parameter optimization | REINVENT4, Mol2Mol, LibINVENT | oss |
| Matched molecular pairs | mmpdb | oss |
| Binding free energy | MM-GBSA (AmberTools), OpenFE | oss + gpu |
| Interaction fingerprints | PLIP, ProLIF | oss |
| Retrosynthesis feasibility | AiZynthFinder, ASKCOS | oss |

### Stage 5 — Preclinical & translational

| Capability | Tool | Status |
|---|---|---|
| Trial precedent, endpoints, enrollment | ClinicalTrials.gov v2 | free |
| Adverse events, labels, approvals | openFDA | free |
| PK/PD modelling | PK-Sim / OSP, scipy | oss |
| Drug–drug interaction, repurposing | DrugBank (academic), RepoDB | $ / free |

---

## 3. The ten tool categories (the registry's shape)

Collapsing the above, a harness needs these and only these. This is the registry
contract — every tool is one of:

1. **Evidence retrieval** — literature, trials, regulatory, patents
2. **Target intelligence** — associations, expression, genetics, pathways
3. **Structure acquisition** — experimental + predicted 3D
4. **Structure preparation** — fix, protonate, pocket-find, parameterise
5. **Compound & activity lookup** — databases of what is known to bind what
6. **Cheminformatics** — deterministic molecular computation
7. **Generation & editing** — propose new or modified molecules
8. **Physical scoring** — docking, rescoring, free energy
9. **Property & liability prediction** — ADMET, alerts, synthesizability
10. **Code execution** — a sandboxed Python/RDKit scratchpad

Plus two non-scientific categories that prior art treats as first class and that most
hobby projects omit:

11. **Provenance** — every artifact records which agent, which tool, which parameters
12. **Deliverable I/O** — write `candidates.smi`, read it back, validate the schema

---

## 4. Failure modes, taken from published post-mortems

These are the documented reasons scientific agent systems fail. The architecture below
exists to address each one. Do not design around imagined problems when the real ones are
catalogued.

| Failure mode | Source | Mitigation in this design (implemented unless marked planned) |
|---|---|---|
| Tool selection degrades as the registry grows | Mozi §5.3 | Role-scoped registries; a worker never sees all tools (implemented) |
| Repeated failed tool calls → infinite loop | Mozi, STELLA | Per-job strike limit; a job is killed after repeated failed calls, not the run (implemented) |
| Parameter hallucination (invented args, type errors) | Mozi §5.3 | JSON-schema validation before dispatch; coercion and clamping are lenient where safe, hard problems reject the call, unknown keys are dropped with a warning; errors return as data (implemented) |
| Search without execution ("researching forever") | Mozi | Soft alternation nudge after two consecutive literature searches; not a hard rule (implemented). A hard alternation rule is planned. |
| Retrieval blows the token budget | MiroThinker | Retrieval passes bounded result summaries and excerpts (`RESULT_CHARS` / `EVIDENCE_CHARS`), not full text or artifact handles (implemented). Handles are planned. |
| Over-reliance on model priors instead of tools | Biomni critique | Findings without grounded provenance are rejected by hard gates before the critic (implemented) |
| Brittle custom code | Biomni critique | Tools are pinned HTTP/library calls, not agent-authored scripts; optional `python_exec` is off by default and is not a security sandbox (implemented) |
| Error accumulation across long runs | all | Critic admit/reject/defer after each worker batch and a checked conclusion at the end; not a gate between every stage (implemented) |
| Context rot on perpetual runs | — | Each call gets a bounded blackboard context block (recent admitted findings, open questions, state) instead of one growing transcript (implemented). A rolling model-written summary field exists but has no callers; cross-run memory is planned, not implemented. |
| No uncertainty quantification on surrogate models | Mozi §6 | Consensus scoring across ≥2 independent methods is **planned, not implemented** |

---

## 5. Architecture

```
                     ┌──────────────────────────────┐
   you ──goal──────▶ │        STEERING QUEUE        │ ◀── you, any time, mid-run
                     └──────────────┬───────────────┘
                                    │ drained at every turn boundary
                     ┌──────────────▼───────────────┐
                     │        ORCHESTRATOR          │  cheap model, plans only
                     │  reads blackboard, emits     │  never calls science tools
                     │  N independent jobs          │
                     └──────────────┬───────────────┘
                        ┌───────────┼───────────┬───────────┐
                        ▼           ▼           ▼           ▼
                    ┌───────┐   ┌───────┐   ┌───────┐   ┌───────┐
                    │WORKER │   │WORKER │   │WORKER │   │WORKER │   ×N parallel
                    │ role- │   │ role- │   │ role- │   │ role- │   cheap model
                    │scoped │   │scoped │   │scoped │   │scoped │
                    └───┬───┘   └───┬───┘   └───┬───┘   └───┬───┘
                        └───────────┴─────┬─────┴───────────┘
                                          ▼
                     ┌────────────────────────────────────┐
                     │         CRITIC (verifier)          │  cheap model + hard rules
                     │   admit / reject / defer           │
                     └────────────────┬───────────────────┘
                                      ▼
                     ┌────────────────────────────────────┐
                     │   BLACKBOARD  (scientific objects, │
                     │   provenance, frontier, artifacts) │
                     └────────────────┬───────────────────┘
                                      │
                     ┌────────────────▼───────────────────┐
                     │  SKILL INDUCTION (periodic, async) │  the cheap-model multiplier
                     │  experience → reusable skill       │
                     └────────────────────────────────────┘
                                      │
                                      └──▶ back to ORCHESTRATOR until a stop condition
```

### Design decisions: implemented vs planned

**Terminating loop (implemented; "perpetual" by default, not immortal).** The loop
maintains a frontier of open questions, and a completed job mutates the frontier
rather than ending the run. With `--cycles` unset, ordinary runs have no fixed
cycle count and continue until stopped by the operator, an access failure, the
budget/call/job cap, or the stall limit (default five consecutive cycles without new
source data). Subscription-plan providers (`codex` and `claude`) default to **one
cycle** unless `--cycles N` is passed. An explicit cycle limit can trigger one grace
falsification cycle when support was admitted in the last allowed cycle.

**Steering is a queue, not an interrupt (implemented, four kinds).** User input is
drained at cycle/planning boundaries and applied to the next planning turn; it never
interrupts an in-flight tool call. `steer` changes priorities for one planning turn,
`constrain` adds a standing rule to future planner prompts until removed, `focus`
pins the frontier to a subject, and `ask` is answered from the blackboard out of
band without disturbing the loop. Directions still queued at shutdown remain unapplied;
a resumed run restores constraints, focus and unapplied one-shot directives.

**The orchestrator cannot touch science tools (implemented).** It plans and nothing
else. This is Mozi's "Strict Mode" and keeps the planner's context bounded, which is
what cheap models need. Orchestrator prompts are not given tool definitions.

**Workers are role-scoped and ephemeral (implemented).** Seven roles: literature
(13 tools), target (19), structure (5), chem (12), clinical (13), compute (0, no
available code-exec tool by default) and the redteam falsifier (12). The registry
has 38 registered tools, 30 available keyless; eight are unavailable by default
(seven GPU/licence placeholders plus `python_exec`). No worker sees the whole
registry. Parameter validation coerces safe types, clamps out-of-range numbers in
the clean result while still reporting them as problems (the call is rejected), and
drops unknown keys with a warning.

**The critic is hard rules first, then a cheap model call (as implemented — not the
stricter design listed elsewhere).** Deterministic gates run before the critic call:
grounded provenance is required; summaries under 25 characters, refusals, and
supplied quotes that do not appear in the cited result are rejected; empty results
and auto-harvested raw tool output are deferred; candidate molecular claims with
invalid SMILES or no tool behind them are rejected/deferred. Gates such as SMILES
parsing, Tanimoto range, PAINS firing and consensus scoring are **not** wired into
the claim critic; cheminformatics tools run checks when a worker calls them, and the
rest is planned.

**Everything is an artifact with provenance (implemented).** A claim with no
`(agent, tool, params, timestamp)` record is rejected automatically. Provenance
records origin; it does not establish scientific truth.

**Skill induction exists, but is not yet a compounding moat (implemented per run;
cross-run persistence is planned).** Periodically an inducer reads recent job
records, proposes up to two skills (goal, observable condition, action, evidence),
and a review model admits or rejects each skill (a deferred skill is not admitted).
Skills are offered to the planner
and workers in the *same run*, and a resumed run restores that run's skills from its
log. There is no cross-run skill store, so "every run makes the next run better" is a
goal rather than a current property. The 62.2% → 81.1% figure is DrugHarness prior
art, not a Mycelia result.

---

## 6. What is built here vs. what is stubbed or planned

Implemented and runnable, zero required dependencies, stdlib only:

- The autonomous loop with steering queue, blackboard, provenance, budget accounting
  and automatic stop conditions (cycle/stall/call/job/budget limits)
- Role-scoped tool registry with JSON-schema parameter validation (lenient
  coercion/clamping where safe; problems reject the call)
- 38 registered tools, 30 available keyless: PubMed, Europe PMC (`europepmc_abstracts`),
  bioRxiv, ClinicalTrials.gov v2 (`clinicaltrials_search`, `clinicaltrials_results`),
  Open Targets, UniProt, Human Protein Atlas, STRING, Reactome, ClinVar, GWAS Catalog
  v2, RCSB PDB, AlphaFold DB, ChEMBL (targets, activities, mechanisms), PubChem,
  openFDA (labels, FAERS, Drugs@FDA), plus local cheminformatics
- Critic with hard gates + model gate, per-run skill induction and skill review
- Adversarial `redteam` falsification scheduling (one grace cycle at a cycle limit;
  not a guarantee every support claim is checked before the run ends), structured
  claim stances, a deterministic Evidence Court ledger, decision dossier (Markdown +
  HTML), readiness rubric and an offline `--audit` integrity check
- Claude-Code-style TUI with live event streaming (not token streaming), spinner,
  mid-run input, `/` commands and `/dossier`
- A curated, offline public-record showcase (`mycelia --showcase`) and a mock model
  provider so the whole thing runs with no API key

Implemented but limited:

- `python_exec` is an optional, off-by-default code-execution tool. Enabled child
  interpreters use separate working directories and a minimal environment, but this
  is **not a security sandbox**: subprocesses can still read local files, make network
  requests and consume resources. It is disabled through MCP and not exposed by
  default.
- Context management is a bounded blackboard view rebuilt per call. The
  `set_summary` rolling-summary field exists but has no callers. Skills persist only
  in the run log for same-run resume, not across runs.
- There is no `candidates.smi` deliverable writer/reader or other candidate file I/O;
  candidate molecules are stored as artifacts and shown in reports/dossiers only.
- Default parallelism is six workers / six jobs per cycle for API providers; `codex`
  and `claude` are held to two workers and `ollama` to one. These are also the
  maximums, whatever `--workers` asks for.
  It is not 40-worker parallelism.

Stubbed behind a clear interface, because they need a GPU or a license:

- `dock_vina`, `cofold_boltz2`, `generate_diffsbdd`, `admet_ai`, `retrosynth_aizynth`,
  `pocket_detect`, `prepare_receptor` — each raises `ToolUnavailable` with the exact
  install command. Swap in real ones without touching the loop.

**Planned / not implemented (roadmap):** cross-run skill persistence, hard
search/execute alternation, artifact-handle retrieval, consensus scoring across
methods, Tanimoto/PAINS gates in the claim critic, a durable `candidates.smi`
deliverable contract, hosted workspace/team features, patent/full-text literature
sources, and a production security sandbox for code execution.

RDKit is detected at import and used if present; the fallbacks are honest approximations
and label themselves as such in provenance.

---

## 7. The Evidence Court and adversarial falsification

A one-sided research agent is dangerous precisely because it looks productive. The
critic answers "is this claim grounded in the source it cites?"; it does not answer
"what evidence would change our mind?". Mycelia adds a second, adversarial layer:

- Every admitted support claim queues a falsification question (at most two per cycle,
  backlog drained over later cycles). At the start of each cycle the loop forces or
  appends a `redteam` job for open checks even if the planner omits them, and one grace
  falsification cycle can run at a cycle limit when checks remain open. This is a
  scheduled attempt, not a guarantee of a completed redteam pass: the frozen VEGFA run
  (`v2p-008`) admitted support only in cycle 2 and had no redteam cycle. A claim with an
  open check is shown as running, not passed.
- Redteam tries to refute the claim using a 12-tool safety/genetics/trial/literature
  registry. It returns no finding when the claim survives; raw search output is never
  auto-harvested as a refutation. Failed redteam jobs release the question for retry.
- Counter-evidence that passes the same hard gates and critic is admitted alongside the
  original claim with stance `opposes` or `qualifies`. It is never silently merged or
  dropped.
- The deterministic ledger groups claims by `{subject, object}`, links challenges,
  counts evidence channels and source domains, and computes a transparent 0–100
  readiness score (breadth 30, triangulation 20, translational 20, falsification 20,
  auditability 10). Contested, qualified, un-falsified or under-evidenced groups cannot
  be `diligence_ready`.
- A verbatim **quote gate** checks any worker-supplied quote against the cited tool
  result summary on token boundaries; a supplied quote that does not appear rejects
  before the model critic. Legacy artifacts without quotes remain compatible.
- Experts can record append-only **adjudications** (`uphold`, `reject`, `narrow`) on
  admitted counter-evidence, in-run or with `mycelia --adjudicate`. Latest ruling
  wins; rejected challenges are excluded from the score but stay visible, narrowed
  ones become qualifications, and the dossier/audit update atomically.
- The dossier (`dossier.md`, `dossier.html`, `evidence.json`) shows the decision,
  score breakdown, supporting case, counter-evidence, unresolved conflicts, deferred
  claims, expert adjudications, open questions and next checks. `mycelia --audit`
  recomputes the ledger from `events.jsonl` and verifies the content hash and
  deliverables.
- The bundled `mycelia --showcase` applies this to JAK1 in Crohn disease using a
  curated real public-record snapshot: 10 supporting claims across 7 channels, 1
  admitted opposition (FDA boxed warning), 2 qualifications (broad expression, FAERS)
  and 1 deferred genetics gap. It is corroborated but **contested at 75/100**, and
  refuses to recommend advancing until the safety/differentiation objection is resolved.

The full protocol, schema, rubric, worked example and limits are in
[docs/EVIDENCE_COURT.md](EVIDENCE_COURT.md). The score is a prioritisation aid, not a
probability of truth or a clinical verdict.

---

## 8. Where the engineering risk actually is

1. **Cheap-model tool-call reliability.** Below a certain capability, models produce
   malformed tool calls faster than you can validate them. Mitigate with schema
   validation, one retry with the error as input, then kill the job.
2. **Cost of fan-out.** Even the default six workers × a long context is not cheap
   just because the per-token price is low; production plans discuss 40-worker scale
   only as a goal. The budget module caps estimated spend and the orchestrator is told
   its remaining budget (or plan) in every prompt.
3. **Benchmark honesty.** There is no accepted benchmark. PharmaBench (88 tasks) and
   MolBench exist but are author-proposed. If you quote a number, say whose benchmark
   it is and who wrote it. Mycelia's own frozen 8-item benchmark v2 and 20-item holdout
   are small, AI-annotated and (for the holdout) now burned for tuning; see
   `validation/` and `docs/REVIEW.md` for the actual numbers and limits.
4. **The demo gap.** Everything impressive in Stages 3–4 needs a GPU. The Stage 1–2
   target-evidence demo runs on a laptop. Build the demo there.

---

## 9. Sources

- [DrugHarness: An Evolvable Agent Harness for Computational Drug Discovery](https://arxiv.org/abs/2610.23791) — arXiv 2610.23791
- [Mozi: Governed Autonomy for Drug Discovery LLM Agents](https://arxiv.org/html/2603.03655v1) — arXiv 2603.03655
- [The rise of agentic AI in drug discovery](https://www.nature.com/articles/s44386-026-00075-0) — Nature, 2026 (paywalled; figures quoted secondhand, verify before citing)
- [DrugAgent: Automating AI-aided Drug Discovery Programming](https://arxiv.org/pdf/2411.15692)
- [AutoScientists: Self-Organizing Agent Teams for Long-Running Scientific Experimentation](https://arxiv.org/pdf/2605.28655)
- [Open Source Molecular Modeling](https://opensourcemolecularmodeling.github.io/) — license/status index
- [Top 10 Open-Source Software Tools in the Pharmaceutical Industry (2026)](https://intuitionlabs.ai/articles/top-10-opensource-software-pharma-industry) — vendor-authored, treat as a pointer list
- [ADMET review, Frontiers in Pharmacology 2026](https://www.frontiersin.org/journals/pharmacology/articles/10.3389/fphar.2026.1866562/full)
