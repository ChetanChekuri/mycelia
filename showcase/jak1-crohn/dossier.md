# Mycelia decision dossier

**Goal:** Should a new small-molecule programme target JAK1 for Crohn disease? Assess clinical validation, tractability and the safety/differentiation bar.

Generated 2026-12-19T16:40:58Z · audit `75d19183aee545d3` · readiness rubric Mycelia evidence readiness rubric v1

> **Curated public-record snapshot** · Deterministic extraction from bundled records; no model reasoning. Re-query live sources before acting.

## Decision posture

- **Groups evaluated:** 1 · **admitted claims:** 13 (effective stance — support 10, oppose 1, qualify 2, context 0; raw admitted: support 10, oppose 1, qualify 2)
- **Contested groups:** 1 · **diligence-ready:** 0 · **distinct sources:** 12
- **Falsification questions closed:** 10 of 10 · **open questions:** 4
- **Expert adjudications:** 0 (uphold 0, reject 0, narrow 0) · **unadjudicated challenges:** 3

| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |
|---|---|---|---|---|---|
| JAK1 — Crohn disease | Corroborated | Contested | 75/100 | 10 / 1 / 2 | Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed. |

## JAK1 — Crohn disease

**Decision:** Contested. Do not advance until the admitted counter-evidence is resolved or the claim is narrowed.

**Readiness:** Corroborated (75/100) · **Posture:** Contested

Rubric: evidence breadth 30 · triangulation 20 · translational 15 · falsification 0 · auditability 10 (max 30 + 20 + 20 + 20 + 10 = 100)

**Blockers:** contradicted by admitted counter-evidence; materially qualified by admitted counter-evidence

### Supporting case

- `find-0004` **JAK1 ranks #14 among Crohn disease targets in Open Targets** (Target–disease association, critic 0.85) — https://platform.opentargets.org/disease/MONDO_0005011/associations
  Open Targets returns 6,355 targets associated with Crohn disease (MONDO_0005011). JAK1 (ENSG00000162434) ranks #14 with an aggregate association score of 0.564; NOD2 (#1, 0.773) and TNF (#7, 0.624) are above it.
- `find-0005` **Upadacitinib completed Phase 3 and Phase 2 Crohn disease trials with posted results** (Clinical trials, critic 0.90) — https://clinicaltrials.gov/study/NCT03345836
  ClinicalTrials.gov lists NCT03345836 (Phase 3, COMPLETED, 2017, results posted) and NCT02782663 (Phase 2, COMPLETED, 2016, results posted) testing upadacitinib in Crohn disease. The Phase 3 record is 'A Study of the Efficacy and Safety of Upadacitinib (ABT-494) in Participants With Moderately to Severely Active Crohn's Disease Who Have Inadequately…'. Both records carry posted results; the snapshot does not re-analyse the endpoints.
- `find-0006` **FDA label indicates RINVOQ (upadacitinib) for Crohn disease after TNF-blocker failure** (FDA label & warnings, critic 0.95) — https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
  FDA label for Rinvoq (UPADACITINIB; AbbVie Inc.; effective 2026-11-19) states: "RINVOQ is indicated for the treatment of adult patients with moderately to severely active Crohn’s disease (CD) who have had an inadequate response or intolerance to one or more TNF blockers. If TNF blockers are clinically inadvisable, patients should have received at least one approved systemic therapy prior to use of RINVOQ."
- `find-0007` **Nine approved-phase JAK1 inhibitor mechanism records exist in ChEMBL** (Mechanism & clinical phase, critic 0.90) — https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL2835/
  ChEMBL target CHEMBL2835 (JAK1) has 17 mechanism records, 9 at max_phase 4. Upadacitinib's parent molecule CHEMBL3622821 appears via salt/record CHEMBL5315119 as a phase-4 JAK1 inhibitor with disease_efficacy=1. ChEMBL phase is a registry annotation, not proof of approval in Crohn disease.
- `find-0008` **Low-nanomolar JAK1 inhibitors exist in measured ChEMBL bioactivity data** (Measured bioactivity, critic 0.85) — https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL2835/
  ChEMBL returns 14,914 JAK1 IC50 records standardised in nM for CHEMBL2835. Among those &lt;=1000 nM, the potent examples returned include CHEMBL1789941 (IC50 3.0 nM, pChEMBL 8.52) and CHEMBL1078178 (IC50 11.0 nM, pChEMBL 7.96). Potency in biochemical assays does not establish selectivity or cellular efficacy.
