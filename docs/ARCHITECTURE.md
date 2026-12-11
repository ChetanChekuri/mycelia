# Mycelia — what a drug-discovery agent harness actually needs

> Working name. **Check trademark availability before you use it on anything public.**

This document is the research step: what a harness has to contain before it can do
useful work in drug discovery, what the published prior art already achieves, and the
architecture that follows from both.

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
3. **Failure isolation.** 40 independent workers means one hallucinated tool call kills one
   job, not the run. Prior art lists exactly this as a top failure mode.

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

| Failure mode | Source | Mitigation in this design |
|---|---|---|
| Tool selection degrades as the registry grows | Mozi §5.3 | Role-scoped registries; a worker never sees all tools |
| Repeated failed tool calls → infinite loop | Mozi, STELLA | Per-job strike limit; failures are terminal for the job, not the run |
| Parameter hallucination (invented args, type errors) | Mozi §5.3 | Hard JSON-schema validation before dispatch; error returned as data |
| Search without execution ("researching forever") | Mozi | Alternation rule: a search must be followed by an execute |
| Retrieval blows the token budget | MiroThinker | Retrieval returns artifact handles, not full text; summaries only |
| Over-reliance on model priors instead of tools | Biomni critique | Claims without a provenance record are rejected by the critic |
| Brittle custom code | Biomni critique | Tools are pinned library calls, not agent-authored scripts |
| Error accumulation across long runs | all | Critic admit/reject/defer gate between every stage |
| Context rot on perpetual runs | — | Rolling summary + external artifact store, never one growing transcript |
| No uncertainty quantification on surrogate models | Mozi §6 | Consensus scoring across ≥2 independent methods before promotion |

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
                                      └──▶ back to ORCHESTRATOR, forever
```

### Design decisions and why

**Perpetual, not terminating.** The loop maintains a *frontier* of open questions. A job
completing does not end the run, it mutates the frontier. There is no "done" state because
drug discovery has no done state. The user stops it.

**Steering is a queue, not an interrupt.** User input is drained at turn boundaries and
injected as a high-priority directive into the orchestrator's next context. This means
steering never corrupts an in-flight tool call, and it never gets lost. Three kinds:
`steer` (change priorities), `constrain` (a hard rule added to every future prompt), and
`ask` (answer from the blackboard without disturbing the loop).

**The orchestrator cannot touch science tools.** It plans and nothing else. This is Mozi's
"Strict Mode" and it is the single highest-leverage guardrail: it makes the planner's
context small and stable, which is what cheap models need.

**Workers are role-scoped and ephemeral.** A `literature` worker sees 6 tools. A `chem`
worker sees 9. Neither sees 80. Tool-selection accuracy is inversely proportional to
registry size, so the registry a model sees is always small.

**The critic is cheap model + hard rules, in that order.** Deterministic gates run first
and for free: does the SMILES parse, is the Tanimoto in range, did PAINS fire, is there a
provenance record. Only survivors cost a model call. This is where cheap-model economics
actually come from — not from the model being cheap, but from most candidates dying before
a model ever looks at them.

**Everything is an artifact with provenance.** A claim with no `(agent, tool, params,
timestamp)` record is not a finding, it is a hallucination, and the critic rejects it
automatically. This is both a correctness mechanism and the thing you sell to a regulated
buyer.

**Skill induction is the moat.** Periodically, an inducer reads a batch of completed jobs
and writes a skill: a goal, an *observable applicability condition*, and a recommended
action, with sources. At dispatch, conditions are evaluated against visible state as
supported / contradicted / unknown. A review agent admits, rejects, or defers each skill.
This is the mechanism that produced 62.2% → 81.1% in the prior art, and it compounds:
every run makes the next run better, on a model you do not own and do not pay to train.

---

## 6. What is built here vs. what is stubbed

Implemented and runnable, zero dependencies, stdlib only:

- The full perpetual loop, steering queue, blackboard, provenance, budget accounting
- Role-scoped tool registry with JSON-schema parameter validation
- 14 real tools against verified keyless APIs: Europe PMC, ChEMBL, PubChem, UniProt,
  RCSB PDB, AlphaFold DB, ClinicalTrials.gov v2, Open Targets, bioRxiv
- Deterministic cheminformatics that need no RDKit: SMILES sanity, Lipinski, heavy-atom
  and ring counts, Murcko-ish scaffold key, PAINS-subset alerts
- Critic with hard gates + model gate, skill induction, skill review
- Claude-Code-style TUI: streaming, spinner, mid-run input, `/` commands
- A mock model provider so the whole thing runs with no API key

Stubbed behind a clear interface, because they need a GPU or a license:

- `dock_vina`, `cofold_boltz2`, `generate_diffsbdd`, `admet_ai`, `retrosynth_aizynth`
  — each raises `ToolUnavailable` with the exact install command. Swap in real ones
  without touching the loop.

RDKit is detected at import and used if present; the fallbacks are honest approximations
and label themselves as such in provenance.

---

## 7. Where the engineering risk actually is

1. **Cheap-model tool-call reliability.** Below a certain capability, models produce
   malformed tool calls faster than you can validate them. Mitigate with schema
   validation, one retry with the error as input, then kill the job.
2. **Cost of fan-out.** 40 workers × a long context is not cheap just because the
   per-token price is low. The budget module caps spend and the orchestrator is told its
   remaining budget in every prompt.
3. **Benchmark honesty.** There is no accepted benchmark. PharmaBench (88 tasks) and
   MolBench exist but are author-proposed. If you quote a number, say whose benchmark it
   is and who wrote it.
4. **The demo gap.** Everything impressive in Stages 3–4 needs a GPU. Your Stage 1–2 demo
   runs on a laptop. Build the demo there.

---

## 8. Sources

- [DrugHarness: An Evolvable Agent Harness for Computational Drug Discovery](https://arxiv.org/abs/2610.23791) — arXiv 2610.23791
- [Mozi: Governed Autonomy for Drug Discovery LLM Agents](https://arxiv.org/html/2603.03655v1) — arXiv 2603.03655
- [The rise of agentic AI in drug discovery](https://www.nature.com/articles/s44386-026-00075-0) — Nature, 2026 (paywalled; figures quoted secondhand, verify before citing)
- [DrugAgent: Automating AI-aided Drug Discovery Programming](https://arxiv.org/pdf/2411.15692)
- [AutoScientists: Self-Organizing Agent Teams for Long-Running Scientific Experimentation](https://arxiv.org/pdf/2605.28655)
- [Open Source Molecular Modeling](https://opensourcemolecularmodeling.github.io/) — license/status index
- [Top 10 Open-Source Software Tools in the Pharmaceutical Industry (2026)](https://intuitionlabs.ai/articles/top-10-opensource-software-pharma-industry) — vendor-authored, treat as a pointer list
- [ADMET review, Frontiers in Pharmacology 2026](https://www.frontiersin.org/journals/pharmacology/articles/10.3389/fphar.2026.1866562/full)
