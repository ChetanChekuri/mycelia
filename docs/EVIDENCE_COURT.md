# The Evidence Court

> How Mycelia tries to falsify its own conclusions, and why that is the product.

Most research agents are optimised to produce an answer. Mycelia is optimised to
show what survives scrutiny — and what does not.

This document describes the falsification protocol, structured claim schema,
readiness rubric, dossier outputs, audit check, and the limits of each. It is
written for scientists evaluating the software and for engineers extending it.

---

## 1. Why a critic is not enough

A conventional verifier asks: *"Is this claim supported by the source it cites?"*
That catches unsupported claims. It does not catch a claim that is supported by
one source but contradicted by another, or a programme whose biology is valid
but whose safety margin is not.

Mycelia separates two questions:

1. **Is this finding grounded?** (critic + deterministic hard gates)
2. **Does the conclusion survive an adversarial search?** (redteam + Evidence Court)

The first question protects the record from hallucination. The second protects a
decision from one-sided evidence. Both are needed; neither is sufficient alone.

---

## 2. The protocol, step by step

```
plan -> workers -> hard gates -> critic -> admitted claim
                                              |
                                              v
                               falsification question queued
                                              |
                                              v
                              redteam worker tries to refute
                                              |
                                              v
                              critic reviews counter-evidence
                                              |
                    +-------------------------+-------------------------+
                    |                                                   |
             challenge admitted                               no admitted challenge
                    |                                                   |
                    v                                                   v
       group becomes contested / qualified             falsification question closes
       conflict shown in dossier                       as "no admitted counter-evidence"
                    |                                                   |
                    +-------------------------+-------------------------+
                                              |
                                              v
                       Evidence Court ledger + readiness dossier + audit_id
```

### 2.1 Structured claims

Workers return an optional structured claim with every finding:

```json
{
  "title": "FDA label indicates RINVOQ for Crohn disease after TNF-blocker failure",
  "summary": "...",
  "source": "https://dailymed.nlm.nih.gov/...",
  "result_index": 1,
  "confidence": 0.95,
  "stance": "supports",
  "claim": {
    "subject": "JAK1",
    "predicate": "regulatory_approval",
    "object": "Crohn disease"
  }
}
```

- `stance` is one of `supports`, `opposes`, `qualifies`, `context`.
- `claim.subject` and `claim.object` group claims about the same target/disease.
- `claim.predicate` says what is claimed (`valid_target`, `clinical_precedent`,
  `safety_margin`, `tractability`, ...).
- Legacy findings without these fields are accepted; an admitted legacy finding
  defaults to `supports`, grouped under `Unscoped` unless fields exist.
- Counter-evidence carries `challenge_target`, the admitted artifact ID it
  challenges. The loop injects this for redteam jobs; the dossier links the two.

Structured claims are what allow `evals/score.py` to prefer declared stance over
keyword guessing while remaining backward compatible with older run logs.

### 2.2 Queueing falsification

After the critic reviews a cycle, `Harness._queue_falsification` looks at every
admitted `supports` finding that does not yet have a falsification question.
Questions are created with `origin="falsify:<artifact-id>"` and priority 5.0.
At most `max_challenges_per_cycle` (default 2) new checks are queued per cycle;
the backlog is drained in subsequent cycles. A question's text names the
artifact ID, title and summary, so the redteam worker knows exactly what it is
attacking.

### 2.3 Dispatch guarantee within a cycle

The planner is told that falsification questions belong to `redteam`, but the
loop does not depend on it. At the start of each cycle that runs:

- if a planner job is assigned to a falsification question, its role is forced
  to `redteam`, its objective is replaced by the question and its
  `target_artifact` is set from `origin`;
- if an open falsification question has no job, the loop appends a redteam job
  or replaces the last unassigned planner job.

This closes a failure mode where a planner drops the adversarial task inside a
cycle. It is **not** a promise that every support claim is checked: checks are
queued after the critic admits support, at most two new checks per cycle, and
the backlog drains in later cycles. When support is admitted in the last allowed
cycle, the loop can run one grace falsification cycle (used by `v2p-009` and
`v2p-012` in the v2.1 extension), but a run stopped at its cycle limit can still
end with open checks. The frozen VEGFA run (`v2p-008`) admitted support only in
cycle 2 and had no redteam cycle; a "guaranteed redteam pass" is therefore only
a scheduled attempt, not a completed check.

### 2.4 What the redteam worker sees

Redteam is a role-scoped worker, not a general-purpose second opinion. It sees
12 tools selected for refutation:

