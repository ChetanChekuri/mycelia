# Mycelia run report

**Goal:** Is there clinical evidence that JAK1 is a valid drug target for rheumatoid arthritis?

Cycles: 2 · artifacts: 6 · skills induced: 0 · elapsed: 181.2s

**Decision dossier:** [dossier.md](dossier.md) · [dossier.html](dossier.html) · [evidence.json](evidence.json)

**Provider** codex · ChatGPT plan · **Model calls** 31 · **Stop reason** cycle limit reached

**Jobs** 6 completed · 0 failed · 0 cancelled · 9 open questions

**Distinct results supporting admitted or deferred claims** 4 · **Repeats skipped** 0 · **Cycles since new data** 0

## Admitted findings

### Upadacitinib is indicated for rheumatoid arthritis  `find-0009`

The FDA label indicates upadacitinib for adults with moderately to severely active rheumatoid arthritis after inadequate response or intolerance to one or more TNF blockers. This supports clinical relevance, but the retrieved evidence does not include pivotal trial outcome results.

- score: 0.99
- review: The cited FDA label directly indicates upadacitinib for adults with moderately to severely active rheumatoid arthritis after inadequate response or intolerance to a TNF blocker, providing specific clinical evidence relevant to JAK inhibition.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "RINVOQ ® is indicated for the treatment of adults with moderately to severely active rheumatoid arthritis"

### Boxed safety warning qualifies clinical use  `find-0017`

The upadacitinib label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This materially qualifies its use in rheumatoid arthritis, but the excerpt does not establish that these risks are specific to JAK1 or contradict efficacy.

- score: 0.98
- review: The cited label directly supports the boxed warning and rheumatoid arthritis indication, and the serious risks materially qualify clinical use.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "WARNING: SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS"

### Boxed class safety warning  `find-0019`

The FDA label carries a boxed warning for serious infections, mortality, malignancy, major adverse cardiovascular events, and thrombosis. This materially qualifies the clinical use case for JAK inhibition in rheumatoid arthritis, though it does not by itself refute that upadacitinib acts on JAK1.

- score: 0.98
- review: The cited FDA label directly reports the boxed safety warning, a material liability that qualifies the clinical use of JAK inhibition in rheumatoid arthritis.
- tool: `openfda_label`
- source: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2966aec7-2ef0-923c-d8ff-fe1a957bf095
- quote (verified against tool result): "WARNING: SERIOUS INFECTIONS, MORTALITY, MALIGNANCY, MAJOR ADVERSE CARDIOVASCULAR EVENTS, and THROMBOSIS"

### RA genetic association maps to a shared locus  `find-0007`

GWAS Catalog reports an RA association at rs562854285-A mapped to JAK1 and LINC01359 (p=2.00e-11). The result does not give an effect direction or establish JAK1 as the causal gene, so it qualifies the genetic case without resolving whether JAK1 supports RA susceptibility.

- score: 0.91
- review: The cited association supports an RA signal at a locus mapped to both JAK1 and LINC01359, while the excerpt does not establish JAK1 causality or an effect direction.
- tool: `gwas_catalog_associations`
- source: https://www.ebi.ac.uk/gwas/search?mapped_gene=JAK1&efo_trait=rheumatoid+arthritis
- quote (verified against tool result): "gene(s): JAK1, LINC01359"

### Upadacitinib acts on JAK1  `find-0010`

ChEMBL lists upadacitinib as an inhibitor of JAK1. Together with its rheumatoid arthritis indication, this links clinical use to the target, though the label excerpt describes it more broadly as a JAK inhibitor.

- score: 0.91
- review: ChEMBL explicitly lists upadacitinib as a JAK1 inhibitor, supporting the target mechanism claim.
- tool: `chembl_target_mechanisms`
- source: https://www.ebi.ac.uk/chembl/compound_report_card/CHEMBL3622821/
- quote (verified against tool result): "INHIBITOR  target CHEMBL2835 — Tyrosine-protein kinase JAK1 inhibitor"

### JAK1-linked signaling in RA synoviocytes  `find-0014`

The abstract links reduced GRK2–JAK1 interaction to STAT3 activation and excessive proliferation in rheumatoid arthritis fibroblast-like synoviocytes, providing cell-mechanism evidence relevant to JAK1. The excerpt does not establish whether the cells were human-derived, so its relevance to human tissue remains uncertain.

- score: 0.85
- review: The abstract directly links reduced GRK2–JAK1 interaction to STAT3 activation and excessive RA synoviocyte proliferation, providing useful mechanistic evidence while appropriately qualifying that human origin is unestablished.
- tool: `europepmc_abstracts`
- source: https://europepmc.org/search?query=%22GRK2-JAK1+binding%22+rheumatoid+arthritis+fibroblast-like+synoviocytes
- quote (verified against tool result): "Attenuation of the interaction between G protein-coupled receptor kinase 2 (GRK2) and Janus kinase 1 (JAK1) facilitates activation of signal transducer and activator of transcription 3 (STAT3), thereby driving excessive cell proliferation."

## Caveats

Every result here is a computational hypothesis. Database lookups are as
reliable as their source; predicted properties are surrogate models with
wide error bars; nothing here has been tested in a wet lab. Findings marked
**(ungrounded)** came from a model assertion with no tool call behind them
and should be treated as unverified.
