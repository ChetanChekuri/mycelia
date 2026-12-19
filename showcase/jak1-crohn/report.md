# Mycelia run report

**Goal:** Should a new small-molecule programme target JAK1 for Crohn disease? Assess clinical validation, tractability and the safety/differentiation bar.

Cycles: 2 · artifacts: 14 · skills induced: 0 · elapsed: 0.0s

> **Curated public-record snapshot** · Deterministic extraction from bundled public records; no model reasoning. Re-query live sources before acting.

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** public-snapshot · Curated public-record snapshot · deterministic extraction · **Model calls** 0 · **Stop reason** curated public-record snapshot 2026-12-19

**Jobs** 14 completed · 0 failed · 0 cancelled · 4 open questions

**Distinct results supporting admitted or deferred claims** 14 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### FDA label indicates RINVOQ (upadacitinib) for Crohn disease after TNF-blocker failure  `find-0006`

FDA label for Rinvoq (UPADACITINIB; AbbVie Inc.; effective 2026-11-19) states: "RINVOQ is indicated for the treatment of adult patients with moderately to severely active Crohn’s disease (CD) who have had an inadequate response or intolerance to one or more TNF blockers. If TNF blockers are clinically inadvisable, patients should have received at least one approved systemic therapy prior to use of RINVOQ."

- score: 0.95
- review: Grounded in the current FDA label; the Crohn indication appears verbatim under section 1.6.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095

### BOXED WARNING: serious infections, mortality, malignancy, MACE and thrombosis  `find-0024`

The RINVOQ label carries a boxed warning for serious infections (including TB, fungal and opportunistic infections), higher all-cause mortality including sudden cardiovascular death with another JAK inhibitor vs TNF blockers in RA patients >=50 with cardiovascular risk factors, malignancies (including lymphoma and lung cancer), major adverse cardiovascular events (MACE) and thrombosis. Use is positioned after TNF-blocker failure or when TNF blockers are inadvisable, and combination with other JAK inhibitors, biologics or potent immunosuppressants is not recommended. This contests a clean safety margin for an undifferentiated new JAK1 inhibitor.

- score: 0.95
- review: Grounded in the FDA label boxed warning; admitted as counter-evidence to a clean safety-margin claim.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095

### Upadacitinib completed Phase 3 and Phase 2 Crohn disease trials with posted results  `find-0005`

ClinicalTrials.gov lists NCT03345836 (Phase 3, COMPLETED, 2017, results posted) and NCT02782663 (Phase 2, COMPLETED, 2016, results posted) testing upadacitinib in Crohn disease. The Phase 3 record is 'A Study of the Efficacy and Safety of Upadacitinib (ABT-494) in Participants With Moderately to Severely Active Crohn's Disease Who Have Inadequately…'. Both records carry posted results; the snapshot does not re-analyse the endpoints.

- score: 0.90
- review: Grounded in ClinicalTrials.gov records for upadacitinib in Crohn disease; both trials are completed with results posted.
- tool: `clinicaltrials_search`
- source: https://clinicaltrials.gov/study/NCT03345836
- records: https://clinicaltrials.gov/study/NCT03345836, https://clinicaltrials.gov/study/NCT02782663

### Nine approved-phase JAK1 inhibitor mechanism records exist in ChEMBL  `find-0007`

ChEMBL target CHEMBL2835 (JAK1) has 17 mechanism records, 9 at max_phase 4. Upadacitinib's parent molecule CHEMBL3622821 appears via salt/record CHEMBL5315119 as a phase-4 JAK1 inhibitor with disease_efficacy=1. ChEMBL phase is a registry annotation, not proof of approval in Crohn disease.

- score: 0.90
- review: Grounded in ChEMBL mechanism records for CHEMBL2835; phase annotations match the returned rows.
- tool: `chembl_target_mechanisms`
- source: https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL2835/

### Reviewed UniProt entry P23458 defines human JAK1 (1,154 aa, 52 PDB cross-references)  `find-0013`

UniProt P23458 is Tyrosine-protein kinase JAK1 (gene JAK1), 1154 amino acids, reviewed, with 52 experimental PDB cross-references. This anchors the target identity used by the other tools.

- score: 0.90
- review: Grounded in the reviewed UniProt entry for P23458; identity and cross-reference counts match.
- tool: `uniprot_entry`
- source: https://www.uniprot.org/uniprotkb/P23458

### JAK1 ranks #14 among Crohn disease targets in Open Targets  `find-0004`

Open Targets returns 6,355 targets associated with Crohn disease (MONDO_0005011). JAK1 (ENSG00000162434) ranks #14 with an aggregate association score of 0.564; NOD2 (#1, 0.773) and TNF (#7, 0.624) are above it.

- score: 0.85
- review: Grounded in Open Targets Crohn disease association table; JAK1 rank and score match the returned row.
- tool: `opentargets_disease_targets`
- source: https://platform.opentargets.org/disease/MONDO_0005011/associations

### Low-nanomolar JAK1 inhibitors exist in measured ChEMBL bioactivity data  `find-0008`