- PubMed, Europe PMC (`europepmc_abstracts`), ClinicalTrials.gov search and
  posted results (`clinicaltrials_search`, `clinicaltrials_results`)
- openFDA label, FAERS adverse-event summary, Drugs@FDA approvals
- ClinVar, GWAS Catalog v2, Human Protein Atlas
- ChEMBL target mechanisms, structural alerts

It does **not** see the full registry, the planner, or the original worker's
hidden reasoning. It sees the admitted claim, its summary, the goal and its tool
results. Its prompt requires it to:

- search for evidence a programme team would rather not see: terminated/failed
  trials, regulatory warnings, adverse-event signals, contradictory genetics or
  expression, chemical/structural liabilities;
- submit a finding only if a tool result materially weakens or qualifies the
  claim, using stance `opposes` or `qualifies`;
- return `findings: []`, `dead_end: true` and a short `note` if the claim
  survives, naming the sources checked;
- never turn an empty search into a challenge.

Raw redteam results are never auto-harvested into findings. The standard salvage
path that records the last tool result for an ordinary worker is disabled for
redteam, because a raw search result is not a refutation and an empty one is not
a survived check.

### 2.5 How a falsification question closes

After the critic reviews all artifacts produced in the cycle:

| Redteam job outcome | Question state | Ledger effect |
|---|---|---|
| Done; at least one artifact admitted | `closed`, "challenged by job-…" | `falsification_challenge` event; group becomes contested or qualified |
| Done; no artifact admitted | `closed`, "no admitted counter-evidence (job-…)" | `falsification_clear` event; if every support claim is closed, status `passed` |
| Failed or cancelled | released to `open` | retried on a later cycle; no pass |

A failed redteam job cannot manufacture a pass. A challenge that the critic
rejects or defers is logged as a review decision but does not count as admitted
counter-evidence.

### 2.6 Critic behavior with counter-evidence

The critic prompt instructs the verifier to admit well-grounded counter-evidence
even when it conflicts with an earlier finding, and to check the challenge's own
source rather than rejecting it because it disagrees. The deterministic hard
gates still apply first: no provenance → reject; empty result → defer; refusal →
reject; too short → reject. Conflicts are recorded in the ledger rather than
resolved by overwriting the original claim.

### 2.7 Verbatim quote gate

A real URL attached to an invented summary is the most plausible failure mode of
any tool-using research agent. The critic is a model check; the quote gate is a
second, deterministic check that costs nothing:

- Workers are asked to return `quote`: a short verbatim span (at least 12
  characters) copied from the selected tool result's summary.
- `quote_in_summary` normalises case, whitespace, curly quotes and dashes, then
  requires the quote to occur in the cited result's summary on token
  boundaries. A truncated quote such as `"ranks #1"` does **not** match
  `"ranks #14"`.
- If a quote was supplied and cannot be found, the artifact records
  `quote_verified: false` and `Critic._hard_gates` rejects it automatically
  before any model call.
- If no quote is supplied, legacy/demo compatibility is preserved (the critic
  still checks provenance and the full excerpt). Verified quotes are shown in
  the report and dossier and counted in `evidence.json`.

Quotes are evidence of faithful extraction, not of scientific truth; the
underlying source can still be wrong or misinterpreted.

### 2.8 Target-validity calibration