- `find-0009` **Experimental JAK1 structure 6DBN resolves a ligand-bound kinase at 2.48 Å** (Experimental structure, critic 0.85) — https://www.rcsb.org/structure/6DBN
  RCSB PDB entry 6DBN ('Jak1 with compound 23') is an X-ray structure at 2.48 Å with 1 polymer entity and 1 non-polymer entity. Resolution alone does not establish druggability of a specific pocket, but shows a ligand-bound JAK1 structure is available.
- `find-0010` **AlphaFold DB provides a full-length predicted JAK1 model (v6, residues 1–1154)** (Predicted structure, critic 0.75) — https://alphafold.ebi.ac.uk/entry/P23458
  AlphaFold DB returns model v6 for human JAK1 (P23458), covering residues 1–1154. This is a predicted model, not experimental evidence, and requires pLDDT inspection before use in docking.
- `find-0011` **JAK1 maps to interleukin and interferon signalling pathways in Reactome** (Reactome pathways, critic 0.85) — https://reactome.org/content/query?q=P23458
  Reactome maps 31 pathways to JAK1 (P23458), including IL-6-type cytokine receptor ligand interactions (R-HSA-6788467); Interferon alpha/beta signaling (R-HSA-909733); Interferon gamma signaling (R-HSA-877300); Interleukin-10 signaling (R-HSA-6783783); Interleukin-12 signaling (R-HSA-9020591). This places JAK1 directly in cytokine signalling relevant to inflammatory bowel disease.
- `find-0012` **JAK1 sits in a high-confidence STAT/cytokine-receptor interaction network** (Protein interactions, critic 0.80) — https://string-db.org/cgi/network?identifiers=JAK1&amp;species=9606
  STRING (Homo sapiens, combined score &gt;= 700/1000) places JAK1 with STAT1, STAT3, IL6ST, IL2RB and PTPN11 at combined scores of 0.999, and IFNAR1 at 0.998. These are functional/physical interaction associations; they do not prove that JAK1 is the causal node in Crohn disease.
- `find-0013` **Reviewed UniProt entry P23458 defines human JAK1 (1,154 aa, 52 PDB cross-references)** (Protein annotation, critic 0.90) — https://www.uniprot.org/uniprotkb/P23458
  UniProt P23458 is Tyrosine-protein kinase JAK1 (gene JAK1), 1154 amino acids, reviewed, with 52 experimental PDB cross-references. This anchors the target identity used by the other tools.

### Counter-evidence and qualifications

- `find-0024` **CONTRADICTS** — **BOXED WARNING: serious infections, mortality, malignancy, MACE and thrombosis** → challenges `find-0006`
  The RINVOQ label carries a boxed warning for serious infections (including TB, fungal and opportunistic infections), higher all-cause mortality including sudden cardiovascular death with another JAK inhibitor vs TNF blockers in RA patients &gt;=50 with cardiovascular risk factors, malignancies (including lymphoma and lung cancer), major adverse cardiovascular events (MACE) and thrombosis. Use is positioned after TNF-blocker failure or when TNF blockers are inadvisable, and combination with other J…
  Source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- `find-0025` **QUALIFIES** — **QUALIFIES: JAK1 expression has low tissue specificity in Human Protein Atlas**
  Human Protein Atlas classifies JAK1 RNA as 'Low tissue specificity', with no tissue-enriched nTPM values returned in the queried columns. Broad expression is a hypothesis-generating safety-by-expression flag for systemic inhibition; it is not a toxicity verdict.
  Source: https://www.proteinatlas.org/ENSG00000162434-JAK1
- `find-0026` **QUALIFIES** — **QUALIFIES: FAERS holds 85k+ reports mentioning upadacitinib; counts are not incidence**
  FAERS via openFDA returns 85,284 spontaneous reports mentioning upadacitinib in any role. Top reported reaction terms are PAIN (5,607), ARTHRALGIA (5,049), DRUG INEFFECTIVE (4,961), RHEUMATOID ARTHRITIS (3,494), COVID-19 (3,238). Reports are voluntary, lack a denominator, may be duplicated and are confounded by indication (including rheumatoid arthritis); these counts are not incidence and do not establish causation. Treated only as an audit-triggering signal.
  Source: https://api.fda.gov/drug/event.json?search=%28patient.drug.openfda.generic_name%3A%22upadacitinib%22+OR+patient.drug.openfda.brand_name%3A%22upadacitinib%22+OR+patient.drug.openfda.substance_name%3A%22upadacitinib%22%29&count=patient.reaction.reactionmeddrapt.exact