ChEMBL returns 14,914 JAK1 IC50 records standardised in nM for CHEMBL2835. Among those <=1000 nM, the potent examples returned include CHEMBL1789941 (IC50 3.0 nM, pChEMBL 8.52) and CHEMBL1078178 (IC50 11.0 nM, pChEMBL 7.96). Potency in biochemical assays does not establish selectivity or cellular efficacy.

- score: 0.85
- review: Grounded in ChEMBL IC50 records for CHEMBL2835; values match the returned row. Potency does not establish selectivity.
- tool: `chembl_activities`
- source: https://www.ebi.ac.uk/chembl/target_report_card/CHEMBL2835/

### Experimental JAK1 structure 6DBN resolves a ligand-bound kinase at 2.48 Å  `find-0009`

RCSB PDB entry 6DBN ('Jak1 with compound 23') is an X-ray structure at 2.48 Å with 1 polymer entity and 1 non-polymer entity. Resolution alone does not establish druggability of a specific pocket, but shows a ligand-bound JAK1 structure is available.

- score: 0.85
- review: Grounded in RCSB entry 6DBN metadata; resolution and ligand count match the record.
- tool: `rcsb_entry`
- source: https://www.rcsb.org/structure/6DBN

### JAK1 maps to interleukin and interferon signalling pathways in Reactome  `find-0011`

Reactome maps 31 pathways to JAK1 (P23458), including IL-6-type cytokine receptor ligand interactions (R-HSA-6788467); Interferon alpha/beta signaling (R-HSA-909733); Interferon gamma signaling (R-HSA-877300); Interleukin-10 signaling (R-HSA-6783783); Interleukin-12 signaling (R-HSA-9020591). This places JAK1 directly in cytokine signalling relevant to inflammatory bowel disease.

- score: 0.85
- review: Grounded in Reactome pathway mapping for P23458; pathway identifiers match the response.
- tool: `reactome_pathways`
- source: https://reactome.org/content/query?q=P23458

### JAK1 sits in a high-confidence STAT/cytokine-receptor interaction network  `find-0012`

STRING (Homo sapiens, combined score >= 700/1000) places JAK1 with STAT1, STAT3, IL6ST, IL2RB and PTPN11 at combined scores of 0.999, and IFNAR1 at 0.998. These are functional/physical interaction associations; they do not prove that JAK1 is the causal node in Crohn disease.

- score: 0.80
- review: Grounded in STRING interaction partners for JAK1; combined scores match the response.
- tool: `string_interactions`
- source: https://string-db.org/cgi/network?identifiers=JAK1&species=9606

### AlphaFold DB provides a full-length predicted JAK1 model (v6, residues 1–1154)  `find-0010`

AlphaFold DB returns model v6 for human JAK1 (P23458), covering residues 1–1154. This is a predicted model, not experimental evidence, and requires pLDDT inspection before use in docking.

- score: 0.75
- review: Grounded in AlphaFold DB prediction metadata; predicted model is clearly labelled as predicted.
- tool: `alphafold_prediction`
- source: https://alphafold.ebi.ac.uk/entry/P23458

### QUALIFIES: JAK1 expression has low tissue specificity in Human Protein Atlas  `find-0025`

Human Protein Atlas classifies JAK1 RNA as 'Low tissue specificity', with no tissue-enriched nTPM values returned in the queried columns. Broad expression is a hypothesis-generating safety-by-expression flag for systemic inhibition; it is not a toxicity verdict.

- score: 0.70
- review: Grounded in Human Protein Atlas summary; admitted as a qualification, not a toxicity verdict.
- tool: `human_protein_atlas`
- source: https://www.proteinatlas.org/ENSG00000162434-JAK1

### QUALIFIES: FAERS holds 85k+ reports mentioning upadacitinib; counts are not incidence  `find-0026`

FAERS via openFDA returns 85,284 spontaneous reports mentioning upadacitinib in any role. Top reported reaction terms are PAIN (5,607), ARTHRALGIA (5,049), DRUG INEFFECTIVE (4,961), RHEUMATOID ARTHRITIS (3,494), COVID-19 (3,238). Reports are voluntary, lack a denominator, may be duplicated and are confounded by indication (including rheumatoid arthritis); these counts are not incidence and do not establish causation. Treated only as an audit-triggering signal.

- score: 0.55
- review: Grounded in FAERS aggregate counts via openFDA; admitted only as an audit-triggering signal with an explicit non-causal caveat.
- tool: `openfda_adverse_events`
- source: https://api.fda.gov/drug/event.json?search=%28patient.drug.openfda.generic_name%3A%22upadacitinib%22+OR+patient.drug.openfda.brand_name%3A%22upadacitinib%22+OR+patient.drug.openfda.substance_name%3A%22upadacitinib%22%29&count=patient.reaction.reactionmeddrapt.exact

## Other review decisions

- **defer** `find-0027` DEFERRED: no curated JAK1–Crohn GWAS association; 27 ClinVar pathogenic-matching records need review — Absence of curated GWAS associations is not evidence against causality; JAK1 may act downstream of cytokine signalling. Not counted as support or contradiction.

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