A live validation run on JAK1/Crohn showed that a capable model can still spend
a whole run producing true-but-useless bookkeeping ("a trial exists", "a
publication was found", "results are unavailable") and group claims under a drug
name instead of the target gene. The pipeline now calibrates for this:

- **Seed:** for a target-validity goal, opening questions cover clinical /
  regulatory proof, failed or terminated programmes, human genetics,
  target–disease association and expression, tractability/structure/chemical
  matter, and safety/selectivity liabilities — not "what papers exist".
- **Planner:** keeps the gene symbol and disease stable across jobs and asks for
  outcomes, approvals, failures, genetics or liabilities. A job's success
  condition names the stance evidence required.
- **Worker:** for target validity, `claim.subject` must be the gene symbol (never
  a drug, trial or publication) and `claim.object` the disease; `supports`,
  `opposes`, `qualifies` and `context` have explicit definitions. Bookkeeping is
  forbidden as a finding; an empty `findings` list with a note is preferred over
  padding the record. Workers are told to fetch posted outcome numbers with
  `clinicaltrials_results`, abstract text with `europepmc_abstracts`, and to link
  an approved drug to its target mechanism before claiming target validity.
- **Critic:** admits only evidence that materially bears on target validity and
  defers/rejects availability bookkeeping.
- **Hard gate:** an auto-harvested raw tool result (the salvage path for a worker
  that never emitted closing JSON) is always **deferred**, never admitted. If a
  worker explicitly returns `findings: []`, no salvage occurs at all.
- **Tooling:** `clinicaltrials_results` fetches posted outcome measures, group
  values and 95% CIs, and adverse-event term counts from ClinicalTrials.gov v2;
  absence of posted results is returned as `empty=True`. `europepmc_abstracts`
  is available to clinical workers, and `openfda_label` matches indication names
  across possessive/punctuation variants ("Crohn disease" ↔ "Crohn’s disease").

The calibrated live JAK1/Crohn run grouped all admitted evidence under
`JAK1 — Crohn disease`, admitted a trial-efficacy support and a boxed-warning
qualification, ran a redteam job that admitted a quote-verified safety
qualification, and passed audit.

---

## 3. The readiness rubric (v1)

The ledger is deterministic: no model calls, no network. It groups admitted
claims by normalized `subject + object` and applies the following transparent
points:

| Component | Max | Rule |
|---|---:|---|
| Evidence breadth | 30 | 6 points per distinct evidence channel supporting the group |
| Triangulation | 20 | 5 per distinct source domain (max 15) + 5 if ≥2 tools produced support |
| Translational data | 20 | 10 if clinical trials support + 5 if human genetics support + 5 if safety/regulatory support |
| Falsification | 20 | 20 if every supporting claim closed a check with no admitted challenge; 5 if qualified; 0 if contested, running or not run |
| Auditability | 10 | 10 if every effective admitted claim in the group (rejected challenges excluded) is grounded and carries a source |
| **Total** | **100** | |

Evidence channels are mapped from tools: target–disease association, protein
annotation, structure, chemical matter/mechanism, human genetics, clinical
trials, FDA safety/regulatory, expression, pathways/interactions, literature,
cheminformatics, computation, synthetic demo and other. Source domains map URLs
to Open Targets, ClinicalTrials.gov, DailyMed, EBI (ChEMBL), RCSB, AlphaFold,
Reactome, STRING, UniProt, HPA, openFDA, PubMed and so on.

### Readiness levels

- **Insufficient** — no supporting claim admitted, or score < 25.
- **Hypothesis** — some support, but fewer than 3 channels, fewer than 2
  supporting claims, or score < 50.
- **Corroborated** — score ≥ 50, ≥ 3 channels and ≥ 2 supporting claims.
- **Diligence-ready** — score ≥ 75, ≥ 4 channels, ≥ 3 source domains, no
  blockers, and falsification passed for every supporting claim.

A group's **posture** is separate from readiness: `contested`, `qualified`,
`falsification_passed`, `falsification_running` or `not_stress_tested`.
Counter-evidence lowers the falsification component to zero and adds explicit
blockers, so a contested group cannot be `diligence_ready` even with strong
biology.

### 3.1 Expert adjudications (human rulings)

The dossier surfaces conflicts; it does not pretend an algorithm can settle
every scientific disagreement. Once a challenge is admitted, an expert can
record a ruling:

| Ruling | Effect in the ledger | Still visible? |
|---|---|---|
| `uphold` | Counter-evidence stays in force; group remains contested/qualified; blockers and decision name the upheld ruling | Yes, with reviewer and rationale |
| `reject` | Challenge is excluded from the score and conflicts; if no effective challenge remains and falsification closed, the group can become diligence-ready | Yes, under Expert adjudications as excluded from score |
| `narrow` | An opposition is treated as a qualification; falsification component becomes 5; group stays qualified with blockers | Yes, with narrowed scope |

Rulings are append-only `adjudication` events (`id`, `challenge`, `ruling`,
`note`, `reviewer`, `at`). Re-ruling appends a new event; the latest valid
ruling wins, while earlier rulings remain in `events.jsonl`. Rulings are human
judgements recorded with attribution, not tool-grounded evidence — the ledger
keeps them in a separate section and the method caveats state this explicitly.
They never delete the original counter-evidence artifact.

Record a ruling offline (rewrites report and dossier atomically; audit still
verifies) or in-run with `/adjudicate`:

```sh
mycelia --adjudicate <run-dir|latest> --challenge find-0024 --ruling narrow \
  --note "Narrow to a differentiated safety-margin strategy." --reviewer "Dr. Reviewer"
```

In the JAK1 showcase, ruling the boxed warning `reject` would unlock 95/100 and
`diligence_ready`; `narrow` produces 80/100 qualified; `uphold` keeps 75/100
contested. Each outcome is explicit about what the expert decided and who is
accountable.

### What the rubric is not

- It is not a probability that the target is correct.
- It is not a substitute for primary-source review, statistical appraisal of
  study quality, or wet-lab validation.
- It can be gamed by splitting one source into several claims; the dossier shows
  every claim and source so a reviewer can see duplication.
- `diligence_ready` means "ready for expert diligence" — never "validated" or
  "approved".

---

## 4. Worked example: JAK1 in Crohn disease

`mycelia --showcase` builds the bundled run in
[`showcase/jak1-crohn/`](../showcase/jak1-crohn/). The snapshot was retrieved on
2026-12-19 from real public endpoints and parsed deterministically; no model is
called.

**Supporting evidence (10 admitted claims, 7 channels):**

| Channel | Source | Claim |
|---|---|---|
| Target–disease association | Open Targets | JAK1 ranks #14 of 6,355 Crohn disease targets (score 0.564) |
| Clinical trials | ClinicalTrials.gov | Upadacitinib Phase 3 NCT03345836 and Phase 2 NCT02782663 completed with posted results |
| FDA label | DailyMed | RINVOQ indicated for Crohn disease after TNF-blocker failure / when TNF blockers are inadvisable |
| Chemical mechanism | ChEMBL | 17 JAK1 mechanism records, 9 at phase 4; upadacitinib parent CHEMBL3622821 is a phase-4 JAK1 inhibitor |
| Measured potency | ChEMBL | 14,914 JAK1 IC50 records (nM, filtered); 3.0 nM and 11.0 nM IC50 examples in the returned page |
| Structure | RCSB PDB | 6DBN X-ray at 2.48 Å with a bound compound |
| Structure | AlphaFold DB | Full-length v6 predicted model, residues 1–1154 |
| Pathways | Reactome | 31 mapped pathways including IL-6, interferon and IL-10/12 signalling |
| Interactions | STRING | High-confidence STAT1/STAT3/IL6ST/IL2RB/PTPN11/IFNAR1 partners |
| Protein annotation | UniProt | Reviewed P23458, 1,154 aa, 52 PDB cross-references |

**Counter-evidence and qualifications (admitted):**

- **Contradicts** — FDA boxed warning: serious infections, mortality (another JAK
  inhibitor vs TNF blockers in RA patients ≥50 with cardiovascular risk),
  malignancies, MACE and thrombosis. Use is positioned after TNF-blocker failure.
- **Qualifies** — HPA: JAK1 RNA has low tissue specificity; broad expression is a
  safety-by-expression flag, not a toxicity verdict.
- **Qualifies** — FAERS: 85,284 spontaneous reports mention upadacitinib in any
  role; top terms are pain, arthralgia, drug ineffective, rheumatoid arthritis and
  COVID-19. Counts are not incidence and do not establish causation.

**Deferred (excluded from score):** no curated GWAS Catalog association for
JAK1 + Crohn disease (0 of 144 general JAK1 associations), and ClinVar's 27
pathogenic/likely-pathogenic JAK1-matching records include multi-gene
copy-number variants. Absence from GWAS is not evidence against a downstream
cytokine-signalling target; the claim is deferred with that reason.

**Result:** Corroborated, **contested**, 75/100. Score breakdown: breadth 30 +
triangulation 20 + translational 15 + falsification 0 + auditability 10 = 75.
Decision: *"Contested. Do not advance until the admitted counter-evidence is
resolved or the claim is narrowed."* Next checks include expert adjudication,
a named mitigation for the safety qualification, and resolving the deferred
genetics claim.

This is the behavior the product is built to produce: strong biology is
recognised, the safety objection is not hidden, and the dossier does not call a
contested programme ready.

---

## 5. Outputs and integrity

Every report write produces:

- `dossier.md` — Markdown decision memo
- `dossier.html` — self-contained, print-friendly HTML dossier (no JavaScript,
  no external assets, strict CSP meta, all text escaped, only safe http(s) URLs
  linked)
- `evidence.json` — machine-readable ledger with schema version, claims,
  sources, conflicts, rubric, method and `audit_id`

`report.md` and `report.html` link to the dossier.

`mycelia --audit <run-dir|latest>` re-reads `events.jsonl` and rebuilds the
ledger offline. It compares all decision-bearing fields of `evidence.json`
(claims, groups, conflicts, adjudications, summary, method, snapshot flags,
audit id) against the replay, and verifies `report.md`, `report.html`,
`dossier.md` and `dossier.html` against the SHA-256 `deliverables` manifest
stored in `evidence.json`. Edited prose, edited evidence fields, a stale
dossier, a missing file or a non-object `evidence.json` all fail cleanly. It is
a content-integrity check, not a cryptographic signature; it does not prove who
wrote a file or that the underlying science is correct. A run in progress holds
the log lock and cannot be audited until it closes. Generated timestamps,
`reason` strings and elapsed-time lines in the report are not part of the
replay comparison.

`mycelia --adjudicate <run-dir|latest> --challenge <id> --ruling
<uphold|reject|narrow> --note "<rationale>" [--reviewer <name>]` appends the
ruling event and rewrites all deliverables atomically. `resume` replays
adjudications and produces the same `audit_id`. `evals/score.py` also applies
the latest ruling when scoring: rejected challenges are ignored and narrowed
ones count as neutral qualifications.

---

## 6. Compatibility, resume and demo behavior

- **Offline demo and Study 17 sample:** falsification is disabled so their
  scripted counts and screenshots remain stable. Demo runs still emit the
  dossier and ledger; their banner marks them as simulations.
- **Normal live runs:** falsification is on by default; disable with
  `--no-falsify`.
- **Resume:** structured `stance`, `claim` and `challenge_target` live in the
  existing artifact `data` payload and round-trip through the existing log
  schema. Falsification questions replay as normal questions with their
  `origin` and closings, so a resumed run retains `passed` / `contested` state
  without inflating spend. Log `schema` remains 1; older logs remain resumable.
- **Claim deduplication:** `claim_key` includes the artifact data, so adding
  structured fields changes fingerprints for new artifacts only; a resumed old
  run recomputes fingerprints from logged artifacts.
- **Showcase:** built from bundled JSON, uses the real Blackboard and report
  writers, writes normal log events, and is explicitly labelled
  `provider=public-snapshot` with a "curated public-record snapshot" banner in
  the report and dossier. It makes no network or model calls at build time.

---

## 7. Tool-specific caveats (surfaced in outputs)

- **ClinVar:** counts are records, not patients; classifications come from
  submitters and are not medical advice. Large copy-number variants can match a
  gene query without being gene-level loss-of-function evidence.
- **GWAS Catalog v2:** curated top associations, not causal variants; loci often
  span multiple genes. The tool fetches a bounded page and reports the
  highest-significance subset of that page, with a qualifier when the total
  exceeds the page size.
- **Human Protein Atlas:** expression breadth is a hypothesis-generating safety
  clue, not a toxicity verdict.
- **STRING / Reactome:** interaction and pathway annotations are context, not
  proof of causal direction.
- **ChEMBL:** max phase is a registry annotation, not proof of approval in a
  specific indication; biochemical potency does not establish selectivity or
  cellular efficacy.
- **openFDA labels:** excerpts are bounded; use the `indication` parameter to
  centre the excerpt on a disease and verify the full label before decisions.
- **FAERS:** spontaneous reports lack a denominator, may be duplicated and are
  confounded by indication; counts are not incidence and cannot establish
  causation.
- **Drugs@FDA:** application records show approvals/submissions, not the
  approved indication (use the label tool for that).

---

## 8. Extending the protocol

- Add a new tool: register it in `mycelia/tools/`, map its channel label in
  `TOOL_CHANNELS` (`mycelia/evidence.py`), add role membership and a mocked
  fetch/parse test.
- Add a new challenge trigger: add a queue condition in
  `Harness._queue_falsification`; for candidate molecules, a future
  implementation can reuse `target_artifact` with a candidate ID and a
  chemistry-focused redteam tool set.
- Change the rubric: bump the method name/version in `build_ledger`, add tests
  for thresholds, and never present the score without its breakdown and limits.
- Add evaluation datasets: keep versioned JSONL files and use `tests/test_evals.py`
  schema validation; never overwrite v1 labels.

---

## 9. Verification

```sh
python3 -m unittest discover -s tests
python3 -m mycelia --showcase --run-dir /tmp/mycelia-showcase --no-color
python3 -m mycelia --audit showcase/jak1-crohn --no-color
mycelia --demo --cycles 2
```

The test suite includes: evidence-rubric thresholds, dossier escaping and
injection tests, conflict linking, resume round-trips, redteam harvest/no-finding
behavior, failed-job retry, planner-omission injection, showcase schema and
offline build, audit tamper detection, structured-stance evaluation, verbatim
quote-gate matching/rejection, expert adjudication rulings and latest-wins
persistence, CLI adjudication, and mocked HTTP tests for all nine translational
tools. Test counts are historical in this document; run the suite for the
current count.