### Deferred evidence (excluded from score)

- `find-0027` **DEFERRED: no curated JAK1–Crohn GWAS association; 27 ClinVar pathogenic-matching records need review** — Absence of curated GWAS associations is not evidence against causality; JAK1 may act downstream of cytokine signalling. Not counted as support or contradiction.  
  GWAS Catalog v2 returns 0 curated associations for mapped_gene=JAK1 plus efo_trait=Crohn disease, while JAK1 has 144 curated associations overall (top examples are monocyte and eosinophil traits). ClinVar lists 27 pathogenic or likely pathogenic records matching JAK1\[gene\], but returned examples are multi-gene copy-number variants rather than gene-level loss-of-function evidence. Absence from GWAS is not evidence against a downstream cytokine-signalling target; this claim is deferred and exclud…  
  Source: https://www.ebi.ac.uk/gwas/search?mapped_gene=JAK1&amp;efo_trait=Crohn+disease

### What would change our mind / next checks

- Convene an expert review to adjudicate the admitted counter-evidence or narrow the claim to what survives it.
- State the qualification in the target product profile and attach a measurable mitigation / assay to it.
- Resolve 1 deferred claim(s) (find-0027) before promoting the group.
- Check ClinVar and GWAS Catalog for human genetic support
- Check PubMed and Europe PMC for independent replication

## Unresolved conflicts

- `find-0006` vs `find-0024` (opposes): **FDA label indicates RINVOQ (upadacitinib) for Crohn disease after TNF-blocker failure** ↔ **BOXED WARNING: serious infections, mortality, malignancy, MACE and thrombosis** — The RINVOQ label carries a boxed warning for serious infections (including TB, fungal and opportunistic infections), higher all-cause mortality including sudden cardiovascular death with another JAK inhibitor vs TNF blockers in RA patients &gt;=50 with cardiovascular risk factors, malignancies (including lymphoma and lung cancer), major adverse cardiovascular events (MACE) and thrombosis. Use is pos…

## Open questions

- `q-0028` [snapshot:open] Which JAK1-selective or gut-restricted modality can improve the boxed-warning safety margin enough to differentiate from approved JAK inhibitors and biologics?
- `q-0029` [snapshot:open] Does JAK1 have gene-level human genetic support in Crohn disease, independent of large multi-gene copy-number variants?
- `q-0030` [snapshot:open] What clinical endpoint and comparator would a new JAK1 programme need to beat in the TNF-blocker-inadequate Crohn disease population?
- `q-0031` [snapshot:open] Are JAK1-sparing or TYK2-selective mechanisms preferable for the same cytokine axis?

## Method and limits

A deterministic, transparent prioritisation aid over critic-admitted, tool-grounded claims. It is not a probability of truth, a clinical judgement, or an investment recommendation.

- Evidence breadth: 6 points per independent evidence channel supporting the claim, max 30.
- Triangulation: 5 per independent source domain (max 15) + 5 if at least two tools produced support.
- Translational data: 10 clinical + 5 human genetics + 5 safety/regulatory support.
- Falsification: 20 if every supporting claim closed an adversarial check without admitted counter-evidence; 5 if qualified; 0 if contested, running or not run.
- Auditability: 10 if every admitted claim is grounded with a source.

**Levels.** Insufficient: no support or score < 25. Hypothesis: early support. Corroborated: score ≥ 50, ≥ 3 channels and ≥ 2 supporting claims. Diligence-ready: score ≥ 75, ≥ 4 channels, ≥ 3 domains, no blockers and falsification passed.

**Limits.** This rubric counts and organises evidence; it does not weigh study quality statistically or prove truth. Splitting one source into several claims can inflate counts. A passed falsification means scheduled adversarial searches closed without an admitted challenge, not that no contradicting evidence exists. Expert adjudications are recorded human rulings, not new evidence: a rejected challenge is excluded from the score and shown above, a narrowed claim is treated as a qualification, and an upheld challenge stays contested or qualified. Database links do not confirm claims. FAERS report counts are not incidence and do not establish causation. Every result is a computational hypothesis for expert review and, eventually, wet-lab validation.

See also: report.md · report.html · evidence.json
